from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.connection import get_db
from backend.database.crud import get_patient_by_id
from backend.schemas.insurance import InsuranceEvidenceResponse, InsurancePolicyResponse, ClaimSummaryResponse

router = APIRouter()


@router.get("/patients/{patient_id}", response_model=InsuranceEvidenceResponse)
async def get_patient_insurance_evidence(patient_id: int, db: AsyncSession = Depends(get_db)):
    """
    Compiles insurance policy coverage, hospitalization episodes, diagnoses,
    itemized medications, and claim-supporting source documents for clinical and billing review.
    """
    patient = await get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    active_policy = None
    if patient.insurance_policies:
        p = patient.insurance_policies[0]
        active_policy = InsurancePolicyResponse(
            id=p.id,
            payer_name=p.payer_name,
            policy_number=p.policy_number,
            group_number=p.group_number,
            coverage_type=p.coverage_type,
            valid_from=p.valid_from,
            valid_to=p.valid_to,
            status=p.status,
        )

    # Hospitalization episodes
    hospitalizations = [
        {
            "encounter_id": e.id,
            "admission_date": e.encounter_date.isoformat(),
            "facility": e.facility_name,
            "attending": e.provider_name,
            "reason": e.reason_for_visit,
            "document_id": e.document_id,
        }
        for e in patient.encounters
        if e.encounter_type.value in ["hospitalization", "discharge"]
    ]

    # Diagnoses
    diagnoses = [
        {
            "id": c.id,
            "name": c.condition_name,
            "icd10": c.icd10_code,
            "snomed": c.snomed_code,
            "status": c.clinical_status,
            "onset_date": c.onset_date.isoformat() if c.onset_date else None,
            "document_id": c.document_id,
        }
        for c in patient.conditions
    ]

    # Investigations
    investigations = [
        {
            "id": o.id,
            "test_name": o.test_name,
            "loinc": o.loinc_code,
            "result": f"{o.result_value} {o.units or ''}".strip(),
            "flag": o.abnormal_flag,
            "date": o.observation_date.isoformat(),
            "document_id": o.document_id,
        }
        for o in patient.observations
    ]

    # Medications
    meds = [
        {
            "id": m.id,
            "drug_name": m.drug_name,
            "dosage": m.dosage,
            "frequency": m.frequency,
            "duration": m.duration,
            "status": m.status,
            "prescribed_date": m.prescribed_date.isoformat(),
            "document_id": m.document_id,
        }
        for m in patient.medications
    ]

    # Claims
    claims_list = [
        ClaimSummaryResponse(
            id=c.id,
            claim_number=c.claim_number,
            total_amount=c.total_amount,
            currency=c.currency,
            service_date=c.service_date,
            status=c.status,
            claim_breakdown=c.claim_data or {},
        )
        for c in patient.claims
    ]

    # Supporting Documents
    source_docs = [
        {
            "id": d.id,
            "filename": d.filename,
            "type": d.document_type.value,
            "status": d.processing_status.value,
            "uploaded_at": d.uploaded_at.isoformat(),
        }
        for d in patient.documents
    ]

    return InsuranceEvidenceResponse(
        patient_id=patient.id,
        mrn=patient.patient_id,
        patient_name=f"{patient.first_name} {patient.last_name}",
        active_coverage=active_policy,
        hospitalization_episodes=hospitalizations,
        recorded_diagnoses=diagnoses,
        ordered_investigations=investigations,
        administered_medications=meds,
        claims=claims_list,
        source_documents=source_docs,
    )
