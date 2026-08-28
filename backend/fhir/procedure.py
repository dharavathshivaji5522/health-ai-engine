import uuid
from typing import Dict, Any
from backend.database.models import Procedure, Patient


def build_fhir_procedure(procedure: Procedure, patient: Patient) -> Dict[str, Any]:
    """Converts a Procedure instance to an HL7 FHIR R4 Procedure resource."""
    codings = []
    if procedure.snomed_code:
        codings.append({
            "system": "http://snomed.info/sct",
            "code": str(procedure.snomed_code),
            "display": procedure.procedure_name,
        })

    resource: Dict[str, Any] = {
        "resourceType": "Procedure",
        "id": f"procedure-{procedure.id}",
        "status": "completed",
        "code": {
            "coding": codings if codings else [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/data-absent-reason",
                    "code": "unknown",
                    "display": procedure.procedure_name,
                }
            ],
            "text": procedure.procedure_name,
        },
        "subject": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
        "performedDateTime": procedure.procedure_date.isoformat() if procedure.procedure_date else None,
    }

    if procedure.outcome:
        resource["outcome"] = {"text": procedure.outcome}

    if procedure.notes:
        resource["note"] = [{"text": procedure.notes}]

    return resource
