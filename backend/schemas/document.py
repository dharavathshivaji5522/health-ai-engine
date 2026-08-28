from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from backend.database.models import DocumentType, ProcessingStatus, ReviewStatus


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    processing_status: ProcessingStatus
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ClassificationResponse(BaseModel):
    document_id: str
    document_type: DocumentType
    classification_confidence: float = Field(..., ge=0.0, le=1.0)
    review_required: bool
    reasoning: Optional[str] = None


class OCRLayoutItem(BaseModel):
    page_number: int
    lines: List[str] = Field(default_factory=list)
    confidence: float = 1.0


class OCRResponse(BaseModel):
    document_id: str
    raw_text: str
    pages_count: int
    ocr_confidence: float
    provider: str
    layout: Optional[Dict[str, Any]] = None


class ValidationDetail(BaseModel):
    field: Optional[str] = None
    rule_name: str
    message: str
    severity: str = "warning"  # warning, error, info


class ValidationResponse(BaseModel):
    document_id: str
    is_valid: bool
    rule_score: float
    ocr_quality_score: float
    extraction_score: float
    terminology_score: float
    overall_confidence: float
    review_status: ReviewStatus
    validation_errors: List[ValidationDetail] = Field(default_factory=list)
    warnings: List[ValidationDetail] = Field(default_factory=list)


class DocumentDetailResponse(BaseModel):
    id: str
    filename: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    document_type: DocumentType
    processing_status: ProcessingStatus
    patient_id: Optional[int] = None
    uploaded_at: datetime
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    # Provenance and structured data
    ocr_result: Optional[OCRResponse] = None
    latest_extraction: Optional[Dict[str, Any]] = None
    validation_result: Optional[ValidationResponse] = None

    model_config = ConfigDict(from_attributes=True)
