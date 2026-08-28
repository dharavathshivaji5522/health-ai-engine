import pytest
from datetime import date, datetime
from backend.database.models import Patient, Medication, Observation, Encounter, EncounterType, Insurance
from backend.fhir.bundle import build_fhir_patient_bundle


def test_fhir_bundle_generation():
    patient = Patient(
        id=1,
        patient_id="P001-EV78",
        first_name="Eleanor",
        last_name="Vance",
        date_of_birth=date(1978, 4, 12),
        gender="female",
        contact_phone="+1 555-234-8910",
        address="742 Evergreen Terrace",
        encounters=[
            Encounter(
                id=1,
                patient_id=1,
                encounter_type=EncounterType.CONSULTATION,
                encounter_date=datetime(2025, 10, 14),
                facility_name="Metro Primary Care",
                status="finished",
            )
        ],
        medications=[
            Medication(
                id=1,
                patient_id=1,
                drug_name="Metformin",
                dosage="500 mg",
                prescribed_date=datetime(2025, 10, 14),
                status="active",
            )
        ],
        observations=[
            Observation(
                id=1,
                patient_id=1,
                test_name="Hemoglobin",
                normalized_test_name="Hemoglobin",
                loinc_code="718-7",
                result_value="13.4",
                numeric_value=13.4,
                units="g/dL",
                observation_date=datetime(2025, 11, 2),
            )
        ],
        diagnostic_reports=[],
        conditions=[],
        procedures=[],
        insurance_policies=[
            Insurance(
                id=1,
                patient_id=1,
                payer_name="BlueCross BlueShield",
                policy_number="BCBS-12345",
                coverage_type="Medical",
                status="active",
            )
        ],
        claims=[],
    )

    bundle = build_fhir_patient_bundle(patient)

    assert bundle["resourceType"] == "Bundle"
    assert bundle["type"] == "collection"
    assert bundle["total"] >= 4

    resource_types = [e["resource"]["resourceType"] for e in bundle["entry"]]
    assert "Patient" in resource_types
    assert "Encounter" in resource_types
    assert "MedicationRequest" in resource_types
    assert "Observation" in resource_types
    assert "Coverage" in resource_types
