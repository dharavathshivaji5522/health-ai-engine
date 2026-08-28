import pytest
from backend.validation.validators import validate_extraction_data
from backend.database.models import DocumentType
from backend.ai.confidence import ConfidenceCalculator


def test_validation_valid_prescription():
    data = {
        "patient_name": "Eleanor Vance",
        "encounter_date": "2025-10-14",
        "medications": [
            {"drug_name": "Metformin", "dosage": "500 mg", "frequency": "BID"}
        ]
    }
    is_valid, score, errors, warnings = validate_extraction_data(DocumentType.PRESCRIPTION, data)
    assert is_valid is True
    assert score >= 0.90
    assert len(errors) == 0


def test_validation_physiological_outlier():
    data = {
        "patient_name": "Eleanor Vance",
        "observations": [
            {"test_name": "Hemoglobin", "numeric_value": 45.0, "result_value": "45.0"}  # Physiological max is 28
        ]
    }
    is_valid, score, errors, warnings = validate_extraction_data(DocumentType.LABORATORY_REPORT, data)
    assert any("physiological_outlier" in w["rule_name"] for w in warnings)


def test_confidence_calculator_auto_accept():
    overall, status, recommendation = ConfidenceCalculator.calculate_confidence(
        extraction_confidence=0.98,
        ocr_quality=0.98,
        rule_validation_score=1.0,
        terminology_match_score=1.0,
    )
    assert overall >= 0.95
    assert status.value == "AUTO_VERIFIED"
