import enum
import uuid
from datetime import datetime, date, UTC
from typing import Optional, List, Any
from sqlalchemy import (
    String,
    Text,
    Integer,
    Float,
    Boolean,
    DateTime,
    Date,
    ForeignKey,
    Enum,
    JSON,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database.connection import Base


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class DocumentType(str, enum.Enum):
    PRESCRIPTION = "prescription"
    LABORATORY_REPORT = "laboratory_report"
    RADIOLOGY_REPORT = "radiology_report"
    PATHOLOGY_REPORT = "pathology_report"
    DISCHARGE_SUMMARY = "discharge_summary"
    OTHER = "other"


class ProcessingStatus(str, enum.Enum):
    UPLOADED = "UPLOADED"
    CLASSIFIED = "CLASSIFIED"
    OCR_COMPLETED = "OCR_COMPLETED"
    EXTRACTED = "EXTRACTED"
    VALIDATED = "VALIDATED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    VERIFIED = "VERIFIED"
    NORMALIZED = "NORMALIZED"
    FHIR_READY = "FHIR_READY"
    STORED = "STORED"
    FAILED = "FAILED"


class ReviewStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    EDITED = "EDITED"
    REJECTED = "REJECTED"
    AUTO_VERIFIED = "AUTO_VERIFIED"


class EncounterType(str, enum.Enum):
    CONSULTATION = "consultation"
    LAB_VISIT = "lab_visit"
    HOSPITALIZATION = "hospitalization"
    DISCHARGE = "discharge"
    EMERGENCY = "emergency"


# ---------------------------------------------------------------------------
# Patient Model
# ---------------------------------------------------------------------------
class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)  # MRN / Identifier
    first_name: Mapped[str] = mapped_column(String(128), nullable=False)
    last_name: Mapped[str] = mapped_column(String(128), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    gender: Mapped[str] = mapped_column(String(32), nullable=False)  # male, female, other, unknown
    contact_phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    contact_email: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Extended Demographics
    blood_group: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)  # e.g., "A+", "O-", "B+"
    preferred_language: Mapped[Optional[str]] = mapped_column(String(64), default="English", nullable=True)

    # Clinical Profile & Medical History
    allergies: Mapped[Optional[List[dict]]] = mapped_column(JSON, default=list, nullable=True)
    past_medical_history: Mapped[Optional[List[dict]]] = mapped_column(JSON, default=list, nullable=True)
    immunizations: Mapped[Optional[List[dict]]] = mapped_column(JSON, default=list, nullable=True)
    family_history: Mapped[Optional[List[dict]]] = mapped_column(JSON, default=list, nullable=True)
    social_history: Mapped[Optional[dict]] = mapped_column(JSON, default=dict, nullable=True)
    critical_alerts: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list, nullable=True)

    # Care Information & Emergency Contact
    emergency_contact_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    emergency_contact_relationship: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    emergency_contact_phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    primary_physician: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    care_facility: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    next_followup_date: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    # Vital Signs & Baseline Clinical Measurements
    vital_signs_summary: Mapped[Optional[dict]] = mapped_column(JSON, default=dict, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    documents: Mapped[List["Document"]] = relationship("Document", back_populates="patient", cascade="all, delete-orphan")
    encounters: Mapped[List["Encounter"]] = relationship("Encounter", back_populates="patient", cascade="all, delete-orphan")
    medications: Mapped[List["Medication"]] = relationship("Medication", back_populates="patient", cascade="all, delete-orphan")
    observations: Mapped[List["Observation"]] = relationship("Observation", back_populates="patient", cascade="all, delete-orphan")
    diagnostic_reports: Mapped[List["DiagnosticReport"]] = relationship("DiagnosticReport", back_populates="patient", cascade="all, delete-orphan")
    conditions: Mapped[List["Condition"]] = relationship("Condition", back_populates="patient", cascade="all, delete-orphan")
    procedures: Mapped[List["Procedure"]] = relationship("Procedure", back_populates="patient", cascade="all, delete-orphan")
    insurance_policies: Mapped[List["Insurance"]] = relationship("Insurance", back_populates="patient", cascade="all, delete-orphan")
    claims: Mapped[List["Claim"]] = relationship("Claim", back_populates="patient", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# Document Model
# ---------------------------------------------------------------------------
class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(128), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    document_type: Mapped[DocumentType] = mapped_column(
        Enum(DocumentType, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        default=DocumentType.OTHER,
        nullable=False,
    )
    processing_status: Mapped[ProcessingStatus] = mapped_column(
        Enum(ProcessingStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        default=ProcessingStatus.UPLOADED,
        nullable=False,
        index=True,
    )
    patient_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("patients.id", ondelete="SET NULL"), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    patient: Mapped[Optional["Patient"]] = relationship("Patient", back_populates="documents")
    ocr_result: Mapped[Optional["OCRResult"]] = relationship("OCRResult", back_populates="document", uselist=False, cascade="all, delete-orphan")
    ai_extractions: Mapped[List["AIExtraction"]] = relationship("AIExtraction", back_populates="document", cascade="all, delete-orphan")
    validation_result: Mapped[Optional["ValidationResult"]] = relationship("ValidationResult", back_populates="document", uselist=False, cascade="all, delete-orphan")
    encounters: Mapped[List["Encounter"]] = relationship("Encounter", back_populates="document")


# ---------------------------------------------------------------------------
# OCR Result Model
# ---------------------------------------------------------------------------
class OCRResult(Base):
    __tablename__ = "ocr_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_id: Mapped[str] = mapped_column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), unique=True, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    pages_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    layout_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # Pages, lines, bounding boxes, tables
    ocr_confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    provider: Mapped[str] = mapped_column(String(64), default="local_mock", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    document: Mapped["Document"] = relationship("Document", back_populates="ocr_result")


# ---------------------------------------------------------------------------
# AI Extraction Model
# ---------------------------------------------------------------------------
class AIExtraction(Base):
    __tablename__ = "ai_extractions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_id: Mapped[str] = mapped_column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    structured_schema_type: Mapped[str] = mapped_column(String(64), nullable=False)  # e.g., "prescription", "laboratory_report"
    raw_extraction_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    model_name: Mapped[str] = mapped_column(String(128), default="azure-openai-gpt-4o", nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(32), default="v1.0", nullable=False)
    schema_version: Mapped[str] = mapped_column(String(32), default="v1.0", nullable=False)
    extraction_confidence: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    document: Mapped["Document"] = relationship("Document", back_populates="ai_extractions")


# ---------------------------------------------------------------------------
# Validation Result Model
# ---------------------------------------------------------------------------
class ValidationResult(Base):
    __tablename__ = "validation_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_id: Mapped[str] = mapped_column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), unique=True, nullable=False)
    is_valid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    rule_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    ocr_quality_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    extraction_score: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    terminology_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    overall_confidence: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    validation_errors: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)
    warnings: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)
    review_status: Mapped[ReviewStatus] = mapped_column(
        Enum(ReviewStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        default=ReviewStatus.PENDING,
        nullable=False,
    )
    reviewer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    document: Mapped["Document"] = relationship("Document", back_populates="validation_result")


# ---------------------------------------------------------------------------
# Encounter Model
# ---------------------------------------------------------------------------
class Encounter(Base):
    __tablename__ = "encounters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    document_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    encounter_type: Mapped[EncounterType] = mapped_column(
        Enum(EncounterType, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        default=EncounterType.CONSULTATION,
        nullable=False,
    )
    encounter_date: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False, index=True)
    facility_name: Mapped[str] = mapped_column(String(255), default="General Healthcare Center", nullable=False)
    provider_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    reason_for_visit: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="finished", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="encounters")
    document: Mapped[Optional["Document"]] = relationship("Document", back_populates="encounters")
    medications: Mapped[List["Medication"]] = relationship("Medication", back_populates="encounter")
    observations: Mapped[List["Observation"]] = relationship("Observation", back_populates="encounter")
    diagnostic_reports: Mapped[List["DiagnosticReport"]] = relationship("DiagnosticReport", back_populates="encounter")
    conditions: Mapped[List["Condition"]] = relationship("Condition", back_populates="encounter")
    procedures: Mapped[List["Procedure"]] = relationship("Procedure", back_populates="encounter")
    claims: Mapped[List["Claim"]] = relationship("Claim", back_populates="encounter")


# ---------------------------------------------------------------------------
# Medication Model
# ---------------------------------------------------------------------------
class Medication(Base):
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    encounter_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("encounters.id", ondelete="SET NULL"), nullable=True)
    document_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    drug_name: Mapped[str] = mapped_column(String(255), nullable=False)
    dosage: Mapped[str] = mapped_column(String(128), nullable=False)  # e.g., "500 mg"
    form: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)  # tablet, capsule, solution
    frequency: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)  # e.g., "Twice daily with meals"
    duration: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)  # e.g., "30 days"
    instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rxnorm_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    prescribed_date: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="medications")
    encounter: Mapped[Optional["Encounter"]] = relationship("Encounter", back_populates="medications")


