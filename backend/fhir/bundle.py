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
    for enc in patient.encounters:
        enc_res = build_fhir_encounter(enc, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": enc_res,
        })

    # 3. Medications -> MedicationRequest
    for med in patient.medications:
        med_res = build_fhir_medication_request(med, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": med_res,
        })

    # 4. Observations -> Observation
    for obs in patient.observations:
        obs_res = build_fhir_observation(obs, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": obs_res,
        })

    # 5. Diagnostic Reports -> DiagnosticReport
    for rep in patient.diagnostic_reports:
        rep_res = build_fhir_diagnostic_report(rep, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": rep_res,
        })

    # 6. Insurance -> Coverage
    for ins in patient.insurance_policies:
        cov_res = build_fhir_coverage(ins, patient)
        entries.append({
            "fullUrl": f"urn:uuid:{uuid.uuid4()}",
            "resource": cov_res,
        })

    bundle: Dict[str, Any] = {
        "resourceType": "Bundle",
        "id": f"bundle-{patient.patient_id}-{uuid.uuid4().hex[:8]}",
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
