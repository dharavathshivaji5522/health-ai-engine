import pytest
from datetime import date, datetime
from backend.schemas import (
    PatientCreate,
    PrescriptionExtraction,
    PrescribedMedication,
    LaboratoryReportExtraction,
    LabObservationItem,
    DischargeSummaryExtraction,
    RadiologyReportExtraction,
)


def test_patient_schema_validation():
    p = PatientCreate(
        patient_id="P001",
        first_name="Jane",
        last_name="Doe",
        date_of_birth=date(1990, 1, 1),
        gender="female",
    )
    assert p.patient_id == "P001"
    assert p.first_name == "Jane"


def test_prescription_schema():
    rx = PrescriptionExtraction(
        patient_name="Eleanor Vance",
        patient_dob=date(1978, 4, 12),
        medications=[
            PrescribedMedication(
                drug_name="Metformin",
                dosage="500 mg",
                frequency="BID",
                duration="90 days",
                quantity="180",
                source_page=1,
            )
        ],
        extraction_confidence=0.98,
    )
    assert len(rx.medications) == 1
    assert rx.medications[0].drug_name == "Metformin"
    assert rx.extraction_confidence == 0.98


def test_lab_schema():
    lab = LaboratoryReportExtraction(
        patient_name="Eleanor Vance",
        panel_name="Complete Blood Count",
        observations=[
            LabObservationItem(
                test_name="Hemoglobin",
                result_value="13.4",
                numeric_value=13.4,
                units="g/dL",
                reference_range="12.0 - 15.5",
                abnormal_flag="Normal",
                loinc_code="718-7",
            )
        ],
        extraction_confidence=0.95,
    )
    assert len(lab.observations) == 1
    assert lab.observations[0].numeric_value == 13.4
    assert lab.observations[0].loinc_code == "718-7"
