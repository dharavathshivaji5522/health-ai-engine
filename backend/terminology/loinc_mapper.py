import re
from typing import Optional, Tuple, Dict, Any

class LOINCMapper:
    """
    Standardized LOINC ontology lookup and synonym normalization engine.
    """

    LOINC_DIRECTORY: Dict[str, Dict[str, Any]] = {
        "718-7": {
            "code": "718-7",
            "name": "Hemoglobin [Mass/volume] in Blood",
            "canonical_name": "Hemoglobin",
            "category": "laboratory",
            "standard_units": "g/dL",
            "synonyms": ["hb", "hgb", "hemoglobin", "haemoglobin", "total hemoglobin", "blood hemoglobin"],
        },
        "6690-2": {
            "code": "6690-2",
            "name": "Leukocytes [#/volume] in Blood by Automated count",
            "canonical_name": "White blood cell count",
            "category": "laboratory",
            "standard_units": "10*3/uL",
            "synonyms": ["wbc", "white blood cell count", "leukocytes", "white blood cells", "total wbc", "leukocyte count"],
        },
        "777-3": {
            "code": "777-3",
            "name": "Platelets [#/volume] in Blood by Automated count",
            "canonical_name": "Platelet count",
            "category": "laboratory",
            "standard_units": "10*3/uL",
            "synonyms": ["platelets", "platelet count", "plt", "thrombocytes"],
        },
        "1558-6": {
            "code": "1558-6",
            "name": "Fasting glucose [Mass/volume] in Serum or Plasma",
            "canonical_name": "Glucose",
            "category": "laboratory",
            "standard_units": "mg/dL",
            "synonyms": ["glucose", "fasting blood sugar", "fbs", "fasting glucose", "blood sugar", "serum glucose", "plasma glucose"],
        },
        "4548-4": {
            "code": "4548-4",
            "name": "Hemoglobin A1c/Hemoglobin.total in Blood",
            "canonical_name": "Hemoglobin A1c",
            "category": "laboratory",
            "standard_units": "%",
            "synonyms": ["hba1c", "a1c", "glycated hemoglobin", "hemoglobin a1c", "glycosylated hemoglobin"],
        },
        "2160-0": {
            "code": "2160-0",
            "name": "Creatinine [Mass/volume] in Serum or Plasma",
            "canonical_name": "Creatinine",
            "category": "laboratory",
            "standard_units": "mg/dL",
            "synonyms": ["creatinine", "serum creatinine", "creat", "cr", "plasma creatinine"],
        },
        "3094-0": {
            "code": "3094-0",
            "name": "Urea nitrogen [Mass/volume] in Serum or Plasma",
            "canonical_name": "Blood urea nitrogen",
            "category": "laboratory",
            "standard_units": "mg/dL",
            "synonyms": ["bun", "blood urea nitrogen", "urea nitrogen", "serum urea"],
        },
        "2823-3": {
            "code": "2823-3",
            "name": "Potassium [Moles/volume] in Serum or Plasma",
            "canonical_name": "Potassium",
            "category": "laboratory",
            "standard_units": "mmol/L",
            "synonyms": ["potassium", "k+", "serum potassium", "k"],
        },
        "2951-2": {
            "code": "2951-2",
            "name": "Sodium [Moles/volume] in Serum or Plasma",
            "canonical_name": "Sodium",
            "category": "laboratory",
            "standard_units": "mmol/L",
            "synonyms": ["sodium", "na+", "serum sodium", "na"],
        },
        "8480-6": {
            "code": "8480-6",
            "name": "Systolic blood pressure",
            "canonical_name": "Systolic blood pressure",
            "category": "vital-signs",
            "standard_units": "mmHg",
            "synonyms": ["systolic bp", "sbp", "systolic", "blood pressure systolic"],
        },
        "8462-4": {
            "code": "8462-4",
            "name": "Diastolic blood pressure",
            "canonical_name": "Diastolic blood pressure",
            "category": "vital-signs",
            "standard_units": "mmHg",
            "synonyms": ["diastolic bp", "dbp", "diastolic", "blood pressure diastolic"],
        },
    }

    @classmethod
    def map_term(cls, term: str) -> Tuple[Optional[str], str, float]:
        """
        Maps raw analyte/test term to LOINC code, normalized name, and matching confidence.
        Returns:
            (loinc_code: Optional[str], normalized_name: str, confidence: float)
        """
        clean_term = re.sub(r"[^a-zA-Z0-9\s]", " ", term.lower()).strip()
        clean_term = re.sub(r"\s+", " ", clean_term)

        # Check exact LOINC code provided directly (e.g., "718-7")
        if clean_term in cls.LOINC_DIRECTORY:
            entry = cls.LOINC_DIRECTORY[clean_term]
            return entry["code"], entry["canonical_name"], 1.0

        # Check exact synonym match
        for code, entry in cls.LOINC_DIRECTORY.items():
            for syn in entry["synonyms"]:
                if clean_term == syn:
                    return code, entry["canonical_name"], 1.0

        # Check substring match
        for code, entry in cls.LOINC_DIRECTORY.items():
            for syn in entry["synonyms"]:
                if syn in clean_term or clean_term in syn:
                    return code, entry["canonical_name"], 0.90

        # Fallback: title case normalized term without LOINC code
        return None, term.strip().title(), 0.50
