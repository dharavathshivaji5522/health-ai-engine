from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict


class LabObservationItem(BaseModel):
    test_name: str = Field(..., description="Name of laboratory analyte or test")
    result_value: str = Field(..., description="Literal result string (e.g. '13.4', 'Negative', 'Present')")
    numeric_value: Optional[float] = Field(None, description="Parsed numeric value if quantitative")
    units: Optional[str] = Field(None, description="Standard units: g/dL, mg/dL, %, 10*3/uL, mmol/L")
    reference_range: Optional[str] = Field(None, description="Physiological reference interval")
    abnormal_flag: Optional[str] = Field(None, description="Normal, High, Low, Critical, Abnormal")
    loinc_code: Optional[str] = Field(None, description="Mapped LOINC code if resolved")
    interpretation: Optional[str] = Field(None, description="Clinical interpretation remarks")
    source_page: int = Field(default=1, ge=1, description="Source page number")
    confidence: float = Field(default=0.95, ge=0.0, le=1.0)


class LaboratoryReportExtraction(BaseModel):
    patient_name: Optional[str] = Field(None, description="Patient full name")
    patient_dob: Optional[date] = Field(None, description="Patient date of birth")
    patient_mrn: Optional[str] = Field(None, description="Patient MRN / ID")
    collection_date: Optional[datetime] = Field(None, description="Specimen collection timestamp")
    reporting_date: Optional[datetime] = Field(None, description="Laboratory report finalization timestamp")
    facility_name: Optional[str] = Field(None, description="Diagnostic laboratory name")
    ordering_provider: Optional[str] = Field(None, description="Ordering clinician name")
    panel_name: Optional[str] = Field(None, description="Lab panel name: CBC, CMP, Lipid Panel, Renal Function")
    observations: List[LabObservationItem] = Field(default_factory=list, description="Itemized lab observations")
    notes: Optional[str] = Field(None, description="Methodology or specimen quality remarks")
    warnings: List[str] = Field(default_factory=list)
    extraction_confidence: float = Field(default=0.95, ge=0.0, le=1.0)

    model_config = ConfigDict(extra="ignore")
