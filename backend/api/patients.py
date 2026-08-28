from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database.connection import get_db
from backend.database.models import Patient, Medication, Observation, DiagnosticReport, Condition, Procedure
from backend.database.crud import (
    create_patient,
    get_patient_by_id,
    get_patient_by_mrn,
    list_patients,
)
from backend.schemas.patient import (
    PatientCreate,
    PatientUpdate,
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
                    blood_group=full_p.blood_group,
                    preferred_language=full_p.preferred_language or "English",
                    primary_physician=full_p.primary_physician,
                    active_conditions_count=len([c for c in full_p.conditions if c.clinical_status == "active"]),
                    active_medications_count=len([m for m in full_p.medications if m.status == "active"]),
                    total_documents_count=len(full_p.documents),
                    recent_encounter_date=max([e.encounter_date for e in full_p.encounters], default=None),
                    critical_alerts=full_p.critical_alerts or [],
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
        blood_group=patient_in.blood_group,
        preferred_language=patient_in.preferred_language,
        allergies=patient_in.allergies,
        past_medical_history=patient_in.past_medical_history,
        immunizations=patient_in.immunizations,
        family_history=patient_in.family_history,
        social_history=patient_in.social_history,
        critical_alerts=patient_in.critical_alerts,
        emergency_contact_name=patient_in.emergency_contact_name,
        emergency_contact_relationship=patient_in.emergency_contact_relationship,
        emergency_contact_phone=patient_in.emergency_contact_phone,
        primary_physician=patient_in.primary_physician,
        care_facility=patient_in.care_facility,
        next_followup_date=patient_in.next_followup_date,
        vital_signs_summary=patient_in.vital_signs_summary,
    )
    return patient


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient_details(patient_id: int, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient_details(patient_id: int, patient_update: PatientUpdate, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    update_data = patient_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(patient, field, value)

    await db.commit()
    await db.refresh(patient)
    return patient


@router.get("/{patient_id}/clinical-profile")
async def get_patient_clinical_profile(patient_id: int, db: AsyncSession = Depends(get_db)):
    """Returns a consolidated summary of clinical profile, safety alerts, history, and vitals."""
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    return {
        "patient_id": patient.patient_id,
        "full_name": f"{patient.first_name} {patient.last_name}",
        "blood_group": patient.blood_group,
        "preferred_language": patient.preferred_language,
        "critical_alerts": patient.critical_alerts or [],
        "allergies": patient.allergies or [],
        "past_medical_history": patient.past_medical_history or [],
        "immunizations": patient.immunizations or [],
        "family_history": patient.family_history or [],
        "social_history": patient.social_history or {},
        "care_team": {
            "primary_physician": patient.primary_physician,
            "care_facility": patient.care_facility,
            "next_followup_date": patient.next_followup_date,
            "emergency_contact": {
                "name": patient.emergency_contact_name,
                "relationship": patient.emergency_contact_relationship,
                "phone": patient.emergency_contact_phone,
            },
        },
        "vital_signs": patient.vital_signs_summary or {},
        "active_conditions": [
            {
                "id": c.id,
                "condition_name": c.condition_name,
                "snomed_code": c.snomed_code,
                "icd10_code": c.icd10_code,
                "clinical_status": c.clinical_status,
                "onset_date": c.onset_date,
            }
            for c in patient.conditions
        ],
        "active_medications": [
            {
                "id": m.id,
                "drug_name": m.drug_name,
                "dosage": m.dosage,
                "frequency": m.frequency,
                "status": m.status,
                "instructions": m.instructions,
            }
            for m in patient.medications
        ],
        "previous_procedures": [
            {
                "id": pr.id,
                "procedure_name": pr.procedure_name,
                "snomed_code": pr.snomed_code,
                "procedure_date": pr.procedure_date,
                "outcome": pr.outcome,
            }
            for pr in patient.procedures
        ],
        "insurance_policies": [
            {
                "id": ins.id,
                "payer_name": ins.payer_name,
                "policy_number": ins.policy_number,
                "group_number": ins.group_number,
                "coverage_type": ins.coverage_type,
                "status": ins.status,
            }
            for ins in patient.insurance_policies
        ],
    }


@router.get("/{patient_id}/conditions")
async def get_patient_conditions(patient_id: int, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return [
        {
            "id": c.id,
            "condition_name": c.condition_name,
            "snomed_code": c.snomed_code,
            "icd10_code": c.icd10_code,
            "clinical_status": c.clinical_status,
            "onset_date": c.onset_date,
            "encounter_id": c.encounter_id,
            "document_id": c.document_id,
        }
        for c in patient.conditions
    ]


@router.get("/{patient_id}/procedures")
async def get_patient_procedures(patient_id: int, db: AsyncSession = Depends(get_db)):
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return [
        {
            "id": pr.id,
            "procedure_name": pr.procedure_name,
            "snomed_code": pr.snomed_code,
            "procedure_date": pr.procedure_date,
            "outcome": pr.outcome,
            "notes": pr.notes,
            "encounter_id": pr.encounter_id,
            "document_id": pr.document_id,
        }
        for pr in patient.procedures
    ]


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
