import pytest
from backend.ai.extractor import LocalMockAIExtractor
from backend.database.models import DocumentType
from backend.schemas.prescription import PrescriptionExtraction
from backend.schemas.laboratory import LaboratoryReportExtraction


@pytest.mark.asyncio
async def test_extract_prescription_structured():
    extractor = LocalMockAIExtractor()
    sample_text = "Name: Eleanor Vance | DOB: 1978-04-12\nRx: Metformin 500 mg BID and Lisinopril 10 mg QD"
    res = await extractor.extract_structured(DocumentType.PRESCRIPTION, sample_text, PrescriptionExtraction)

    assert res["patient_name"] == "Eleanor Vance"
    assert len(res["medications"]) >= 1
    assert res["extraction_confidence"] >= 0.90


@pytest.mark.asyncio
async def test_extract_lab_structured():
    extractor = LocalMockAIExtractor()
    sample_text = "Name: Eleanor Vance | Date: 2025-11-02\nHemoglobin: 13.4 g/dL\nFasting Blood Glucose: 142 mg/dL"
    res = await extractor.extract_structured(DocumentType.LABORATORY_REPORT, sample_text, LaboratoryReportExtraction)

    assert res["patient_name"] == "Eleanor Vance"
    assert len(res["observations"]) >= 2
    assert any(o["test_name"] == "Hemoglobin" for o in res["observations"])
