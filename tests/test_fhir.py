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


def test_fhir_bundle_generation_with_enriched_clinical_profile():
    from backend.database.models import Condition, Procedure
    patient = Patient(
        id=1,
        patient_id="P001-EV78",
        first_name="Eleanor",
        last_name="Vance",
        date_of_birth=date(1978, 4, 12),
        gender="female",
        contact_phone="+1 555-234-8910",
        address="742 Evergreen Terrace",
        blood_group="A+",
        preferred_language="English",
        emergency_contact_name="Robert Vance",
        emergency_contact_relationship="Spouse",
        emergency_contact_phone="+1 555-234-5679",
        allergies=[
            {"substance": "Penicillin", "reaction": "Anaphylaxis", "severity": "severe", "verification_status": "confirmed"}
        ],
        immunizations=[
            {"vaccine_name": "Influenza seasonal", "cvx_code": "141", "administered_date": "2025-10-12", "status": "completed"}
        ],
        conditions=[
            Condition(
                id=1,
                patient_id=1,
                condition_name="Type 2 Diabetes Mellitus",
                icd10_code="E11.9",
                snomed_code="44054006",
                clinical_status="active",
                onset_date=date(2022, 5, 10),
            )
        ],
        procedures=[
            Procedure(
                id=1,
                patient_id=1,
                procedure_name="Hemoglobin A1c Assay",
                snomed_code="43396009",
                procedure_date=date(2025, 10, 14),
                outcome="Completed without complications",
            )
        ],
        encounters=[],
        medications=[],
        observations=[],
        diagnostic_reports=[],
        insurance_policies=[],
        claims=[],
    )

    bundle = build_fhir_patient_bundle(patient)

    assert bundle["resourceType"] == "Bundle"
    assert bundle["type"] == "collection"

    resource_types = [e["resource"]["resourceType"] for e in bundle["entry"]]
    assert "Patient" in resource_types
    assert "Condition" in resource_types
    assert "Procedure" in resource_types
    assert "AllergyIntolerance" in resource_types
    assert "Immunization" in resource_types

    # Validate patient resource fields
    patient_res = next(e["resource"] for e in bundle["entry"] if e["resource"]["resourceType"] == "Patient")
    assert patient_res["communication"][0]["language"]["text"] == "English"
    assert patient_res["contact"][0]["name"]["text"] == "Robert Vance"
    assert patient_res["extension"][0]["valueString"] == "A+"

