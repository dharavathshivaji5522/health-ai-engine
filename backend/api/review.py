from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload

from backend.database.connection import get_db
from backend.database.models import Document, ValidationResult, ReviewStatus, ProcessingStatus, Patient
from backend.database.crud import submit_review_action, get_document_by_id
from backend.schemas.review import ReviewActionRequest, ReviewItemResponse, ReviewQueueResponse

router = APIRouter()


@router.get("/queue", response_model=ReviewQueueResponse)
async def get_review_queue(db: AsyncSession = Depends(get_db)):
    """
    Returns pending documents requiring clinical verification (confidence < 0.90 or validation flags).
    """
    stmt = (
        select(Document)
        .where(Document.processing_status.in_([ProcessingStatus.REVIEW_REQUIRED, ProcessingStatus.EXTRACTED, ProcessingStatus.VALIDATED]))
        .options(
            selectinload(Document.patient),
            selectinload(Document.validation_result),
            selectinload(Document.ai_extractions),
        )
        .order_by(desc(Document.uploaded_at))
    )
    result = await db.execute(stmt)
    docs = result.scalars().all()

    items: List[ReviewItemResponse] = []
    for d in docs:
        val = d.validation_result
        ext = d.ai_extractions[-1].raw_extraction_json if d.ai_extractions else {}
        patient_detected = ext.get("patient_name") or (f"{d.patient.first_name} {d.patient.last_name}" if d.patient else None)

        items.append(
            ReviewItemResponse(
                document_id=d.id,
                filename=d.filename,
                document_type=d.document_type,
                uploaded_at=d.uploaded_at,
                overall_confidence=val.overall_confidence if val else 0.85,
                review_status=val.review_status if val else ReviewStatus.PENDING,
                warnings_count=len(val.warnings) if val else 0,
                errors_count=len(val.validation_errors) if val else 0,
                patient_name_detected=patient_detected,
                patient_id=d.patient_id,
            )
        )

    return ReviewQueueResponse(
        total_pending=len(items),
        items=items,
    )


@router.post("/{document_id}", status_code=status.HTTP_200_OK)
async def submit_review_decision(
    document_id: str,
    action_in: ReviewActionRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Applies clinician decision (APPROVE, EDIT, REJECT) to an extracted document.
    Updates processing status, records edited payload if provided, and commits tamper-evident audit log.
    """
    doc = await get_document_by_id(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    result = await submit_review_action(
        db=db,
        document_id=document_id,
        action=action_in.action,
        reviewer=action_in.reviewer,
        reviewer_notes=action_in.reviewer_notes,
        edited_data=action_in.edited_data,
    )

    if not result:
        raise HTTPException(status_code=400, detail="Could not process review action for document.")

    return {
        "document_id": document_id,
        "action": action_in.action.value,
        "review_status": result.review_status.value,
        "processing_status": doc.processing_status.value,
        "reviewer": action_in.reviewer,
        "reviewed_at": result.reviewed_at,
    }
