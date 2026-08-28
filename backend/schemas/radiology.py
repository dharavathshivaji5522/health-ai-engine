from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict


class RadiologyReportExtraction(BaseModel):
    patient_name: Optional[str] = Field(None)
    patient_dob: Optional[date] = Field(None)
    patient_mrn: Optional[str] = Field(None)
    study_date: Optional[datetime] = Field(None, description="Date and time of imaging study")
    modality: str = Field(..., description="Modality: X-Ray, CT, MRI, Ultrasound, Mammography, PET")
    body_site: Optional[str] = Field(None, description="Anatomical region: Chest, Abdomen/Pelvis, Brain, Spine")
    clinical_indication: Optional[str] = Field(None, description="Stated reason for exam")
    technique: Optional[str] = Field(None, description="Imaging protocol and contrast details")
    findings: str = Field(..., description="Detailed radiological findings")
    impression: Optional[str] = Field(None, description="Summary diagnostic impression")
    radiologist_name: Optional[str] = Field(None, description="Interpreting radiologist name")
    facility_name: Optional[str] = Field(None)
    source_page: int = Field(default=1, ge=1)
    warnings: List[str] = Field(default_factory=list)
    extraction_confidence: float = Field(default=0.95, ge=0.0, le=1.0)

    model_config = ConfigDict(extra="ignore")
