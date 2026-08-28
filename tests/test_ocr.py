import os
import pytest
from backend.ocr.preprocessing import extract_pdf_layout_structure
from backend.ocr.document_ocr import LocalMockOCRProvider
from backend.config import settings


@pytest.mark.asyncio
async def test_local_mock_ocr_on_seeded_pdf():
    sample_pdf = os.path.join(settings.RAW_DATA_DIR, "prescription_p001.pdf")
    if not os.path.exists(sample_pdf):
        pytest.skip("prescription_p001.pdf not seeded yet")

    provider = LocalMockOCRProvider()
    result = await provider.extract_ocr(sample_pdf, "application/pdf")

    assert "raw_text" in result
    assert result["pages_count"] >= 1
    assert result["ocr_confidence"] >= 0.90
    assert "Metformin" in result["raw_text"] or "PRESCRIPTION" in result["raw_text"]
