from typing import Dict, Any, Tuple

# Physiological plausibility limits for laboratory tests (min, max, standard units)
LAB_PHYSIOLOGICAL_RANGES: Dict[str, Dict[str, Any]] = {
    "hemoglobin": {"min": 1.0, "max": 28.0, "units": "g/dL"},
    "hgb": {"min": 1.0, "max": 28.0, "units": "g/dL"},
    "white blood cell count": {"min": 0.1, "max": 200.0, "units": "x10^3/uL"},
    "wbc": {"min": 0.1, "max": 200.0, "units": "x10^3/uL"},
    "platelet count": {"min": 1.0, "max": 2000.0, "units": "x10^3/uL"},
    "platelets": {"min": 1.0, "max": 2000.0, "units": "x10^3/uL"},
    "fasting blood glucose": {"min": 15.0, "max": 1200.0, "units": "mg/dL"},
    "glucose": {"min": 15.0, "max": 1200.0, "units": "mg/dL"},
    "blood sugar": {"min": 15.0, "max": 1200.0, "units": "mg/dL"},
    "hemoglobin a1c": {"min": 2.0, "max": 22.0, "units": "%"},
    "hba1c": {"min": 2.0, "max": 22.0, "units": "%"},
    "serum creatinine": {"min": 0.1, "max": 30.0, "units": "mg/dL"},
    "creatinine": {"min": 0.1, "max": 30.0, "units": "mg/dL"},
    "blood urea nitrogen": {"min": 1.0, "max": 250.0, "units": "mg/dL"},
    "bun": {"min": 1.0, "max": 250.0, "units": "mg/dL"},
    "potassium": {"min": 1.0, "max": 10.0, "units": "mmol/L"},
    "sodium": {"min": 90.0, "max": 190.0, "units": "mmol/L"},
}

# Standard medication frequency valid values
VALID_FREQUENCIES = [
    "qd", "daily", "once daily", "bid", "twice daily", "tid", "three times daily",
    "qid", "four times daily", "q4h", "q6h", "q8h", "q12h", "prn", "as needed",
    "at bedtime", "qhs", "weekly", "monthly",
]
