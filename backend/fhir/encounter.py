from typing import Dict, Any
from backend.database.models import Encounter, Patient


def build_fhir_encounter(encounter: Encounter, patient: Patient) -> Dict[str, Any]:
    """Converts a database Encounter into an HL7 FHIR R4 Encounter resource."""
    enc_type_code = "AMB" if encounter.encounter_type.value == "consultation" else "IMP" if encounter.encounter_type.value == "hospitalization" else "OBSENC"
    return {
        "resourceType": "Encounter",
        "id": f"enc-{encounter.id}",
        "status": encounter.status,
        "class": {
            "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
            "code": enc_type_code,
            "display": encounter.encounter_type.value.capitalize(),
        },
        "subject": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
        "period": {
            "start": encounter.encounter_date.isoformat(),
        },
        "reasonCode": [
            {
                "text": encounter.reason_for_visit or "Clinical Visit",
            }
        ],
        "serviceProvider": {
            "display": encounter.facility_name,
        },
    }
