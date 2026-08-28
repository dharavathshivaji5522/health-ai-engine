from typing import Dict, Any
from backend.database.models import Insurance, Patient


def build_fhir_coverage(insurance: Insurance, patient: Patient) -> Dict[str, Any]:
    return {
        "resourceType": "Coverage",
        "id": f"cov-{insurance.id}",
        "status": insurance.status,
        "type": {
            "text": insurance.coverage_type,
        },
        "subscriber": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
        "beneficiary": {
            "reference": f"Patient/{patient.patient_id}",
        },
        "payor": [
            {
                "display": insurance.payer_name,
            }
        ],
        "class": [
            {
                "type": {
                    "coding": [{"system": "http://terminology.hl7.org/CodeSystem/coverage-class", "code": "group"}]
                },
                "value": insurance.group_number or "DEFAULT",
                "name": "Insurance Group",
            }
        ],
        "period": {
            "start": insurance.valid_from.isoformat() if insurance.valid_from else None,
            "end": insurance.valid_to.isoformat() if insurance.valid_to else None,
        },
    }
