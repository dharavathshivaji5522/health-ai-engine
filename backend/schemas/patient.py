from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr, ConfigDict


class AllergyItem(BaseModel):
    substance: str = Field(..., description="Allergenic substance or drug class")
    reaction: Optional[str] = Field(None, description="Manifested clinical reaction")
    severity: Optional[str] = Field("moderate", description="mild, moderate, severe / high risk")
    verification_status: Optional[str] = Field("confirmed", description="confirmed, unconfirmed, refuted")
    type: Optional[str] = Field("allergy", description="allergy or intolerance")


class PastMedicalHistoryItem(BaseModel):
    condition: str = Field(..., description="Historical condition or procedure")
    diagnosed_year: Optional[int] = Field(None, description="Year of diagnosis/occurrence")
    status: Optional[str] = Field("resolved", description="resolved, inactive, chronic")
    notes: Optional[str] = Field(None, description="Clinical contextual notes")


class ImmunizationItem(BaseModel):
    vaccine_name: str = Field(..., description="Vaccine name or formulation")
    cvx_code: Optional[str] = Field(None, description="CDC CVX Vaccine code")
    administered_date: Optional[str] = Field(None, description="Administration date (YYYY-MM-DD)")
    lot_number: Optional[str] = Field(None, description="Vaccine lot number")
    status: Optional[str] = Field("completed", description="completed, entered-in-error")


class FamilyHistoryItem(BaseModel):
    relationship: str = Field(..., description="Family relationship (e.g. Father, Mother)")
    condition: str = Field(..., description="Familial condition or disorder")
    onset_age: Optional[int] = Field(None, description="Age at onset")
    status: Optional[str] = Field(None, description="living, deceased")


class SocialHistory(BaseModel):
    smoking_status: Optional[str] = Field(None, description="Smoking habits / history")
    alcohol_use: Optional[str] = Field(None, description="Alcohol consumption frequency")
    exercise: Optional[str] = Field(None, description="Physical activity summary")
    occupation: Optional[str] = Field(None, description="Current or former occupation")


class VitalSignsSummary(BaseModel):
    blood_pressure: Optional[str] = Field(None, description="e.g. 128/82 mmHg")
    heart_rate: Optional[str] = Field(None, description="e.g. 72 bpm")
    temperature: Optional[str] = Field(None, description="e.g. 98.6 °F (37.0 °C)")
    respiratory_rate: Optional[str] = Field(None, description="e.g. 16 breaths/min")
    height: Optional[str] = Field(None, description="e.g. 168 cm")
    weight: Optional[str] = Field(None, description="e.g. 74.5 kg")
    bmi: Optional[str] = Field(None, description="e.g. 26.4 kg/m²")
    oxygen_saturation: Optional[str] = Field(None, description="e.g. 98% on room air")
    fasting_glucose: Optional[str] = Field(None, description="e.g. 142 mg/dL")
    hba1c: Optional[str] = Field(None, description="e.g. 7.2%")
    last_recorded: Optional[str] = Field(None, description="Date of last vitals measurement")


class PatientBase(BaseModel):
    patient_id: str = Field(..., description="Unique Patient Medical Record Number (MRN) or Identifier")
    first_name: str = Field(..., min_length=1, max_length=128)
    last_name: str = Field(..., min_length=1, max_length=128)
    date_of_birth: date = Field(..., description="Date of birth (YYYY-MM-DD)")
    gender: str = Field(..., description="Gender: male, female, other, unknown")
    contact_phone: Optional[str] = Field(None, max_length=32)
    contact_email: Optional[str] = Field(None, max_length=128)
    address: Optional[str] = Field(None)

    # Extended Demographics
    blood_group: Optional[str] = Field(None, description="e.g. A+, O-, B+")
    preferred_language: Optional[str] = Field("English", description="Preferred spoken/written language")

    # Clinical Profile & Medical History
    allergies: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    past_medical_history: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    immunizations: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    family_history: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    social_history: Optional[Dict[str, Any]] = Field(default_factory=dict)
    critical_alerts: Optional[List[str]] = Field(default_factory=list)

    # Care Information & Emergency Contact
    emergency_contact_name: Optional[str] = Field(None, max_length=128)
    emergency_contact_relationship: Optional[str] = Field(None, max_length=64)
    emergency_contact_phone: Optional[str] = Field(None, max_length=32)
    primary_physician: Optional[str] = Field(None, max_length=128)
    care_facility: Optional[str] = Field(None, max_length=255)
    next_followup_date: Optional[str] = Field(None, max_length=128)

    # Vital Signs & Baseline Clinical Measurements
    vital_signs_summary: Optional[Dict[str, Any]] = Field(default_factory=dict)


class PatientCreate(PatientBase):
    patient_id: Optional[str] = Field(None, description="Unique Patient MRN or Identifier. Auto-generated if omitted.")
    initial_diagnosis: Optional[str] = Field(None, description="Optional primary clinical diagnosis")
    insurance_provider: Optional[str] = Field(None, description="Optional primary health insurer")
    insurance_policy_number: Optional[str] = Field(None, description="Optional policy / member ID")
    insurance_group_number: Optional[str] = Field(None, description="Optional insurance group number")


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    address: Optional[str] = None
    blood_group: Optional[str] = None
    preferred_language: Optional[str] = None
    allergies: Optional[List[Dict[str, Any]]] = None
    past_medical_history: Optional[List[Dict[str, Any]]] = None
    immunizations: Optional[List[Dict[str, Any]]] = None
    family_history: Optional[List[Dict[str, Any]]] = None
    social_history: Optional[Dict[str, Any]] = None
    critical_alerts: Optional[List[str]] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    primary_physician: Optional[str] = None
    care_facility: Optional[str] = None
    next_followup_date: Optional[str] = None
    vital_signs_summary: Optional[Dict[str, Any]] = None


class PatientResponse(PatientBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PatientSummary(BaseModel):
    id: int
    patient_id: str
    full_name: str
    date_of_birth: date
    gender: str
    blood_group: Optional[str] = None
    preferred_language: Optional[str] = "English"
    primary_physician: Optional[str] = None
    active_conditions_count: int = 0
    active_medications_count: int = 0
    total_documents_count: int = 0
    recent_encounter_date: Optional[datetime] = None
    critical_alerts: Optional[List[str]] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