# ---------------------------------------------------------------------------
# Observation (Lab & Vitals) Model
# ---------------------------------------------------------------------------
class Observation(Base):
    __tablename__ = "observations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    encounter_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("encounters.id", ondelete="SET NULL"), nullable=True)
    document_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    test_name: Mapped[str] = mapped_column(String(255), nullable=False)
    normalized_test_name: Mapped[str] = mapped_column(String(255), nullable=False)
    loinc_code: Mapped[Optional[str]] = mapped_column(String(32), index=True, nullable=True)
    result_value: Mapped[str] = mapped_column(String(128), nullable=False)
    numeric_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True, index=True)
    units: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    reference_range: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    abnormal_flag: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)  # Normal, High, Low, Critical
    interpretation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    observation_date: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="observations")
    encounter: Mapped[Optional["Encounter"]] = relationship("Encounter", back_populates="observations")


# ---------------------------------------------------------------------------
# Diagnostic Report Model
# ---------------------------------------------------------------------------
class DiagnosticReport(Base):
    __tablename__ = "diagnostic_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    encounter_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("encounters.id", ondelete="SET NULL"), nullable=True)
    document_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    report_type: Mapped[str] = mapped_column(String(128), nullable=False)  # radiology, pathology, laboratory
    modality: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)  # X-Ray, CT, MRI, Ultrasound
    body_site: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    findings: Mapped[Text] = mapped_column(Text, nullable=False)
    impression: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    radiologist_or_pathologist: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    report_date: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="final", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="diagnostic_reports")
    encounter: Mapped[Optional["Encounter"]] = relationship("Encounter", back_populates="diagnostic_reports")


