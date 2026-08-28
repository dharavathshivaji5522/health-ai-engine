import os
from typing import List
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    APP_NAME: str = "Healthcare Document Intelligence Engine"
    APP_ENV: str = "development"
    DEBUG: bool = True
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    SECRET_KEY: str = "dev-healthcare-secret-key-change-in-production-32char"

    # Database: Single unified URL configured via DATABASE_URL
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/health_ai_engine.db"

    @property
    def async_database_url(self) -> str:
        """Normalizes DATABASE_URL into an async SQLAlchemy driver URL."""
        url = self.DATABASE_URL
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+asyncpg://", 1)
        elif url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        elif url.startswith("sqlite://"):
            return url.replace("sqlite://", "sqlite+aiosqlite://", 1)
        return url

    @property
    def sync_database_url(self) -> str:
        """Normalizes DATABASE_URL into a sync SQLAlchemy driver URL."""
        url = self.DATABASE_URL
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql://", 1)
        elif url.startswith("postgresql+asyncpg://"):
            return url.replace("postgresql+asyncpg://", "postgresql://", 1)
        elif url.startswith("sqlite+aiosqlite://"):
            return url.replace("sqlite+aiosqlite://", "sqlite://", 1)
        return url

    # Storage Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    RAW_DATA_DIR: str = "./data/raw"
    PROCESSED_DATA_DIR: str = "./data/processed"
    OCR_DATA_DIR: str = "./data/ocr"
    SYNTHETIC_DATA_DIR: str = "./data/synthetic"

    # OCR Settings
    OCR_PROVIDER: str = "local_mock"  # 'azure' or 'local_mock'
    AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT: str = ""
    AZURE_DOCUMENT_INTELLIGENCE_KEY: str = ""

    # AI Extraction Settings
    AI_PROVIDER: str = "local_mock"  # 'azure_openai', 'openai', or 'local_mock'
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_DEPLOYMENT: str = "gpt-4o"
    AZURE_OPENAI_API_VERSION: str = "2024-08-01-preview"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"

    # Confidence Thresholds
    CONFIDENCE_THRESHOLD_AUTO_ACCEPT: float = 0.90
    CONFIDENCE_THRESHOLD_REVIEW_RECOMMENDED: float = 0.70

    # CORS
    CORS_ORIGINS: List[str] = [
        "*",
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()

# Ensure storage directories exist
for path_str in [
    settings.RAW_DATA_DIR,
    settings.PROCESSED_DATA_DIR,
    settings.OCR_DATA_DIR,
    settings.SYNTHETIC_DATA_DIR,
]:
    Path(path_str).mkdir(parents=True, exist_ok=True)
