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
        "birthDate": patient.date_of_birth.isoformat() if getattr(patient, "date_of_birth", None) else None,
    }

    # Telecom (Phone, Email)
    telecom = []
    contact_phone = getattr(patient, "contact_phone", None)
    contact_email = getattr(patient, "contact_email", None)
    if contact_phone:
        telecom.append({"system": "phone", "value": contact_phone, "use": "home"})
    if contact_email:
        telecom.append({"system": "email", "value": contact_email})
    if telecom:
        resource["telecom"] = telecom

    # Address
    address = getattr(patient, "address", None)
    if address:
        resource["address"] = [{"use": "home", "text": address}]

    # Preferred Language
    preferred_lang = getattr(patient, "preferred_language", None)
    if preferred_lang:
        resource["communication"] = [
            {
                "language": {
                    "coding": [
                        {
                            "system": "urn:ietf:bcp:47",
                            "code": "en" if str(preferred_lang).lower() == "english" else "und",
                            "display": str(preferred_lang),
                        }
                    ],
                    "text": str(preferred_lang),
                },
                "preferred": True,
            }
        ]

    # Emergency Contact
    emer_name = getattr(patient, "emergency_contact_name", None)
    if emer_name:
        contact_entry: Dict[str, Any] = {
            "relationship": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v2-0131",
                            "code": "C",
                            "display": "Emergency Contact",
                        }
                    ],
                    "text": getattr(patient, "emergency_contact_relationship", None) or "Emergency Contact",
                }
            ],
            "name": {"text": emer_name},
        }
        emer_phone = getattr(patient, "emergency_contact_phone", None)
        if emer_phone:
            contact_entry["telecom"] = [{"system": "phone", "value": emer_phone}]
        resource["contact"] = [contact_entry]

    # Blood Group Extension
    blood_group = getattr(patient, "blood_group", None)
    if blood_group:
        resource["extension"] = [
            {
                "url": "http://hl7.org/fhir/StructureDefinition/patient-bloodGroup",
                "valueString": str(blood_group),
            }
        ]

    return resource
