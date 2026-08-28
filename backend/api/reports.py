from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import pandas as pd
import numpy as np

from backend.database.connection import get_db
from backend.database.crud import resolve_patient
from backend.database.models import Patient

router = APIRouter()


# ---------------------------------------------------------------------------
# Patient Longitudinal Timeline Endpoint
# ---------------------------------------------------------------------------
@router.get("/patients/{patient_id}/timeline")
async def get_patient_timeline(patient_id: str, db: AsyncSession = Depends(get_db)):
    """
    Constructs a unified chronological clinical timeline from all persisted patient encounters,
    prescriptions, lab tests, imaging, and hospitalizations with provenance document links.
    Supports either integer database ID or string MRN (patient_id).
    """
    patient = await resolve_patient(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    events: List[Dict[str, Any]] = []

    # 1. Encounters
    for enc in patient.encounters:
        events.append({
            "event_id": f"enc-{enc.id}",
            "event_type": "encounter",
            "category": enc.encounter_type.value,
            "title": f"{enc.encounter_type.value.capitalize()} Encounter",
            "description": enc.reason_for_visit or f"Clinical visit at {enc.facility_name}",
            "timestamp": enc.encounter_date.isoformat(),
            "facility": enc.facility_name,
            "provider": enc.provider_name,
            "document_id": enc.document_id,
            "badge_color": "blue",
        })

    # 2. Medications
    for med in patient.medications:
        events.append({
            "event_id": f"med-{med.id}",
            "event_type": "prescription",
            "category": "medication",
            "title": f"Rx: {med.drug_name} {med.dosage}",
            "description": f"Sig: {med.instructions or med.frequency} (Duration: {med.duration or 'Ongoing'})",
            "timestamp": med.prescribed_date.isoformat(),
            "facility": "Outpatient Pharmacy",
            "document_id": med.document_id,
            "badge_color": "emerald",
        })

    # 3. Observations (grouped by date)
    obs_by_date: Dict[str, List[str]] = {}
    for obs in patient.observations:
        dt_str = obs.observation_date.strftime("%Y-%m-%d %H:%M")
        desc = f"{obs.test_name}: {obs.result_value} {obs.units or ''} ({obs.abnormal_flag or 'Normal'})"
        obs_by_date.setdefault(dt_str, []).append(desc)

    for dt_str, tests in obs_by_date.items():
        events.append({
            "event_id": f"lab-{dt_str.replace(' ', '-').replace(':', '')}",
            "event_type": "laboratory",
            "category": "diagnostic_lab",
            "title": f"Laboratory Examination ({len(tests)} Tests)",
            "description": "; ".join(tests[:4]) + ("..." if len(tests) > 4 else ""),
            "timestamp": dt_str,
            "facility": "Diagnostic Laboratory",
            "document_id": patient.observations[0].document_id if patient.observations else None,
            "badge_color": "purple",
        })

    # 4. Diagnostic Reports (Radiology/Pathology)
    for rep in patient.diagnostic_reports:
        events.append({
            "event_id": f"rep-{rep.id}",
            "event_type": "imaging",
            "category": rep.report_type,
            "title": f"{rep.modality or rep.report_type.capitalize()} Study - {rep.body_site or ''}",
            "description": rep.impression or rep.findings[:150],
            "timestamp": rep.report_date.isoformat(),
            "facility": "Radiology Department",
            "document_id": rep.document_id,
            "badge_color": "amber",
        })

    # 5. Procedures
    for proc in patient.procedures:
        events.append({
            "event_id": f"proc-{proc.id}",
            "event_type": "procedure",
            "category": "clinical_procedure",
            "title": f"Procedure: {proc.procedure_name}",
            "description": proc.outcome or proc.notes or "Completed successfully",
            "timestamp": proc.procedure_date.isoformat(),
            "facility": "Clinical Procedures Unit",
            "document_id": proc.document_id,
            "badge_color": "indigo",
        })

    # Sort chronological descending
    events.sort(key=lambda x: x["timestamp"], reverse=True)

    return {
        "patient_id": patient.id,
        "mrn": patient.patient_id,
        "patient_name": f"{patient.first_name} {patient.last_name}",
        "total_events": len(events),
        "timeline": events,
    }


# ---------------------------------------------------------------------------
# Lab Longitudinal Trends Endpoint (Pandas & Plotly JSON)
# ---------------------------------------------------------------------------
@router.get("/patients/{patient_id}/lab-trends")
async def get_patient_lab_trends(patient_id: str, db: AsyncSession = Depends(get_db)):
    """
    Calculates statistical trends and time-series series for clinical lab observations using Pandas/NumPy.
    Supports either integer database ID or string MRN (patient_id).
    """
    patient = await resolve_patient(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    if not patient.observations:
        return {
            "patient_id": patient.id,
            "mrn": patient.patient_id,
            "patient_name": f"{patient.first_name} {patient.last_name}",
            "analytes": [],
        }

    records = [
        {
            "test_name": obs.test_name,
            "normalized_test_name": obs.normalized_test_name,
            "loinc_code": obs.loinc_code,
            "numeric_value": obs.numeric_value,
            "units": obs.units,
            "reference_range": obs.reference_range,
            "abnormal_flag": obs.abnormal_flag,
            "observation_date": obs.observation_date,
        }
        for obs in patient.observations
        if obs.numeric_value is not None
    ]

    if not records:
        return {
            "patient_id": patient.id,
            "mrn": patient.patient_id,
            "patient_name": f"{patient.first_name} {patient.last_name}",
            "analytes": [],
        }

    df = pd.DataFrame(records)
    analytes_summary = []

    for name, group in df.groupby("normalized_test_name"):
        sorted_group = group.sort_values("observation_date")
        values = sorted_group["numeric_value"].tolist()
        dates = [d.strftime("%Y-%m-%d %H:%M") for d in sorted_group["observation_date"]]
        flags = sorted_group["abnormal_flag"].fillna("Normal").tolist()

        trend = "decreasing" if len(values) > 1 and values[-1] < values[0] else "increasing" if len(values) > 1 and values[-1] > values[0] else "stable"
        trajectory = "improving" if (len(values) > 1 and values[-1] < values[0]) else "worsening" if (len(values) > 1 and values[-1] > values[0]) else "stable"

        data_points = [
            {
                "date": d,
                "value": v,
                "abnormal": f.lower() not in ("normal", "within normal limit", "wnl", ""),
                "flag": f,
            }
            for d, v, f in zip(dates, values, flags)
        ]

        analytes_summary.append({
            "test_name": name,
            "loinc_code": sorted_group["loinc_code"].iloc[0] if pd.notna(sorted_group["loinc_code"].iloc[0]) else None,
            "units": sorted_group["units"].iloc[0] if pd.notna(sorted_group["units"].iloc[0]) else "",
            "reference_range": sorted_group["reference_range"].iloc[0] if pd.notna(sorted_group["reference_range"].iloc[0]) else "",
            "data_points_count": len(values),
            "latest_value": values[-1],
            "min_value": float(np.min(values)),
            "max_value": float(np.max(values)),
            "mean_value": round(float(np.mean(values)), 2),
            "dates": dates,
            "values": values,
            "abnormal_flags": flags,
            "trend_direction": trend,
            "trajectory": trajectory,
            "data_points": data_points,
        })

    return {
        "patient_id": patient.id,
        "mrn": patient.patient_id,
        "patient_name": f"{patient.first_name} {patient.last_name}",
        "analytes": analytes_summary,
    }
