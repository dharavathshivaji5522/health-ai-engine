import pytest
from backend.ai.classifier import DocumentClassifier
from backend.database.models import DocumentType


def test_classify_prescription_text():
    sample_text = """
    OUTPATIENT PRESCRIPTION & CLINICAL ORDER
    Patient: Eleanor Vance
    Rx: Metformin 500 mg oral tablet
    Sig: Take 1 tablet BID with meals
    Dispense: 180 tablets | Refills: 3
    Prescriber: Dr. Marcus Brody, MD
    """
    res = DocumentClassifier.classify_text(sample_text)
    assert res["document_type"] == DocumentType.PRESCRIPTION
    assert res["classification_confidence"] >= 0.85


def test_classify_lab_report_text():
    sample_text = """
    DIAGNOSTIC LABORATORY EXAMINATION REPORT
    Patient: Eleanor Vance | Collection Date: 2025-11-02
    Complete Blood Count:
    Hemoglobin (LOINC 718-7): 13.4 g/dL (Reference: 12.0 - 15.5)
    White Blood Cell Count: 6.8 x10^3/uL
    Fasting Blood Glucose: 142 mg/dL (HIGH)
    """
    res = DocumentClassifier.classify_text(sample_text)
    assert res["document_type"] == DocumentType.LABORATORY_REPORT
    assert res["classification_confidence"] >= 0.85


def test_classify_discharge_summary_text():
    sample_text = """
    HOSPITAL DISCHARGE SUMMARY
    Patient: Eleanor Vance
    Admission Date: 2025-12-10 | Discharge Date: 2025-12-12
    Admission Diagnosis: Hypertensive Urgency
    Discharge Diagnosis: Essential Hypertension, Resolved
    Hospital Course: Blood pressure stabilized with IV labetalol and oral lisinopril.
    """
    res = DocumentClassifier.classify_text(sample_text)
    assert res["document_type"] == DocumentType.DISCHARGE_SUMMARY
    assert res["classification_confidence"] >= 0.85
