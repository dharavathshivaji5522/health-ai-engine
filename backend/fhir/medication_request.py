from typing import Dict, Any
from backend.database.models import Medication, Patient


def build_fhir_medication_request(med: Medication, patient: Patient) -> Dict[str, Any]:
    """Converts a database Medication instance into an HL7 FHIR R4 MedicationRequest resource."""
    resource: Dict[str, Any] = {
        "resourceType": "MedicationRequest",
        "id": f"medrx-{med.id}",
        "status": "active" if med.status == "active" else "completed",
        "intent": "order",
        "medicationCodeableConcept": {
            "coding": [
                {
                    "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                    "code": med.rxnorm_code or "unknown",
                    "display": med.drug_name,
                }
            ],
            "text": f"{med.drug_name} {med.dosage}",
        },
        "subject": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
        "authoredOn": med.prescribed_date.isoformat() if med.prescribed_date else None,
        "dosageInstruction": [
            {
                "text": f"{med.dosage} - {med.instructions or med.frequency or ''}",
                "timing": {
                    "code": {
                        "text": med.frequency or "As directed",
                    }
                },
                "route": {
                    "text": "Oral" if "tablet" in (med.form or "").lower() or "capsule" in (med.form or "").lower() else "As directed",
                },
            }
        ],
    }
    return resource
