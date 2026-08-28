import uuid
from typing import Dict, Any
from backend.database.models import Condition, Patient


def build_fhir_condition(condition: Condition, patient: Patient) -> Dict[str, Any]:
    """Converts a Condition instance to an HL7 FHIR R4 Condition resource."""
    codings = []
    if condition.snomed_code:
        codings.append({
            "system": "http://snomed.info/sct",
            "code": str(condition.snomed_code),
            "display": condition.condition_name,
        })
    if condition.icd10_code:
        codings.append({
            "system": "http://hl7.org/fhir/sid/icd-10-cm",
            "code": str(condition.icd10_code),
            "display": condition.condition_name,
        })

    resource: Dict[str, Any] = {
        "resourceType": "Condition",
        "id": f"condition-{condition.id}",
        "clinicalStatus": {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                    "code": condition.clinical_status.lower() if condition.clinical_status in ["active", "recurrence", "relapse", "inactive", "remission", "resolved"] else "active",
                    "display": condition.clinical_status.capitalize(),
                }
            ]
        },
        "verificationStatus": {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/condition-ver-status",
                    "code": "confirmed",
                    "display": "Confirmed",
                }
            ]
        },
        "category": [
            {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/condition-category",
                        "code": "problem-list-item",
                        "display": "Problem List Item",
                    }
                ]
            }
        ],
        "code": {
            "coding": codings if codings else [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/data-absent-reason",
                    "code": "unknown",
                    "display": condition.condition_name,
                }
            ],
            "text": condition.condition_name,
        },
        "subject": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
    }

    if condition.onset_date:
        resource["onsetDateTime"] = condition.onset_date.isoformat()

    return resource
