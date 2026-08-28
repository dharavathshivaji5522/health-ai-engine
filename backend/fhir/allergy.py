import uuid
from typing import Dict, Any
from backend.database.models import Patient


def build_fhir_allergy(allergy_data: dict, patient: Patient) -> Dict[str, Any]:
    """Converts structured allergy data to an HL7 FHIR R4 AllergyIntolerance resource."""
    substance = allergy_data.get("substance", "Unknown substance")
    reaction = allergy_data.get("reaction", "")
    severity = allergy_data.get("severity", "moderate").lower()
    verification = allergy_data.get("verification_status", "confirmed").lower()

    crit = "high" if "severe" in severity or "anaphylaxis" in reaction.lower() else "moderate"

    resource: Dict[str, Any] = {
        "resourceType": "AllergyIntolerance",
        "id": f"allergy-{uuid.uuid4().hex[:8]}",
        "clinicalStatus": {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical",
                    "code": "active",
                    "display": "Active",
                }
            ]
        },
        "verificationStatus": {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-verification",
                    "code": "confirmed" if "confirm" in verification else "unconfirmed",
                    "display": "Confirmed" if "confirm" in verification else "Unconfirmed",
                }
            ]
        },
        "type": "allergy",
        "category": ["medication"] if any(w in substance.lower() for w in ["penicillin", "sulfa", "antibiotic", "drug", "aspirin", "nsaid"]) else ["biologic"],
        "criticality": crit,
        "code": {
            "text": substance,
        },
        "patient": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
    }

    if reaction:
        resource["reaction"] = [
            {
                "manifestation": [{"text": reaction}],
                "severity": "severe" if "severe" in severity else "moderate",
            }
        ]

    return resource
