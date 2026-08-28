from typing import Dict, Any, Optional
from backend.database.models import Observation, Patient


def build_fhir_observation(obs: Observation, patient: Patient) -> Dict[str, Any]:
    """Converts a database Observation instance into an HL7 FHIR R4 Observation resource."""
    code_coding = []
    if obs.loinc_code:
        code_coding.append({
            "system": "http://loinc.org",
            "code": obs.loinc_code,
            "display": obs.test_name,
        })
    else:
        code_coding.append({
            "system": "http://hospital.example.org/local-tests",
            "code": obs.test_name.lower().replace(" ", "-"),
            "display": obs.test_name,
        })

    resource: Dict[str, Any] = {
        "resourceType": "Observation",
        "id": f"obs-{obs.id}",
        "status": "final",
        "category": [
            {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                        "code": "laboratory",
                        "display": "Laboratory",
                    }
                ]
            }
        ],
        "code": {
            "coding": code_coding,
            "text": obs.test_name,
        },
        "subject": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
        "effectiveDateTime": obs.observation_date.isoformat() if obs.observation_date else None,
    }

    if obs.numeric_value is not None:
        resource["valueQuantity"] = {
            "value": obs.numeric_value,
            "unit": obs.units or "",
            "system": "http://unitsofmeasure.org",
            "code": obs.units or "",
        }
    else:
        resource["valueString"] = obs.result_value

    if obs.abnormal_flag:
        flag_code = "N" if obs.abnormal_flag.lower() == "normal" else "H" if obs.abnormal_flag.lower() == "high" else "L"
        resource["interpretation"] = [
            {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
                        "code": flag_code,
                        "display": obs.abnormal_flag,
                    }
                ],
                "text": obs.abnormal_flag,
            }
        ]

    if obs.reference_range:
        resource["referenceRange"] = [{"text": obs.reference_range}]

    return resource
