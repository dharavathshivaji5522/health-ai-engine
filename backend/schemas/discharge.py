from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict
from backend.schemas.prescription import PrescribedMedication


class DischargeSummaryExtraction(BaseModel):
    patient_name: Optional[str] = Field(None)
    patient_dob: Optional[date] = Field(None)
    patient_mrn: Optional[str] = Field(None)
    admission_date: Optional[datetime] = Field(None, description="Inpatient admission date and time")
    discharge_date: Optional[datetime] = Field(None, description="Hospital discharge date and time")
    attending_physician: Optional[str] = Field(None)
    facility_name: Optional[str] = Field(None)
    service: Optional[str] = Field(None, description="Department or clinical service")
    admission_diagnosis: Optional[str] = Field(None)
    discharge_diagnoses: List[str] = Field(default_factory=list, description="Primary & secondary discharge diagnoses")
    hospital_course: Optional[str] = Field(None, description="Summary of inpatient stay and treatment")
    procedures_performed: List[str] = Field(default_factory=list, description="Inpatient procedures")
    discharge_medications: List[PrescribedMedication] = Field(default_factory=list, description="Medications prescribed upon discharge")
    follow_up_instructions: Optional[str] = Field(None, description="Post-discharge care and appointment schedule")
    source_page: int = Field(default=1, ge=1)
    warnings: List[str] = Field(default_factory=list)
    extraction_confidence: float = Field(default=0.95, ge=0.0, le=1.0)

    model_config = ConfigDict(extra="ignore")
