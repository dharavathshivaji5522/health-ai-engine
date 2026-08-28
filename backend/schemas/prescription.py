from typing import Optional, List
from datetime import date
from pydantic import BaseModel, Field, ConfigDict


class PrescribedMedication(BaseModel):
    drug_name: str = Field(..., description="Brand or generic name of medication")
    dosage: str = Field(..., description="Dosage strength (e.g. 500 mg, 10 mg/mL)")
    form: Optional[str] = Field(None, description="Form: oral tablet, capsule, injection, inhaler, syrup")
    frequency: Optional[str] = Field(None, description="Sig / frequency: BID, QD, TID, Once daily, PRN")
    duration: Optional[str] = Field(None, description="Duration: 30 days, 90 days, 1 week")
    instructions: Optional[str] = Field(None, description="Patient administration instructions")
    quantity: Optional[str] = Field(None, description="Dispense quantity (e.g. 90 tablets)")
    refills: Optional[int] = Field(None, ge=0, description="Authorized refill count")
    source_page: int = Field(default=1, ge=1, description="Physical source document page index")
    confidence: float = Field(default=0.95, ge=0.0, le=1.0, description="Field level extraction confidence")


class PrescriptionExtraction(BaseModel):
    patient_name: Optional[str] = Field(None, description="Patient name as stated on prescription")
    patient_dob: Optional[date] = Field(None, description="Patient date of birth if stated")
    patient_mrn: Optional[str] = Field(None, description="Patient MRN or identifier if stated")
    prescriber_name: Optional[str] = Field(None, description="Prescribing physician name")
    prescriber_license: Optional[str] = Field(None, description="Physician license / NPI number")
    facility_name: Optional[str] = Field(None, description="Clinic or hospital facility name")
    encounter_date: Optional[date] = Field(None, description="Date of prescription or encounter")
    medications: List[PrescribedMedication] = Field(default_factory=list, description="List of prescribed drugs")
    clinical_indications: List[str] = Field(default_factory=list, description="Stated indications or diagnoses")
    notes: Optional[str] = Field(None, description="Additional physician notes")
    warnings: List[str] = Field(default_factory=list, description="Extraction or ambiguity warnings")
    extraction_confidence: float = Field(default=0.95, ge=0.0, le=1.0)

    model_config = ConfigDict(extra="ignore")
