import re
from datetime import datetime, date
from typing import Dict, Any, List, Tuple

from backend.database.models import DocumentType
from backend.validation.rules import LAB_PHYSIOLOGICAL_RANGES, VALID_FREQUENCIES


def validate_extraction_data(
    doc_type: DocumentType,
    data: Dict[str, Any],
) -> Tuple[bool, float, List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Validates clinical extraction data against domain rules, range limits, and consistency checks.
    Returns:
        (is_valid: bool, rule_score: float, errors: List[dict], warnings: List[dict])
    """
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    # 1. Common Patient Demographics Validation
    patient_name = data.get("patient_name")
    if not patient_name or len(str(patient_name).strip()) < 2:
        warnings.append({
            "field": "patient_name",
            "rule_name": "patient_name_present",
            "message": "Patient name could not be confidently identified in document header.",
            "severity": "warning",
        })

    # Date format / plausibility check
    for date_field in ["encounter_date", "collection_date", "reporting_date", "study_date"]:
        dt_val = data.get(date_field)
        if dt_val:
            try:
                if isinstance(dt_val, str):
                    parsed_date = datetime.fromisoformat(dt_val[:10]).date()
                    if parsed_date > date.today():
                        warnings.append({
                            "field": date_field,
                            "rule_name": "future_date_warning",
                            "message": f"Document date ({parsed_date}) is in the future.",
                            "severity": "warning",
                        })
            except Exception:
                warnings.append({
                    "field": date_field,
                    "rule_name": "invalid_date_format",
                    "message": f"Date value '{dt_val}' is not a standard ISO date.",
                    "severity": "warning",
                })

    # 2. Document Type Specific Validations
    if doc_type == DocumentType.PRESCRIPTION:
        medications = data.get("medications", [])
        if not medications:
            errors.append({
                "field": "medications",
                "rule_name": "empty_medications",
                "message": "Prescription document contains no identifiable medications.",
                "severity": "error",
            })
        for idx, med in enumerate(medications):
            drug_name = med.get("drug_name")
            dosage = med.get("dosage")
            if not drug_name:
                errors.append({
                    "field": f"medications[{idx}].drug_name",
                    "rule_name": "missing_drug_name",
                    "message": f"Medication entry #{idx+1} is missing a drug name.",
                    "severity": "error",
                })
            if not dosage:
                warnings.append({
                    "field": f"medications[{idx}].dosage",
                    "rule_name": "missing_dosage",
                    "message": f"Medication '{drug_name}' has no specified dosage strength.",
                    "severity": "warning",
                })

    elif doc_type == DocumentType.LABORATORY_REPORT:
        observations = data.get("observations", [])
        if not observations:
            errors.append({
                "field": "observations",
                "rule_name": "empty_observations",
                "message": "Laboratory report contains no structured test observations.",
                "severity": "error",
            })
        for idx, obs in enumerate(observations):
            test_name = obs.get("test_name", "").lower().strip()
            num_val = obs.get("numeric_value")
            res_val = obs.get("result_value")

            if not res_val and num_val is None:
                errors.append({
                    "field": f"observations[{idx}].result_value",
                    "rule_name": "missing_test_result",
                    "message": f"Observation '{test_name}' has no result value.",
                    "severity": "error",
                })

            # Check physiological plausibility
            if num_val is not None and test_name in LAB_PHYSIOLOGICAL_RANGES:
                limits = LAB_PHYSIOLOGICAL_RANGES[test_name]
                if num_val < limits["min"] or num_val > limits["max"]:
                    warnings.append({
                        "field": f"observations[{idx}].numeric_value",
                        "rule_name": "physiological_outlier",
                        "message": f"Result {num_val} for '{test_name}' is outside standard human physiological limits ({limits['min']} - {limits['max']} {limits['units']}).",
                        "severity": "warning",
                    })

    elif doc_type == DocumentType.DISCHARGE_SUMMARY:
        adm_dt = data.get("admission_date")
        dis_dt = data.get("discharge_date")
        if adm_dt and dis_dt:
            try:
                d_adm = datetime.fromisoformat(str(adm_dt)[:19])
                d_dis = datetime.fromisoformat(str(dis_dt)[:19])
                if d_dis < d_adm:
                    errors.append({
                        "field": "discharge_date",
                        "rule_name": "chronological_inversion",
                        "message": "Hospital discharge date cannot precede admission date.",
                        "severity": "error",
                    })
            except Exception:
                pass

    # Compute rule validation score
    is_valid = len(errors) == 0
    rule_score = 1.0
    if errors:
        rule_score -= min(0.60, len(errors) * 0.30)
    if warnings:
        rule_score -= min(0.30, len(warnings) * 0.05)
    rule_score = max(0.0, min(1.0, round(rule_score, 2)))

    return is_valid, rule_score, errors, warnings
