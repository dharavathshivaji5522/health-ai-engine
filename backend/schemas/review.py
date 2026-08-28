from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from backend.database.models import ReviewStatus, DocumentType


class ReviewActionRequest(BaseModel):
    action: ReviewStatus = Field(..., description="APPROVED, EDITED, or REJECTED")
    reviewer: str = Field(default="clinician_reviewer", description="Name/ID of the reviewing clinician")
    reviewer_notes: Optional[str] = Field(None, description="Clinical notes or rationale for changes")
    edited_data: Optional[Dict[str, Any]] = Field(None, description="Updated structured JSON if action is EDITED")


class ReviewItemResponse(BaseModel):
    document_id: str
    filename: str
    document_type: DocumentType
    uploaded_at: datetime
    overall_confidence: float
    review_status: ReviewStatus
    warnings_count: int
    errors_count: int
    patient_name_detected: Optional[str] = None
    patient_id: Optional[int] = None


class ReviewQueueResponse(BaseModel):
    total_pending: int
    items: List[ReviewItemResponse] = Field(default_factory=list)
