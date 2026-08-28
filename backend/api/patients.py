from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database.connection import get_db
from backend.database.models import Patient, Medication, Observation, DiagnosticReport, Condition
from backend.database.crud import (
    create_patient,
    get_patient_by_id,
    get_patient_by_mrn,
    list_patients,
)
from backend.schemas.patient import (
    PatientCreate,
    PatientResponse,
    PatientSummary,
)
from backend.fhir.bundle import build_fhir_patient_bundle

router = APIRouter()


@router.get("/", response_model=List[PatientSummary])
async def get_patients(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """Lists all structured patient records with summary counts."""
    patients = await list_patients(db, skip=skip, limit=limit)
    summaries = []
    for p in patients:
        full_p = await get_patient_by_id(db, p.id)
        if full_p:
            summaries.append(
                PatientSummary(
                    id=full_p.id,
                    patient_id=full_p.patient_id,
                    full_name=f"{full_p.first_name} {full_p.last_name}",
                    date_of_birth=full_p.date_of_birth,
                    gender=full_p.gender,
                    active_conditions_count=len([c for c in full_p.conditions if c.clinical_status == "active"]),
                    active_medications_count=len([m for m in full_p.medications if m.status == "active"]),
                    total_documents_count=len(full_p.documents),
                    recent_encounter_date=max([e.encounter_date for e in full_p.encounters], default=None),
                )
            )
    return summaries


@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_new_patient(patient_in: PatientCreate, db: AsyncSession = Depends(get_db)):
    existing = await get_patient_by_mrn(db, patient_in.patient_id)
    if existing:
        raise HTTPException(status_code=400, detail=f"Patient with MRN '{patient_in.patient_id}' already exists.")

    patient = await create_patient(
        db=db,
        patient_id=patient_in.patient_id,
        first_name=patient_in.first_name,
        last_name=patient_in.last_name,
        date_of_birth=patient_in.date_of_birth,
        gender=patient_in.gender,
        contact_phone=patient_in.contact_phone,
        contact_email=patient_in.contact_email,
        address=patient_in.address,
    )
    return patient


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient_details(patient_id: int, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/{patient_id}/medications")
async def get_patient_medications(patient_id: int, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return [
        {
            "id": m.id,
            "drug_name": m.drug_name,
            "dosage": m.dosage,
            "form": m.form,
            "frequency": m.frequency,
            "duration": m.duration,
            "instructions": m.instructions,
            "prescribed_date": m.prescribed_date,
            "status": m.status,
            "encounter_id": m.encounter_id,
            "document_id": m.document_id,
        }
        for m in patient.medications
    ]


@router.get("/{patient_id}/observations")
async def get_patient_observations(patient_id: int, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return [
        {
            "id": o.id,
            "test_name": o.test_name,
            "normalized_test_name": o.normalized_test_name,
            "loinc_code": o.loinc_code,
            "result_value": o.result_value,
            "numeric_value": o.numeric_value,
            "units": o.units,
            "reference_range": o.reference_range,
            "abnormal_flag": o.abnormal_flag,
            "observation_date": o.observation_date,
            "document_id": o.document_id,
        }
        for o in patient.observations
    ]


@router.get("/{patient_id}/reports")
async def get_patient_reports(patient_id: int, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return [
        {
            "id": r.id,
            "report_type": r.report_type,
            "modality": r.modality,
            "body_site": r.body_site,
            "findings": r.findings,
            "impression": r.impression,
            "report_date": r.report_date,
            "status": r.status,
            "document_id": r.document_id,
        }
        for r in patient.diagnostic_reports
    ]


@router.get("/{patient_id}/fhir")
async def get_patient_fhir_bundle(patient_id: int, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    """Generates and returns a complete, standards-compliant HL7 FHIR R4 Bundle for the patient."""
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    bundle = build_fhir_patient_bundle(patient)
    return bundle


@router.get("/{patient_id}/timeline")
async def get_patient_timeline_alias(patient_id: int, db: AsyncSession = Depends(get_db)):
    """Direct alias for patient clinical timeline."""
    from backend.api.reports import get_patient_timeline
    return await get_patient_timeline(patient_id=patient_id, db=db)


@router.get("/{patient_id}/lab-trends")
async def get_patient_lab_trends_alias(patient_id: int, db: AsyncSession = Depends(get_db)):
    """Direct alias for patient longitudinal lab trends."""
    from backend.api.reports import get_patient_lab_trends
    return await get_patient_lab_trends(patient_id=patient_id, db=db)


@router.get("/{patient_id}/insurance")
async def get_patient_insurance_alias(patient_id: int, db: AsyncSession = Depends(get_db)):
    """Direct alias for patient insurance and claim package."""
    from backend.api.insurance import get_patient_insurance_evidence
    return await get_patient_insurance_evidence(patient_id=patient_id, db=db)

