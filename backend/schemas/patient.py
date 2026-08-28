from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, ConfigDict


class PatientBase(BaseModel):
    patient_id: str = Field(..., description="Unique Patient Medical Record Number (MRN) or Identifier")
    first_name: str = Field(..., min_length=1, max_length=128)
    last_name: str = Field(..., min_length=1, max_length=128)
    date_of_birth: date = Field(..., description="Date of birth (YYYY-MM-DD)")
    gender: str = Field(..., description="Gender: male, female, other, unknown")
    contact_phone: Optional[str] = Field(None, max_length=32)
    contact_email: Optional[str] = Field(None, max_length=128)
    address: Optional[str] = Field(None)


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    address: Optional[str] = None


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
    active_conditions_count: int = 0
    active_medications_count: int = 0
    total_documents_count: int = 0
    recent_encounter_date: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
