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

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/health_ai_engine.db"
    SYNC_DATABASE_URL: str = "sqlite:///./data/health_ai_engine.db"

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
