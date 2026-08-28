import asyncio
from backend.database.connection import async_engine, sync_engine, Base
from backend.database.models import (
    Patient,
    Document,
    OCRResult,
    AIExtraction,
    ValidationResult,
    Encounter,
    Medication,
    Observation,
    DiagnosticReport,
    Condition,
    Procedure,
    Insurance,
    Claim,
    AuditLog,
)


def init_db_sync():
    """Create all tables synchronously."""
    Base.metadata.create_all(bind=sync_engine)
    print("Database tables initialized synchronously.")


async def init_db_async():
    """Create all tables asynchronously."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables initialized asynchronously.")


if __name__ == "__main__":
    init_db_sync()
