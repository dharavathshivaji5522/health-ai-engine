from typing import Optional, List, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict


class InsurancePolicyResponse(BaseModel):
    id: int
    payer_name: str
    policy_number: str
    group_number: Optional[str] = None
    coverage_type: str
    valid_from: Optional[date] = None
    valid_to: Optional[date] = None
    status: str

    model_config = ConfigDict(from_attributes=True)


class ClaimSummaryResponse(BaseModel):
    id: int
    claim_number: str
    total_amount: float
    currency: str
    service_date: date
    status: str
    claim_breakdown: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(from_attributes=True)


class InsuranceEvidenceResponse(BaseModel):
    patient_id: int
    mrn: str
    patient_name: str
    active_coverage: Optional[InsurancePolicyResponse] = None
    hospitalization_episodes: List[Dict[str, Any]] = Field(default_factory=list)
    recorded_diagnoses: List[Dict[str, Any]] = Field(default_factory=list)
    ordered_investigations: List[Dict[str, Any]] = Field(default_factory=list)
    administered_medications: List[Dict[str, Any]] = Field(default_factory=list)
    claims: List[ClaimSummaryResponse] = Field(default_factory=list)
    source_documents: List[Dict[str, Any]] = Field(default_factory=list)
