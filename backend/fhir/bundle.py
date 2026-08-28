import uuid
from datetime import datetime, UTC
from typing import Dict, Any, List

from backend.database.models import Patient
from backend.fhir.patient import build_fhir_patient
from backend.fhir.encounter import build_fhir_encounter
from backend.fhir.observation import build_fhir_observation
from backend.fhir.medication_request import build_fhir_medication_request
from backend.fhir.diagnostic_report import build_fhir_diagnostic_report
from backend.fhir.coverage import build_fhir_coverage
from backend.fhir.condition import build_fhir_condition
from backend.fhir.procedure import build_fhir_procedure
from backend.fhir.allergy import build_fhir_allergy
from backend.fhir.immunization import build_fhir_immunization


def build_fhir_patient_bundle(patient: Patient) -> Dict[str, Any]:
    """
    Constructs a validated HL7 FHIR R4 Bundle (type: collection)
    containing all structured clinical resources linked to the patient.
    """
    entries: List[Dict[str, Any]] = []

    # 1. Patient Resource
    patient_res = build_fhir_patient(patient)
    entries.append({
        "fullUrl": f"urn:uuid:{uuid.uuid4()}",
        "resource": patient_res,
    })

    # 2. Encounters
    for enc in getattr(patient, "encounters", []):
        enc_res = build_fhir_encounter(enc, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": enc_res,
        })

    # 3. Conditions
    for cond in getattr(patient, "conditions", []):
        cond_res = build_fhir_condition(cond, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": cond_res,
        })

    # 4. Medications -> MedicationRequest
    for med in getattr(patient, "medications", []):
        med_res = build_fhir_medication_request(med, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": med_res,
        })

    # 5. Observations -> Observation
    for obs in getattr(patient, "observations", []):
        obs_res = build_fhir_observation(obs, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": obs_res,
        })

    # 6. Procedures
    for proc in getattr(patient, "procedures", []):
        proc_res = build_fhir_procedure(proc, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": proc_res,
        })

    # 7. Allergies -> AllergyIntolerance
    allergies = getattr(patient, "allergies", [])
    if allergies:
        for allergy_item in allergies:
            allergy_res = build_fhir_allergy(allergy_item, patient)
            entries.append({
                "fullUrl": f"urn:uuid:{uuid.uuid4()}",
                "resource": allergy_res,
            })

    # 8. Immunizations -> Immunization
    immunizations = getattr(patient, "immunizations", [])
    if immunizations:
        for imm_item in immunizations:
            imm_res = build_fhir_immunization(imm_item, patient)
            entries.append({
                "fullUrl": f"urn:uuid:{uuid.uuid4()}",
                "resource": imm_res,
            })

    # 9. Diagnostic Reports -> DiagnosticReport
    for rep in getattr(patient, "diagnostic_reports", []):
        rep_res = build_fhir_diagnostic_report(rep, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": rep_res,
        })

    # 10. Insurance -> Coverage
    for ins in getattr(patient, "insurance_policies", []):
        cov_res = build_fhir_coverage(ins, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": cov_res,
        })

    patient_id_val = getattr(patient, "patient_id", "P001")
    bundle: Dict[str, Any] = {
        "resourceType": "Bundle",
        "id": f"bundle-{patient_id_val}-{uuid.uuid4().hex[:8]}",
        "meta": {
            "lastUpdated": datetime.now(UTC).isoformat(),
            "profile": ["http://hl7.org/fhir/StructureDefinition/Bundle"],
        },
        "type": "collection",
        "timestamp": datetime.now(UTC).isoformat(),
        "total": len(entries),
        "entry": entries,
    }

    return bundle
