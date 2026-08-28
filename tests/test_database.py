import pytest
import pytest_asyncio
from datetime import date, datetime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from backend.database.connection import Base
from backend.database.models import (
    Patient,
    Document,
    DocumentType,
    ProcessingStatus,
    Encounter,
    EncounterType,
    Medication,
    Observation,
    Condition,
    Insurance,
    Claim,
)
from backend.database.crud import (
    create_patient,
    get_patient_by_id,
    get_patient_by_mrn,
    list_patients,
    create_document,
    get_document_by_id,
    list_documents,
    update_document_status,
    save_ocr_result,
    save_ai_extraction,
    save_validation_result,
    submit_review_action,
    ReviewStatus,
)


@pytest_asyncio.fixture
async def test_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_and_get_patient(test_db: AsyncSession):
    patient = await create_patient(
        test_db,
        patient_id="TEST-P100",
        first_name="Arthur",
        last_name="Dent",
        date_of_birth=date(1982, 3, 11),
        gender="male",
        contact_phone="+1 555-0192",
        contact_email="arthur@example.com",
    )
    assert patient.id is not None
    assert patient.patient_id == "TEST-P100"

    fetched = await get_patient_by_id(test_db, patient.id)
    assert fetched is not None
    assert fetched.first_name == "Arthur"

    fetched_mrn = await get_patient_by_mrn(test_db, "TEST-P100")
    assert fetched_mrn is not None
    assert fetched_mrn.last_name == "Dent"


@pytest.mark.asyncio
async def test_document_lifecycle(test_db: AsyncSession):
    patient = await create_patient(
        test_db,
        patient_id="TEST-DOC-P",
        first_name="Ford",
        last_name="Prefect",
        date_of_birth=date(1980, 5, 20),
        gender="male",
    )

    doc = await create_document(
        test_db,
        filename="test_rx.pdf",
        file_path="/data/test_rx.pdf",
        mime_type="application/pdf",
        file_size_bytes=1024,
        sha256_hash="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        document_type=DocumentType.PRESCRIPTION,
        patient_id=patient.id,
    )
    assert doc.id is not None
    assert doc.processing_status == ProcessingStatus.UPLOADED

    # OCR save
    ocr = await save_ocr_result(
        test_db,
        document_id=doc.id,
        raw_text="Metformin 500mg daily",
        pages_count=1,
        layout_json={"pages": [{"page_number": 1, "lines": ["Metformin 500mg daily"]}]},
        ocr_confidence=0.98,
    )
    assert ocr.id is not None

    # AI Extraction save
    ai_ext = await save_ai_extraction(
        test_db,
        document_id=doc.id,
        structured_schema_type="prescription",
        raw_extraction_json={"medications": [{"name": "Metformin", "dosage": "500mg"}]},
        extraction_confidence=0.96,
    )
    assert ai_ext.id is not None

    # Validation Result save
    val_res = await save_validation_result(
        test_db,
        document_id=doc.id,
        is_valid=True,
        rule_score=1.0,
        ocr_quality_score=0.98,
        extraction_score=0.96,
        terminology_score=1.0,
        overall_confidence=0.97,
        validation_errors=[],
        warnings=[],
        review_status=ReviewStatus.PENDING,
    )
    assert val_res.id is not None

    # Review Action
    reviewed = await submit_review_action(
        test_db,
        document_id=doc.id,
        action=ReviewStatus.APPROVED,
        reviewer="dr_smith",
        reviewer_notes="Verified against original document",
    )
    assert reviewed.review_status == ReviewStatus.APPROVED

    updated_doc = await get_document_by_id(test_db, doc.id)
    assert updated_doc.processing_status == ProcessingStatus.VERIFIED