# ---------------------------------------------------------------------------
# Condition (Diagnosis / Problem) Model
# ---------------------------------------------------------------------------
class Condition(Base):
    __tablename__ = "conditions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    encounter_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("encounters.id", ondelete="SET NULL"), nullable=True)
    document_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    condition_name: Mapped[str] = mapped_column(String(255), nullable=False)
    snomed_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    icd10_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    clinical_status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)  # active, resolved, recurrence
    onset_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="conditions")
    encounter: Mapped[Optional["Encounter"]] = relationship("Encounter", back_populates="conditions")


# ---------------------------------------------------------------------------
# Procedure Model
# ---------------------------------------------------------------------------
class Procedure(Base):
    __tablename__ = "procedures"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    encounter_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("encounters.id", ondelete="SET NULL"), nullable=True)
    document_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    procedure_name: Mapped[str] = mapped_column(String(255), nullable=False)
    snomed_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    procedure_date: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)
    outcome: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="procedures")
    encounter: Mapped[Optional["Encounter"]] = relationship("Encounter", back_populates="procedures")


# ---------------------------------------------------------------------------
# Insurance & Coverage Model
# ---------------------------------------------------------------------------
class Insurance(Base):
    __tablename__ = "insurance"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    payer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    policy_number: Mapped[str] = mapped_column(String(128), nullable=False)
    group_number: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    coverage_type: Mapped[str] = mapped_column(String(64), default="medical", nullable=False)
    valid_from: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    valid_to: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="insurance_policies")
    claims: Mapped[List["Claim"]] = relationship("Claim", back_populates="insurance")


# ---------------------------------------------------------------------------
# Claim Model
# ---------------------------------------------------------------------------
class Claim(Base):
    __tablename__ = "claims"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    encounter_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("encounters.id", ondelete="SET NULL"), nullable=True)
    insurance_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("insurance.id", ondelete="SET NULL"), nullable=True)
    claim_number: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    total_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    service_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    claim_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # Breakdown of itemized charges & supporting doc links
    status: Mapped[str] = mapped_column(String(32), default="submitted", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="claims")
    encounter: Mapped[Optional["Encounter"]] = relationship("Encounter", back_populates="claims")
    insurance: Mapped[Optional["Insurance"]] = relationship("Insurance", back_populates="claims")


# ---------------------------------------------------------------------------
# Audit Log Model
# ---------------------------------------------------------------------------
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)  # document, extraction, patient, fhir
    entity_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(64), nullable=False)  # upload, ocr, extract, review_approve, review_edit, fhir_export
    actor: Mapped[str] = mapped_column(String(128), default="system", nullable=False)
    details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utc_now, nullable=False)
