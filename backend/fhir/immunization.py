import uuid
from typing import Dict, Any
from backend.database.models import Patient


def build_fhir_immunization(imm_data: dict, patient: Patient) -> Dict[str, Any]:
    """Converts structured immunization data to an HL7 FHIR R4 Immunization resource."""
    vaccine_name = imm_data.get("vaccine_name", "Unspecified vaccine")
    cvx = imm_data.get("cvx_code", "")
    admin_date = imm_data.get("administered_date")
    lot = imm_data.get("lot_number")
    status = imm_data.get("status", "completed").lower()

    codings = []
    if cvx:
        codings.append({
            "system": "http://hl7.org/fhir/sid/cvx",
            "code": str(cvx),
            "display": vaccine_name,
        })

    resource: Dict[str, Any] = {
        "resourceType": "Immunization",
        "id": f"immunization-{uuid.uuid4().hex[:8]}",
        "status": "completed" if status == "completed" else "entered-in-error",
        "vaccineCode": {
            "coding": codings if codings else [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/data-absent-reason",
                    "code": "unknown",
                    "display": vaccine_name,
                }
            ],
            "text": vaccine_name,
        },
        "patient": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
        "occurrenceDateTime": admin_date,
        "primarySource": True,
    }

    if lot:
        resource["lotNumber"] = lot

    return resource
