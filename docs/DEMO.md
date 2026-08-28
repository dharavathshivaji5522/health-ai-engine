# HealthAI Engine - End-to-End Demonstration Walkthrough

This document outlines the complete, deterministic clinical demonstration scenario for **Synthetic Patient P001 (Eleanor Vance)** across the entire HealthAI Engine ecosystem.

---

## Demonstration Overview

```mermaid
sequenceDiagram
    autonumber
    actor Clinician as Clinical User
    participant UI as React Web Dashboard
    participant API as FastAPI Backend
    participant DB as PostgreSQL Database
    participant FHIR as HL7 FHIR R4 Engine

    Clinician->>UI: 1. Open Dashboard & Inspect Active Metrics
    Clinician->>UI: 2. Navigate to Synthetic Patient P001 Chart
    Clinician->>UI: 3. Ingest Outpatient Prescription (prescription_p001.pdf)
    UI->>API: POST /api/documents/upload
    API-->>UI: Return document_id & UPLOADED status
    UI->>API: POST /api/documents/{id}/process-full
    API->>DB: Perform OCR -> Classification -> AI Extraction -> Normalization -> Persistence
    API-->>UI: Return VERIFIED status & Extracted Medications
    Clinician->>UI: 4. Inspect Ingested Lab Report (lab_report_p001.pdf)
    UI->>API: Process Lab Report (Hemoglobin, WBC, Fasting Glucose)
    API-->>UI: LOINC 718-7, 6690-2, 1558-6 Mapped
    Clinician->>UI: 5. Ingest Hospital Discharge Summary (discharge_summary_p001.pdf)
    API->>DB: Auto-link Hospitalization Encounter & ICD-10 Diagnoses
    Clinician->>UI: 6. View Patient P001 Longitudinal Clinical Timeline
    Clinician->>UI: 7. Inspect Longitudinal Lab Trends (Hemoglobin & Glucose)
    Clinician->>UI: 8. Inspect Insurance Claim Evidence & Coverage Package
    Clinician->>UI: 9. Export Standardized HL7 FHIR R4 Bundle JSON
```

---

## Step-by-Step Execution Guide

### Step 1: Open Dashboard
- Navigate to `http://localhost:8000/` (or `http://localhost:5173/`).
- Verify real-time database metrics: Ingested Documents, Verified Records, Pending Reviews, Active Patients.

### Step 2: Open Patient P001 Profile
- Click **"Patient P001 (Story)"** in sidebar or click **"Patient Overview"** on the hero banner.
- Verify patient demographics: **Eleanor Vance**, MRN: `P001-EV78`, DOB: `1978-04-12` (Female).

### Step 3: Upload Prescription Document
- Navigate to **"Document Ingestion"** (`/upload`).
- Drag-and-drop or select `data/raw/prescription_p001.pdf`.
- Click **"Ingest & Run AI Pipeline"**.
- Observe live stage progression:
  1. File Upload & SHA-256 Hashing $\rightarrow$ Received unique `document_id`.
  2. Document OCR Layout Analysis.
  3. Classification $\rightarrow$ Identified as `prescription`.
  4. AI Entity Extraction $\rightarrow$ Extracted Metformin 500mg BID and Lisinopril 10mg QD.
  5. Multi-Factor Validation Scorecard $\rightarrow$ Overall Confidence $\ge 0.95$.
  6. Final State $\rightarrow$ `AUTO_VERIFIED`.

### Step 4: Inspect Extracted Prescription in Split-Screen Reviewer
- Click **"Open Split-Screen Reviewer"** (`/documents/{id}`).
- Left pane: Original PDF document rendering.
- Right pane: Structured tabs (Structured Data, OCR Layout, Multi-Factor Scorecard, Raw JSON).

### Step 5: Upload Diagnostic Laboratory Report
- Ingest `data/raw/lab_report_p001.pdf`.
- Verify extraction of:
  - **Hemoglobin**: `13.4 g/dL` $\rightarrow$ LOINC `718-7` (Normal).
  - **White Blood Cell Count**: `6.8 x10^3/uL` $\rightarrow$ LOINC `6690-2` (Normal).
  - **Fasting Blood Glucose**: `142 mg/dL` $\rightarrow$ LOINC `1558-6` (High).
  - **Hemoglobin A1c**: `7.2 %` $\rightarrow$ LOINC `4548-4` (High).

### Step 6: Upload Hospital Discharge Summary
- Ingest `data/raw/discharge_summary_p001.pdf`.
- Verify extraction of:
  - Hospitalization Encounter (Admission: 2025-12-10, Discharge: 2025-12-12).
  - Primary Diagnosis: Hypertensive Urgency (ICD-10: `I10`).
  - Secondary Diagnosis: Type 2 Diabetes Mellitus (ICD-10: `E11.9`).
  - Hospital Course & Procedures performed (12-Lead ECG).

### Step 7: Explore Longitudinal Clinical Timeline
- Click **"Clinical Timeline"** (`/timeline/1`).
- Observe unified chronological event stream combining consultations, prescription orders, lab panels, and inpatient admissions.
- Filter by category pills (`ENCOUNTER`, `PRESCRIPTION`, `LABORATORY`, `PROCEDURE`).
- Click **"Source Doc"** to jump directly to any event's original source document.

### Step 8: View Lab Trends & Analytics
- Click **"Lab Trends & Analytics"** (`/lab-trends/1`).
- Switch between analytes: **Fasting Blood Glucose**, **Hemoglobin**, **White Blood Cell Count**, **Hemoglobin A1c**.
- Observe longitudinal time-series data points, statistical metrics (Mean, Min, Max, Latest), and physiological reference range indicators.

### Step 9: Inspect Insurance & Claim Package
- Click **"Insurance & Claims"** (`/insurance/1`).
- Inspect Active Policy: **BlueCross BlueShield Comprehensive Health** (Policy: `BCBS-994821`).
- View itemized hospitalization episodes, ICD-10 diagnostic codes, LOINC investigations, and claim itemization.

### Step 10: Export HL7 FHIR R4 Bundle
- Click **"FHIR R4 Export"** (`/fhir-export/1`).
- Verify structured FHIR R4 Bundle containing `Patient`, `MedicationRequest`, `Observation`, `Encounter`, `DiagnosticReport`, and `Coverage` resources.
- Click **"Copy JSON"** or **"Download Bundle JSON"** to export for external EHR ingestion.
