import uuid
from datetime import datetime, date, UTC
from typing import Optional, List, Dict, Any
from sqlalchemy import select, update, delete, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.database.models import (
    Patient,
    Document,
    OCRResult,
    AIExtraction,
    ValidationResult,
    Encounter,
    Medication,
    Observation,
    DiagnosticReport,
    Condition,
    Procedure,
    Insurance,
    Claim,
    AuditLog,
    DocumentType,
    ProcessingStatus,
    ReviewStatus,
    EncounterType,
    utc_now,
)


# ===========================================================================
# Audit Log Helper
# ===========================================================================
async def log_audit_event(
    db: AsyncSession,
    entity_type: str,
    entity_id: str,
    action: str,
    actor: str = "system",
    details: Optional[Dict[str, Any]] = None,
) -> AuditLog:
    log_entry = AuditLog(
        entity_type=entity_type,
        entity_id=str(entity_id),
        action=action,
        actor=actor,
        details=details or {},
        timestamp=utc_now(),
    )
    db.add(log_entry)
    await db.commit()
    await db.refresh(log_entry)
    return log_entry


# ===========================================================================
# Patient CRUD
# ===========================================================================
async def get_patient_by_id(db: AsyncSession, patient_id: int) -> Optional[Patient]:
    stmt = (
        select(Patient)
        .where(Patient.id == patient_id)
        .options(
            selectinload(Patient.documents),
            selectinload(Patient.encounters),
            selectinload(Patient.medications),
            selectinload(Patient.observations),
            selectinload(Patient.diagnostic_reports),
            selectinload(Patient.conditions),
            selectinload(Patient.procedures),
            selectinload(Patient.insurance_policies),
            selectinload(Patient.claims),
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_patient_by_mrn(db: AsyncSession, mrn: str) -> Optional[Patient]:
    stmt = select(Patient).where(Patient.patient_id == mrn)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def resolve_patient(db: AsyncSession, identifier: str) -> Optional[Patient]:
    """Resolves a patient either by numeric database ID or string MRN (patient_id)."""
    clean_id = str(identifier).strip()
    if clean_id.isdigit():
        p = await get_patient_by_id(db, int(clean_id))
        if p:
            return p
    p_mrn = await get_patient_by_mrn(db, clean_id)
    if p_mrn:
        return await get_patient_by_id(db, p_mrn.id)
    return None


async def list_patients(db: AsyncSession, skip: int = 0, limit: int = 100, query: Optional[str] = None) -> List[Patient]:
    stmt = select(Patient).offset(skip).limit(limit).order_by(Patient.id)
    if query and query.strip():
        q = f"%{query.strip()}%"
        stmt = (
            select(Patient)
            .where(
                (Patient.patient_id.ilike(q))
                | (Patient.first_name.ilike(q))
                | (Patient.last_name.ilike(q))
                | (Patient.contact_phone.ilike(q))
                | (Patient.contact_email.ilike(q))
            )
            .offset(skip)
            .limit(limit)
            .order_by(Patient.id)
        )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def generate_unique_patient_mrn(
    db: AsyncSession,
    first_name: str,
    last_name: str,
    date_of_birth: Optional[date] = None,
) -> str:
    """Generates a globally unique, clean Medical Record Number (MRN) matching the platform format."""
    stmt = select(Patient.id).order_by(desc(Patient.id)).limit(1)
    max_id = (await db.execute(stmt)).scalar_one_or_none() or 0
    next_num = max_id + 1

    fn_initial = (first_name.strip()[0] if first_name and first_name.strip() else "P").upper()
    ln_initial = (last_name.strip()[0] if last_name and last_name.strip() else "X").upper()
    year_suffix = date_of_birth.strftime("%y") if date_of_birth else "26"

    candidate_mrn = f"P{next_num:03d}-{fn_initial}{ln_initial}{year_suffix}"

    existing = await get_patient_by_mrn(db, candidate_mrn)
    if not existing:
        return candidate_mrn

    suffix = uuid.uuid4().hex[:3].upper()
    return f"P{next_num:03d}-{fn_initial}{ln_initial}{year_suffix}-{suffix}"


async def create_patient(
    db: AsyncSession,
    patient_id: str,
    first_name: str,
    last_name: str,
    date_of_birth: date,
    gender: str,
    contact_phone: Optional[str] = None,
    contact_email: Optional[str] = None,
    address: Optional[str] = None,
    blood_group: Optional[str] = None,
    preferred_language: Optional[str] = "English",
    allergies: Optional[List[dict]] = None,
    past_medical_history: Optional[List[dict]] = None,
    immunizations: Optional[List[dict]] = None,
    family_history: Optional[List[dict]] = None,
    social_history: Optional[dict] = None,
    critical_alerts: Optional[List[str]] = None,
    emergency_contact_name: Optional[str] = None,
    emergency_contact_relationship: Optional[str] = None,
    emergency_contact_phone: Optional[str] = None,
    primary_physician: Optional[str] = None,
    care_facility: Optional[str] = None,
    next_followup_date: Optional[str] = None,
    vital_signs_summary: Optional[dict] = None,
) -> Patient:
    patient = Patient(
        patient_id=patient_id,
        first_name=first_name,
        last_name=last_name,
        date_of_birth=date_of_birth,
        gender=gender,
        contact_phone=contact_phone,
        contact_email=contact_email,
        address=address,
        blood_group=blood_group,
        preferred_language=preferred_language or "English",
        allergies=allergies or [],
        past_medical_history=past_medical_history or [],
        immunizations=immunizations or [],
        family_history=family_history or [],
        social_history=social_history or {},
        critical_alerts=critical_alerts or [],
        emergency_contact_name=emergency_contact_name,
        emergency_contact_relationship=emergency_contact_relationship,
        emergency_contact_phone=emergency_contact_phone,
        primary_physician=primary_physician,
        care_facility=care_facility,
        next_followup_date=next_followup_date,
        vital_signs_summary=vital_signs_summary or {},
    )
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    await log_audit_event(
        db,
        entity_type="patient",
        entity_id=str(patient.id),
        action="create_patient",
        details={"patient_id": patient_id, "name": f"{first_name} {last_name}"},
    )
    return patient


async def get_or_create_patient_deterministic(
    db: AsyncSession,
    mrn: Optional[str] = None,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    date_of_birth: Optional[date] = None,
    gender: Optional[str] = None,
    contact_phone: Optional[str] = None,
    contact_email: Optional[str] = None,
    address: Optional[str] = None,
) -> Patient:
    """
    Deterministically resolves a single permanent Patient record.
    1. Looks up by exact MRN (patient_id).
    2. If not found by MRN, looks up by name and date of birth to prevent duplicates.
    3. If still not found, creates the single permanent Patient record.
    Guarantees that re-uploading documents for the same patient never duplicates the patient.
    """
    clean_mrn = str(mrn).strip() if mrn else None

    # 1. Lookup by exact MRN
    if clean_mrn:
        existing = await get_patient_by_mrn(db, clean_mrn)
        if existing:
            return existing

    # 2. Lookup by Name and Date of Birth
    clean_fn = str(first_name).strip() if first_name else None
    clean_ln = str(last_name).strip() if last_name else None

    if clean_fn and clean_ln and date_of_birth:
        stmt = select(Patient).where(
            Patient.first_name.ilike(clean_fn),
            Patient.last_name.ilike(clean_ln),
            Patient.date_of_birth == date_of_birth,
        )
        existing = (await db.execute(stmt)).scalars().first()
        if existing:
            return existing

    # 3. Create a permanent patient record
    final_mrn = clean_mrn
    if not final_mrn:
        fn_part = "".join(filter(str.isalnum, clean_fn or "P")).upper()[:1] or "P"
        ln_part = "".join(filter(str.isalnum, clean_ln or "XX")).upper()[:2] or "XX"
        dob_part = date_of_birth.strftime("%y%m") if date_of_birth else "0000"
        final_mrn = f"MRN-{fn_part}{ln_part}{dob_part}-{uuid.uuid4().hex[:4].upper()}"

    final_fn = clean_fn or "Unknown"
    final_ln = clean_ln or "Patient"
    final_dob = date_of_birth or date(1980, 1, 1)
    final_gender = (gender or "unknown").lower()
    if final_gender not in ["male", "female", "other", "unknown"]:
        final_gender = "unknown"

    patient = await create_patient(
        db=db,
        patient_id=final_mrn,
        first_name=final_fn,
        last_name=final_ln,
        date_of_birth=final_dob,
        gender=final_gender,
        contact_phone=contact_phone,
        contact_email=contact_email,
        address=address,
    )
    return patient



# ===========================================================================
# Document CRUD
# ===========================================================================
async def create_document(
    db: AsyncSession,
    filename: str,
    file_path: str,
    mime_type: str,
    file_size_bytes: int,
    sha256_hash: str,
    document_type: DocumentType = DocumentType.OTHER,
    patient_id: Optional[int] = None,
    document_id: Optional[str] = None,
) -> Document:
    doc = Document(
        id=document_id or str(uuid.uuid4()),
        filename=filename,
        file_path=file_path,
        mime_type=mime_type,
        file_size_bytes=file_size_bytes,
        sha256_hash=sha256_hash,
        document_type=document_type,
        processing_status=ProcessingStatus.UPLOADED,
        patient_id=patient_id,
        uploaded_at=utc_now(),
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    await log_audit_event(
        db,
        entity_type="document",
        entity_id=doc.id,
        action="upload",
        details={"filename": filename, "mime_type": mime_type, "size": file_size_bytes},
    )
    return doc


async def get_document_by_id(db: AsyncSession, document_id: str) -> Optional[Document]:
    stmt = (
        select(Document)
        .where((Document.id == document_id) | (Document.file_path.like(f"%{document_id}%")))
        .options(
            selectinload(Document.patient),
            selectinload(Document.ocr_result),
            selectinload(Document.ai_extractions),
            selectinload(Document.validation_result),
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_documents(
    db: AsyncSession,
    patient_id: Optional[int] = None,
    document_type: Optional[DocumentType] = None,
    status: Optional[ProcessingStatus] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Document]:
    stmt = select(Document).options(
        selectinload(Document.patient),
        selectinload(Document.ocr_result),
        selectinload(Document.ai_extractions),
        selectinload(Document.validation_result),
    )
    if patient_id:
        stmt = stmt.where(Document.patient_id == patient_id)
    if document_type:
        stmt = stmt.where(Document.document_type == document_type)
    if status:
        stmt = stmt.where(Document.processing_status == status)
    stmt = stmt.order_by(desc(Document.uploaded_at)).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def update_document_status(
    db: AsyncSession,
    document_id: str,
    status: ProcessingStatus,
    error_message: Optional[str] = None,
    document_type: Optional[DocumentType] = None,
) -> Optional[Document]:
    doc = await get_document_by_id(db, document_id)
    if not doc:
        return None
    doc.processing_status = status
    if error_message is not None:
        doc.error_message = error_message
    if document_type is not None:
        doc.document_type = document_type
    doc.processed_at = utc_now()
    await db.commit()
    await db.refresh(doc)
    await log_audit_event(
        db,
        entity_type="document",
        entity_id=doc.id,
        action="update_status",
        details={"status": status.value, "error": error_message},
    )
    return doc


# ===========================================================================
# OCR Results CRUD
# ===========================================================================
async def save_ocr_result(
    db: AsyncSession,
    document_id: str,
    raw_text: str,
    pages_count: int,
    layout_json: dict,
    ocr_confidence: float = 0.95,
    provider: str = "local_mock",
) -> OCRResult:
    # Delete existing if any
    stmt = select(OCRResult).where(OCRResult.document_id == document_id)
    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing:
        existing.raw_text = raw_text
        existing.pages_count = pages_count
        existing.layout_json = layout_json
        existing.ocr_confidence = ocr_confidence
        existing.provider = provider
        await db.commit()
        await db.refresh(existing)
        return existing

    ocr_res = OCRResult(
        document_id=document_id,
        raw_text=raw_text,
        pages_count=pages_count,
        layout_json=layout_json,
        ocr_confidence=ocr_confidence,
        provider=provider,
        created_at=utc_now(),
    )
    db.add(ocr_res)
    await db.commit()
    await db.refresh(ocr_res)
    await log_audit_event(
        db,
        entity_type="ocr_result",
        entity_id=str(ocr_res.id),
        action="save_ocr",
        details={"document_id": document_id, "pages": pages_count, "confidence": ocr_confidence},
    )
    return ocr_res


# ===========================================================================
# AI Extraction CRUD
# ===========================================================================
async def save_ai_extraction(
    db: AsyncSession,
    document_id: str,
    structured_schema_type: str,
    raw_extraction_json: dict,
    model_name: str = "azure-openai-gpt-4o",
    prompt_version: str = "v1.0",
    schema_version: str = "v1.0",
    extraction_confidence: float = 0.95,
) -> AIExtraction:
    extraction = AIExtraction(
        document_id=document_id,
        structured_schema_type=structured_schema_type,
        raw_extraction_json=raw_extraction_json,
        model_name=model_name,
        prompt_version=prompt_version,
        schema_version=schema_version,
        extraction_confidence=extraction_confidence,
        created_at=utc_now(),
    )
    db.add(extraction)
    await db.commit()
    await db.refresh(extraction)
    await log_audit_event(
        db,
        entity_type="ai_extraction",
        entity_id=str(extraction.id),
        action="save_ai_extraction",
        details={"document_id": document_id, "schema": structured_schema_type, "confidence": extraction_confidence},
    )
    return extraction


# ===========================================================================
# Validation Result CRUD
# ===========================================================================
async def save_validation_result(
    db: AsyncSession,
    document_id: str,
    is_valid: bool,
    rule_score: float,
    ocr_quality_score: float,
    extraction_score: float,
    terminology_score: float,
    overall_confidence: float,
    validation_errors: List[dict],
    warnings: List[dict],
    review_status: ReviewStatus = ReviewStatus.PENDING,
) -> ValidationResult:
    stmt = select(ValidationResult).where(ValidationResult.document_id == document_id)
    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing:
        existing.is_valid = is_valid
        existing.rule_score = rule_score
        existing.ocr_quality_score = ocr_quality_score
        existing.extraction_score = extraction_score
        existing.terminology_score = terminology_score
        existing.overall_confidence = overall_confidence
        existing.validation_errors = validation_errors
        existing.warnings = warnings
        existing.review_status = review_status
        await db.commit()
        await db.refresh(existing)
        return existing

    val_res = ValidationResult(
        document_id=document_id,
        is_valid=is_valid,
        rule_score=rule_score,
        ocr_quality_score=ocr_quality_score,
        extraction_score=extraction_score,
        terminology_score=terminology_score,
        overall_confidence=overall_confidence,
        validation_errors=validation_errors,
        warnings=warnings,
        review_status=review_status,
        created_at=utc_now(),
    )
    db.add(val_res)
    await db.commit()
    await db.refresh(val_res)
    await log_audit_event(
        db,
        entity_type="validation_result",
        entity_id=str(val_res.id),
        action="save_validation",
        details={"document_id": document_id, "is_valid": is_valid, "overall_confidence": overall_confidence},
    )
    return val_res


# ===========================================================================
# Review Actions CRUD
# ===========================================================================
async def submit_review_action(
    db: AsyncSession,
    document_id: str,
    action: ReviewStatus,
    reviewer: str = "clinician_reviewer",
    reviewer_notes: Optional[str] = None,
    edited_data: Optional[dict] = None,
) -> Optional[ValidationResult]:
    val_res = (await db.execute(select(ValidationResult).where(ValidationResult.document_id == document_id))).scalar_one_or_none()
    if not val_res:
        return None

    val_res.review_status = action
    val_res.reviewer_notes = reviewer_notes
    val_res.reviewed_at = utc_now()

    # If edited, update the AI extraction record
    if edited_data and action == ReviewStatus.EDITED:
        extraction = (
            await db.execute(
                select(AIExtraction)
                .where(AIExtraction.document_id == document_id)
                .order_by(desc(AIExtraction.created_at))
            )
        ).scalars().first()
        if extraction:
            extraction.raw_extraction_json = edited_data

    # Update document status based on action
    doc = await get_document_by_id(db, document_id)
    if doc:
        if action in [ReviewStatus.APPROVED, ReviewStatus.EDITED, ReviewStatus.AUTO_VERIFIED]:
            doc.processing_status = ProcessingStatus.VERIFIED
        elif action == ReviewStatus.REJECTED:
            doc.processing_status = ProcessingStatus.FAILED
            doc.error_message = f"Rejected during clinical review: {reviewer_notes}"

    await db.commit()
    await db.refresh(val_res)
    await log_audit_event(
        db,
        entity_type="review",
        entity_id=document_id,
        action=f"review_{action.value.lower()}",
        actor=reviewer,
        details={"notes": reviewer_notes, "status": action.value},
    )

    # Re-sync clinical entities if approved or edited
    if action in [ReviewStatus.APPROVED, ReviewStatus.EDITED, ReviewStatus.AUTO_VERIFIED]:
        await sync_extracted_clinical_entities(db, document_id)

    return val_res


# ===========================================================================
# Clinical Entity Relational Synchronization
# ===========================================================================
async def sync_extracted_clinical_entities(
    db: AsyncSession,
    document_id: str,
) -> None:
    """
    Synchronizes structured clinical data (Medications, Observations, Encounters,
    Conditions, Procedures, DiagnosticReports) from a document's latest AI extraction
    into relational tables for the linked patient.
    """
    doc = await get_document_by_id(db, document_id)
    if not doc or not doc.patient_id or not doc.ai_extractions:
        return

    latest_extraction = doc.ai_extractions[-1].raw_extraction_json
    doc_type = doc.document_type

    # 1. Prescription synchronization
    if doc_type == DocumentType.PRESCRIPTION:
        medications_data = latest_extraction.get("medications", [])
        prescribed_date = utc_now()
        if latest_extraction.get("prescription_date"):
            try:
                prescribed_date = datetime.fromisoformat(str(latest_extraction["prescription_date"]))
            except Exception:
                pass

        # Create or update consultation encounter
        enc_stmt = select(Encounter).where(Encounter.document_id == doc.id)
        enc = (await db.execute(enc_stmt)).scalar_one_or_none()
        if not enc:
            enc = Encounter(
                patient_id=doc.patient_id,
                document_id=doc.id,
                encounter_type=EncounterType.CONSULTATION,
                encounter_date=prescribed_date,
                facility_name=latest_extraction.get("facility_name") or "Outpatient Clinic",
                provider_name=latest_extraction.get("prescriber_name") or "Attending Physician",
                reason_for_visit=", ".join(latest_extraction.get("indications", [])) if latest_extraction.get("indications") else "Prescription Order",
                status="finished",
                created_at=utc_now(),
            )
            db.add(enc)
            await db.flush()

        for med in medications_data:
            drug_name = med.get("drug_name")
            if not drug_name:
                continue
            dosage = med.get("dosage") or "As directed"
            existing_med = (
                await db.execute(
                    select(Medication).where(
                        Medication.document_id == doc.id,
                        Medication.drug_name == drug_name,
                    )
                )
            ).scalar_one_or_none()
            if not existing_med:
                new_med = Medication(
                    patient_id=doc.patient_id,
                    encounter_id=enc.id if enc else None,
                    document_id=doc.id,
                    drug_name=drug_name,
                    dosage=dosage,
                    form=med.get("form") or "oral tablet",
                    frequency=med.get("frequency") or "Daily",
                    duration=med.get("duration") or "Ongoing",
                    instructions=med.get("instructions") or f"Take {dosage} {med.get('frequency', '')}".strip(),
                    prescribed_date=prescribed_date,
                    status="active",
                    created_at=utc_now(),
                )
                db.add(new_med)

    # 2. Laboratory Report synchronization
    elif doc_type == DocumentType.LABORATORY_REPORT:
        obs_data = latest_extraction.get("observations", [])
        obs_date = utc_now()
        if latest_extraction.get("specimen_collection_date"):
            try:
                obs_date = datetime.fromisoformat(str(latest_extraction["specimen_collection_date"]))
            except Exception:
                pass

        # Create or update lab encounter
        enc_stmt = select(Encounter).where(Encounter.document_id == doc.id)
        enc = (await db.execute(enc_stmt)).scalar_one_or_none()
        if not enc:
            enc = Encounter(
                patient_id=doc.patient_id,
                document_id=doc.id,
                encounter_type=EncounterType.LAB_VISIT,
                encounter_date=obs_date,
                facility_name=latest_extraction.get("facility_name") or "Diagnostic Laboratory",
                provider_name=latest_extraction.get("ordering_provider") or "Clinical Pathologist",
                reason_for_visit="Diagnostic Laboratory Examination",
                status="finished",
                created_at=utc_now(),
            )
            db.add(enc)
            await db.flush()

        from backend.terminology.loinc_mapper import LOINCMapper
        for obs in obs_data:
            test_name = obs.get("test_name")
            if not test_name:
                continue
            loinc_code, norm_name, _ = LOINCMapper.map_term(test_name)
            result_val = str(obs.get("result_value", "")).strip()
            num_val = obs.get("numeric_value")
            if num_val is None and result_val:
                try:
                    import re
                    num_match = re.search(r"[-+]?\d*\.?\d+", result_val)
                    if num_match:
                        num_val = float(num_match.group())
                except Exception:
                    num_val = None

            existing_obs = (
                await db.execute(
                    select(Observation).where(
                        Observation.document_id == doc.id,
                        Observation.test_name == test_name,
                    )
                )
            ).scalar_one_or_none()
            if not existing_obs:
                new_obs = Observation(
                    patient_id=doc.patient_id,
                    encounter_id=enc.id if enc else None,
                    document_id=doc.id,
                    test_name=test_name,
                    normalized_test_name=norm_name,
                    loinc_code=loinc_code,
                    result_value=result_val or str(num_val or ""),
                    numeric_value=num_val,
                    units=obs.get("units") or "",
                    reference_range=obs.get("reference_range") or "",
                    abnormal_flag=obs.get("abnormal_flag") or "Normal",
                    observation_date=obs_date,
                    created_at=utc_now(),
                )
                db.add(new_obs)

    # 3. Discharge Summary synchronization
    elif doc_type == DocumentType.DISCHARGE_SUMMARY:
        adm_date = utc_now()
        if latest_extraction.get("admission_date"):
            try:
                adm_date = datetime.fromisoformat(str(latest_extraction["admission_date"]))
            except Exception:
                pass

        # Create or update hospitalization encounter
        enc_stmt = select(Encounter).where(Encounter.document_id == doc.id)
        enc = (await db.execute(enc_stmt)).scalar_one_or_none()
        if not enc:
            enc = Encounter(
                patient_id=doc.patient_id,
                document_id=doc.id,
                encounter_type=EncounterType.HOSPITALIZATION,
                encounter_date=adm_date,
                facility_name=latest_extraction.get("facility_name") or "Metropolitan General Hospital",
                provider_name=latest_extraction.get("attending_physician") or "Attending Physician",
                reason_for_visit=latest_extraction.get("primary_diagnosis") or "Inpatient Hospitalization & Discharge",
                status="finished",
                created_at=utc_now(),
            )
            db.add(enc)
            await db.flush()

        from backend.terminology.icd_mapper import ICD10Mapper
        from backend.terminology.snomed_mapper import SNOMEDMapper

        # Diagnoses / Conditions
        all_diagnoses = []
        if latest_extraction.get("primary_diagnosis"):
            all_diagnoses.append(latest_extraction["primary_diagnosis"])
        if isinstance(latest_extraction.get("secondary_diagnoses"), list):
            all_diagnoses.extend(latest_extraction["secondary_diagnoses"])

        for diag in all_diagnoses:
            if not diag:
                continue
            icd_code, icd_name, _ = ICD10Mapper.map_term(diag)
            snomed_code, snomed_name, _ = SNOMEDMapper.map_term(diag)
            existing_cond = (
                await db.execute(
                    select(Condition).where(
                        Condition.document_id == doc.id,
                        Condition.condition_name == diag,
                    )
                )
            ).scalar_one_or_none()
            if not existing_cond:
                new_cond = Condition(
                    patient_id=doc.patient_id,
                    encounter_id=enc.id if enc else None,
                    document_id=doc.id,
                    condition_name=diag,
                    icd10_code=icd_code,
                    snomed_code=snomed_code,
                    clinical_status="active",
                    onset_date=adm_date.date() if hasattr(adm_date, 'date') else None,
                    created_at=utc_now(),
                )
                db.add(new_cond)

        # Procedures
        for proc in latest_extraction.get("procedures_performed", []):
            if not proc:
                continue
            snomed_code, _, _ = SNOMEDMapper.map_term(proc)
            existing_proc = (
                await db.execute(
                    select(Procedure).where(
                        Procedure.document_id == doc.id,
                        Procedure.procedure_name == proc,
                    )
                )
            ).scalar_one_or_none()
            if not existing_proc:
                new_proc = Procedure(
                    patient_id=doc.patient_id,
                    encounter_id=enc.id if enc else None,
                    document_id=doc.id,
                    procedure_name=proc,
                    snomed_code=snomed_code,
                    procedure_date=adm_date,
                    outcome="Completed",
                    notes="Hospitalization procedure",
                    created_at=utc_now(),
                )
                db.add(new_proc)

        # Discharge Medications
        for med in latest_extraction.get("discharge_medications", []):
            drug_name = med.get("drug_name")
            if not drug_name:
                continue
            existing_med = (
                await db.execute(
                    select(Medication).where(
                        Medication.document_id == doc.id,
                        Medication.drug_name == drug_name,
                    )
                )
            ).scalar_one_or_none()
            if not existing_med:
                new_med = Medication(
                    patient_id=doc.patient_id,
                    encounter_id=enc.id if enc else None,
                    document_id=doc.id,
                    drug_name=drug_name,
                    dosage=med.get("dosage") or "As directed",
                    form="oral tablet",
                    frequency=med.get("frequency") or "Daily",
                    duration="Ongoing",
                    instructions=f"Take {med.get('dosage', '')} {med.get('frequency', '')}".strip(),
                    prescribed_date=adm_date,
                    status="active",
                    created_at=utc_now(),
                )
                db.add(new_med)

    # 4. Radiology / Pathology Report synchronization
    elif doc_type in [DocumentType.RADIOLOGY_REPORT, DocumentType.PATHOLOGY_REPORT]:
        rep_date = utc_now()
        if latest_extraction.get("report_date"):
            try:
                rep_date = datetime.fromisoformat(str(latest_extraction["report_date"]))
            except Exception:
                pass

        existing_rep = (
            await db.execute(
                select(DiagnosticReport).where(DiagnosticReport.document_id == doc.id)
            )
        ).scalar_one_or_none()
        if not existing_rep:
            new_rep = DiagnosticReport(
                patient_id=doc.patient_id,
                document_id=doc.id,
                report_type=doc_type.value.replace("_report", ""),
                modality=latest_extraction.get("modality") or "Imaging",
                body_site=latest_extraction.get("body_site") or "General",
                findings=latest_extraction.get("findings") or "Clinical findings recorded.",
                impression=latest_extraction.get("impression") or "Normal study.",
                radiologist_or_pathologist=latest_extraction.get("radiologist_or_pathologist") or "Attending Specialist",
                report_date=rep_date,
                status="final",
                created_at=utc_now(),
            )
            db.add(new_rep)

    await db.commit()

