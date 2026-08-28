import re
import logging
from typing import Dict, Any, Tuple
from backend.database.models import DocumentType

logger = logging.getLogger("health_ai_engine.ai.classifier")


class DocumentClassifier:
    """
    Classifies clinical documents based on structural lexical patterns and healthcare keywords.
    """

    KEYWORD_PATTERNS = {
        DocumentType.PRESCRIPTION: [
            r"\b(prescription|rx|sig|dispense|refill|refills|tablet|capsule|mg\b|mcg\b|bid\b|qd\b|tid\b|prn\b|dr\.\s+[a-z]+|physician license)\b",
            r"\b(prescribing doctor|rx\s*#|take\s+\d+\s+tablet|oral daily)\b",
        ],
        DocumentType.LABORATORY_REPORT: [
            r"\b(laboratory|specimen|collection date|reference interval|reference range|loinc|cbc|cmp|hemoglobin|glucose|creatinine|urinalysis|platelet|wbc|hgb|hba1c)\b",
            r"\b(analyte|test name|result value|normal range|abnormal flag)\b",
        ],
        DocumentType.RADIOLOGY_REPORT: [
            r"\b(radiology|x-ray|ct scan|mri|ultrasound|mammography|findings|impression|technique|comparison|body site|radiologist)\b",
            r"\b(chest pa|computed tomography|magnetic resonance|attenuation|opacity)\b",
        ],
        DocumentType.PATHOLOGY_REPORT: [
            r"\b(pathology|biopsy|gross description|microscopic description|histopathology|surgical specimen|pathologist|malignant|benign|carcinoma)\b",
        ],
        DocumentType.DISCHARGE_SUMMARY: [
            r"\b(discharge summary|admission date|discharge date|hospital course|admission diagnosis|discharge diagnosis|attending physician|service:)\b",
            r"\b(admitted via|condition on discharge|discharge medications|follow-up appointment)\b",
        ],
    }

    @classmethod
    def classify_text(cls, raw_text: str) -> Dict[str, Any]:
        """
        Classifies document text and returns classification result dictionary.
        """
        lower_text = raw_text.lower()
        if not lower_text.strip():
            return {
                "document_type": DocumentType.OTHER,
                "classification_confidence": 0.50,
                "review_required": True,
                "reasoning": "Document text is empty or insufficient for reliable classification.",
            }

        scores: Dict[DocumentType, int] = {
            DocumentType.PRESCRIPTION: 0,
            DocumentType.LABORATORY_REPORT: 0,
            DocumentType.RADIOLOGY_REPORT: 0,
            DocumentType.PATHOLOGY_REPORT: 0,
            DocumentType.DISCHARGE_SUMMARY: 0,
        }

        # Match regex patterns
        for doc_type, patterns in cls.KEYWORD_PATTERNS.items():
            for pattern in patterns:
                matches = re.findall(pattern, lower_text)
                scores[doc_type] += len(matches)

        # Explicit Title Matching (gives high boost)
        first_500_chars = lower_text[:500]
        if "prescription" in first_500_chars or "clinical order" in first_500_chars:
            scores[DocumentType.PRESCRIPTION] += 8
        if "laboratory" in first_500_chars or "diagnostic laboratory" in first_500_chars:
            scores[DocumentType.LABORATORY_REPORT] += 8
        if "discharge summary" in first_500_chars or "hospital discharge" in first_500_chars:
            scores[DocumentType.DISCHARGE_SUMMARY] += 8
        if "radiology" in first_500_chars or "imaging report" in first_500_chars:
            scores[DocumentType.RADIOLOGY_REPORT] += 8
        if "pathology" in first_500_chars or "surgical pathology" in first_500_chars:
            scores[DocumentType.PATHOLOGY_REPORT] += 8

        # Determine winner
        best_type, best_score = max(scores.items(), key=lambda item: item[1])

        if best_score >= 8:
            confidence = 0.98
            review_required = False
            reason = f"High confidence lexical and structural match for {best_type.value} (score: {best_score})."
        elif best_score >= 3:
            confidence = 0.88
            review_required = False
            reason = f"Moderate confidence match for {best_type.value} (score: {best_score})."
        elif best_score > 0:
            confidence = 0.68
            review_required = True
            reason = f"Low confidence match for {best_type.value}. Human review recommended."
        else:
            best_type = DocumentType.OTHER
            confidence = 0.50
            review_required = True
            reason = "No definitive clinical document signatures identified."

        return {
            "document_type": best_type,
            "classification_confidence": round(confidence, 2),
            "review_required": review_required,
            "reasoning": reason,
        }
