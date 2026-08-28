from typing import Dict, Any
from backend.database.models import Patient


def build_fhir_patient(patient: Patient) -> Dict[str, Any]:
    """Converts a database Patient instance to an HL7 FHIR R4 Patient resource."""
    resource: Dict[str, Any] = {
        "resourceType": "Patient",
        "id": str(patient.patient_id),
        "identifier": [
            {
                "use": "usual",
                "type": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                            "code": "MR",
                            "display": "Medical Record Number",
                        }
                    ]
                },
                "system": "http://hospital.example.org/patients",
                "value": patient.patient_id,
            }
        ],
        "active": True,
        "name": [
            {
                "use": "official",
                "family": patient.last_name,
                "given": [patient.first_name],
            }
        ],
        "gender": patient.gender.lower() if patient.gender in ["male", "female", "other", "unknown"] else "unknown",
        "birthDate": patient.date_of_birth.isoformat() if patient.date_of_birth else None,
    }

    telecom = []
    if patient.contact_phone:
        telecom.append({"system": "phone", "value": patient.contact_phone, "use": "home"})
    if patient.contact_email:
        telecom.append({"system": "email", "value": patient.contact_email})
    if telecom:
        resource["telecom"] = telecom

    if patient.address:
        resource["address"] = [{"use": "home", "text": patient.address}]

    return resource
