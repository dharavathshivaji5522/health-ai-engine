from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict


class PathologyReportExtraction(BaseModel):
    patient_name: Optional[str] = Field(None)
    patient_dob: Optional[date] = Field(None)
    patient_mrn: Optional[str] = Field(None)
    procedure_date: Optional[datetime] = Field(None)
    specimen_source: str = Field(..., description="Biopsy or excision tissue site")
    clinical_history: Optional[str] = Field(None)
    gross_description: Optional[str] = Field(None)
    microscopic_description: Optional[str] = Field(None)
    final_diagnosis: str = Field(..., description="Pathological diagnosis summary")
    pathologist_name: Optional[str] = Field(None)
    facility_name: Optional[str] = Field(None)
    source_page: int = Field(default=1, ge=1)
    warnings: List[str] = Field(default_factory=list)
    extraction_confidence: float = Field(default=0.95, ge=0.0, le=1.0)

    model_config = ConfigDict(extra="ignore")
