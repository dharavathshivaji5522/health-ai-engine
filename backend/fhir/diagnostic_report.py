from typing import Dict, Any
from backend.database.models import DiagnosticReport, Patient


def build_fhir_diagnostic_report(report: DiagnosticReport, patient: Patient) -> Dict[str, Any]:
    return {
        "resourceType": "DiagnosticReport",
        "id": f"diag-{report.id}",
        "status": report.status,
        "category": [
            {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/v2-0074",
                        "code": "RAD" if report.report_type == "radiology" else "PAT",
                        "display": report.report_type.capitalize(),
                    }
                ]
            }
        ],
        "code": {
            "text": f"{report.modality or ''} {report.body_site or report.report_type}".strip(),
        },
        "subject": {
            "reference": f"Patient/{patient.patient_id}",
            "display": f"{patient.first_name} {patient.last_name}",
        },
        "effectiveDateTime": report.report_date.isoformat(),
        "conclusion": report.impression or report.findings[:200],
    }
