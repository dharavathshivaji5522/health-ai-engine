from typing import Optional, Tuple, Dict, Any

class ICD10Mapper:
    """
    Standardized ICD-10-CM disease and diagnostic coding mapper.
    """

    ICD10_DIRECTORY: Dict[str, Dict[str, Any]] = {
        "E11.9": {
            "code": "E11.9",
            "name": "Type 2 diabetes mellitus without complications",
            "synonyms": ["type 2 diabetes", "t2dm", "diabetes type 2", "e11.9"],
        },
        "I10": {
            "code": "I10",
            "name": "Essential (primary) hypertension",
            "synonyms": ["essential hypertension", "hypertension", "htn", "i10", "high blood pressure", "hypertensive urgency"],
        },
        "R51.9": {
            "code": "R51.9",
            "name": "Headache, unspecified",
            "synonyms": ["headache", "occipital headache", "cephalgia"],
        },
    }

    @classmethod
    def map_term(cls, term: str) -> Tuple[Optional[str], str, float]:
        clean_term = term.lower().strip()
        for code, entry in cls.ICD10_DIRECTORY.items():
            for syn in entry["synonyms"]:
                if syn == clean_term or syn in clean_term or clean_term in syn:
                    return code, entry["name"], 0.95
        return None, term.strip(), 0.50
