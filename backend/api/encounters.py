from typing import List, Optional, Dict, Any
from datetime import datetime, UTC
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database.connection import get_db
from backend.database.models import Encounter, EncounterType, Patient


class EncounterCreate(BaseModel):
    patient_id: int
    encounter_type: EncounterType = EncounterType.CONSULTATION
    encounter_date: datetime = Field(default_factory=lambda: datetime.now(UTC))
    facility_name: str = "Metropolitan General Hospital"
    provider_name: Optional[str] = None
    reason_for_visit: Optional[str] = None
    document_id: Optional[str] = None


router = APIRouter()


@router.get("/")
async def list_all_encounters(patient_id: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    stmt = select(Encounter)
    if patient_id:
        stmt = stmt.where(Encounter.patient_id == patient_id)
    stmt = stmt.order_by(Encounter.encounter_date.desc())
    result = await db.execute(stmt)
    encounters = result.scalars().all()
    return [
        {
            "id": e.id,
            "patient_id": e.patient_id,
            "encounter_type": e.encounter_type.value,
            "encounter_date": e.encounter_date,
            "facility_name": e.facility_name,
            "provider_name": e.provider_name,
            "reason_for_visit": e.reason_for_visit,
            "status": e.status,
            "document_id": e.document_id,
        }
        for e in encounters
    ]


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_new_encounter(enc_in: EncounterCreate, db: AsyncSession = Depends(get_db)):
    p = await db.get(Patient, enc_in.patient_id)
    if not p:
        raise HTTPException(status_code=404, detail="Patient not found")

    enc = Encounter(
        patient_id=enc_in.patient_id,
        document_id=enc_in.document_id,
        encounter_type=enc_in.encounter_type,
        encounter_date=enc_in.encounter_date.replace(tzinfo=None) if enc_in.encounter_date.tzinfo else enc_in.encounter_date,
        facility_name=enc_in.facility_name,
        provider_name=enc_in.provider_name,
        reason_for_visit=enc_in.reason_for_visit,
    )
    db.add(enc)
    await db.commit()
    await db.refresh(enc)
    return {"id": enc.id, "status": "created", "encounter_date": enc.encounter_date}
