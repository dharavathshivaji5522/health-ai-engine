from typing import Optional, Tuple, Dict, Any

class SNOMEDMapper:
    """
    Standardized SNOMED CT ontology lookup for conditions, disorders, and procedures.
    """

    SNOMED_DIRECTORY: Dict[str, Dict[str, Any]] = {
        "44054006": {
            "code": "44054006",
            "name": "Diabetes mellitus type 2 (disorder)",
            "canonical_name": "Type 2 Diabetes Mellitus",
            "synonyms": ["type 2 diabetes", "t2d", "t2dm", "diabetes mellitus type 2", "non-insulin-dependent diabetes"],
        },
        "59621000": {
            "code": "59621000",
            "name": "Essential hypertension (disorder)",
            "canonical_name": "Essential Hypertension",
            "synonyms": ["hypertension", "htn", "essential hypertension", "high blood pressure", "primary hypertension", "hypertensive urgency"],
        },
        "38341003": {
            "code": "38341003",
            "name": "Hypertensive disorder, systemic arterial (disorder)",
            "canonical_name": "Hypertensive Disorder",
            "synonyms": ["hypertensive disorder", "systemic hypertension"],
        },
        "268400002": {
            "code": "268400002",
            "name": "12 lead electrocardiogram (procedure)",
            "canonical_name": "12-Lead Electrocardiogram (ECG)",
            "synonyms": ["12 lead ecg", "12-lead electrocardiogram", "ecg", "ekg", "electrocardiogram"],
        },
        "168537006": {
            "code": "168537006",
            "name": "Plain radiography of chest (procedure)",
            "canonical_name": "Chest X-Ray",
            "synonyms": ["chest x-ray", "cxr", "chest radiograph", "plain chest x-ray"],
        },
    }

    @classmethod
    def map_term(cls, term: str) -> Tuple[Optional[str], str, float]:
        clean_term = term.lower().strip()
        for code, entry in cls.SNOMED_DIRECTORY.items():
            for syn in entry["synonyms"]:
                if syn == clean_term or syn in clean_term or clean_term in syn:
                    return code, entry["canonical_name"], 0.95
        return None, term.strip().title(), 0.50
