from typing import Dict, Any, Tuple
from backend.config import settings
from backend.database.models import ReviewStatus


class ConfidenceCalculator:
    """
    Computes multi-factor confidence scores for clinical document intelligence.
    Formula:
        Overall Confidence = 0.35 * Extraction + 0.25 * OCR + 0.20 * Rules + 0.20 * Terminology
    """

    @classmethod
    def calculate_confidence(
        cls,
        extraction_confidence: float = 0.95,
        ocr_quality: float = 0.95,
        rule_validation_score: float = 1.0,
        terminology_match_score: float = 1.0,
        has_critical_errors: bool = False,
    ) -> Tuple[float, ReviewStatus, str]:
        """
        Returns:
            (overall_confidence: float, review_status: ReviewStatus, recommendation: str)
        """
        # Clamp inputs
        ext_c = max(0.0, min(1.0, float(extraction_confidence)))
        ocr_c = max(0.0, min(1.0, float(ocr_quality)))
        rul_c = max(0.0, min(1.0, float(rule_validation_score)))
        ter_c = max(0.0, min(1.0, float(terminology_match_score)))

        overall = (
            0.35 * ext_c
            + 0.25 * ocr_c
            + 0.20 * rul_c
            + 0.20 * ter_c
        )

        overall = round(max(0.0, min(1.0, overall)), 3)

        if has_critical_errors:
            return overall, ReviewStatus.PENDING, "Mandatory human review: Critical validation errors flagged."

        if overall >= settings.CONFIDENCE_THRESHOLD_AUTO_ACCEPT:
            return overall, ReviewStatus.AUTO_VERIFIED, "Auto-accept candidate: High multi-factor confidence score."
        elif overall >= settings.CONFIDENCE_THRESHOLD_REVIEW_RECOMMENDED:
            return overall, ReviewStatus.PENDING, "Review recommended: Moderate confidence score."
        else:
            return overall, ReviewStatus.PENDING, "Mandatory review: Low confidence score or significant ambiguity."
