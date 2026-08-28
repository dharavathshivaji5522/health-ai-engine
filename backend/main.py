import logging
from contextlib import asynccontextmanager
from datetime import datetime, UTC
from typing import Dict, Any

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import text

from backend.config import settings
from backend.database.connection import async_engine, Base
from backend.database.init_db import init_db_async
from data.synthetic.seed_data import seed_database

# Configure Logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("health_ai_engine")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("Initializing Healthcare Document Intelligence Engine...")
    try:
        # Initialize database tables
        await init_db_async()
        # Seed synthetic patient P001 if database is empty
        seed_database()
        logger.info("Database initialized and synthetic records verified.")
    except Exception as e:
        logger.error(f"Database startup warning: {e}")

    yield

    logger.info("Shutting down Healthcare Document Intelligence Engine...")
    await async_engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="Enterprise-grade clinical document intelligence, AI structuring, validation, and FHIR interoperability engine.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# API alias redirects for documentation
@app.get("/api/docs", include_in_schema=False)
async def api_docs_redirect():
    return RedirectResponse(url="/docs")


@app.get("/api/redoc", include_in_schema=False)
async def api_redoc_redirect():
    return RedirectResponse(url="/redoc")


@app.get("/api/openapi.json", include_in_schema=False)
async def api_openapi_redirect():
    return RedirectResponse(url="/openapi.json")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from fastapi.encoders import jsonable_encoder


# ---------------------------------------------------------------------------
# Global Exception Handlers
# ---------------------------------------------------------------------------
def format_validation_errors(errors: list) -> list:
    """Recursively sanitize validation error dicts to ensure all Exception objects are converted to strings."""
    formatted = []
    for err in errors:
        err_dict = dict(err)
        if "ctx" in err_dict and isinstance(err_dict["ctx"], dict):
            err_dict["ctx"] = {
                k: str(v) if isinstance(v, (Exception, BaseException)) else v
                for k, v in err_dict["ctx"].items()
            }
        formatted.append(err_dict)
    return jsonable_encoder(formatted, custom_encoder={Exception: str})


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "status_code": exc.status_code,
            "message": str(exc.detail) if isinstance(exc.detail, (Exception, BaseException)) else exc.detail,
            "path": str(request.url.path),
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": True,
            "status_code": 422,
            "message": "Request validation failed",
            "details": format_validation_errors(exc.errors()),
            "path": str(request.url.path),
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled server error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": True,
            "status_code": 500,
            "message": "Internal server error occurred.",
            "details": str(exc),
            "path": str(request.url.path),
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )


# ---------------------------------------------------------------------------
# Health Check Endpoint
# ---------------------------------------------------------------------------
@app.get("/api/health", tags=["System Health"])
async def health_check() -> Dict[str, Any]:
    """Returns application health status, database connectivity, and configured AI/OCR providers."""
    db_status = "healthy"
    try:
        async with async_engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "app_name": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "version": "1.0.0",
        "database": db_status,
        "ocr_provider": settings.OCR_PROVIDER,
        "ai_provider": settings.AI_PROVIDER,
        "timestamp": datetime.now(UTC).isoformat(),
    }


# ---------------------------------------------------------------------------
# Router Registration (will be loaded as API modules are created)
# ---------------------------------------------------------------------------
from backend.api.documents import router as documents_router
from backend.api.patients import router as patients_router
from backend.api.encounters import router as encounters_router
from backend.api.reports import router as reports_router
from backend.api.insurance import router as insurance_router
from backend.api.review import router as review_router

app.include_router(documents_router, prefix="/api/documents", tags=["Documents & Processing"])
app.include_router(patients_router, prefix="/api/patients", tags=["Patients & Records"])
app.include_router(encounters_router, prefix="/api/encounters", tags=["Encounters"])
app.include_router(reports_router, prefix="/api/reports", tags=["Reports & Analytics"])
app.include_router(insurance_router, prefix="/api/insurance", tags=["Insurance & Claims"])
app.include_router(review_router, prefix="/api/review", tags=["Clinical Review Queue"])

# ---------------------------------------------------------------------------
# Frontend Static Files SPA Serving
# ---------------------------------------------------------------------------
import os
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Multi-path search for frontend distribution directory
possible_dist_paths = [
    Path(__file__).resolve().parent.parent / "frontend" / "dist",
    Path(os.getcwd()) / "frontend" / "dist",
]
frontend_dist = next((p for p in possible_dist_paths if p.exists() and (p / "index.html").exists()), None)

if frontend_dist:
    assets_dir = frontend_dist / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        if full_path.startswith("api/") or full_path in ("docs", "redoc", "openapi.json"):
            return JSONResponse(status_code=404, content={"message": "Not Found"})
        target_file = frontend_dist / full_path
        if target_file.is_file():
            return FileResponse(str(target_file))
        index_file = frontend_dist / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        return JSONResponse(status_code=404, content={"message": "Frontend build not found"})


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0")
    uvicorn.run("backend.main:app", host=host, port=port, reload=False)


