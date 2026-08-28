import asyncio
from sqlalchemy import inspect, text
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


def _migrate_columns(connection):
    """Safely adds missing columns to existing tables if needed."""
    inspector = inspect(connection)
    if "patients" in inspector.get_table_names():
        existing_cols = {col["name"] for col in inspector.get_columns("patients")}
        new_cols = {
            "blood_group": "VARCHAR(16)",
            "preferred_language": "VARCHAR(64)",
            "allergies": "JSON",
            "past_medical_history": "JSON",
            "immunizations": "JSON",
            "family_history": "JSON",
            "social_history": "JSON",
            "critical_alerts": "JSON",
            "emergency_contact_name": "VARCHAR(128)",
            "emergency_contact_relationship": "VARCHAR(64)",
            "emergency_contact_phone": "VARCHAR(32)",
            "primary_physician": "VARCHAR(128)",
            "care_facility": "VARCHAR(255)",
            "next_followup_date": "VARCHAR(128)",
            "vital_signs_summary": "JSON",
        }
        for col_name, col_type in new_cols.items():
            if col_name not in existing_cols:
                try:
                    connection.execute(text(f"ALTER TABLE patients ADD COLUMN {col_name} {col_type}"))
                except Exception:
                    pass


def init_db_sync():
    """Create all tables synchronously."""
    Base.metadata.create_all(bind=sync_engine)
    with sync_engine.begin() as conn:
        _migrate_columns(conn)
    print("Database tables initialized synchronously.")


async def init_db_async():
    """Create all tables asynchronously."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(_migrate_columns)
    print("Database tables initialized asynchronously.")


if __name__ == "__main__":
    init_db_sync()
