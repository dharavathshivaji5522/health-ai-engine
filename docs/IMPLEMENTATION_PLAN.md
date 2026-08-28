# Implementation Plan: AI-Powered Healthcare Document Intelligence & Patient Data Structuring Engine

## 1. System Architecture
The system consists of a multi-tiered architecture designed for clinical safety, auditable data lineage, and standards compliance:
- **Client Layer**: React 18 + Vite SPA offering clinical document review, patient timeline visualization, lab analytics, and FHIR export.
- **API & Orchestration Layer**: FastAPI REST API orchestrating document ingestion, OCR extraction, AI structuring, validation, and FHIR generation.
- **Pipeline Services**:
  - Preprocessing & OCR Engine (PyMuPDF, OpenCV, Pillow, Azure AI Document Intelligence / Local Mock Provider)
  - Document Classification & Structured Extraction Engine (Azure OpenAI / Local Mock Provider with Pydantic JSON Schemas)
  - Clinical Validation & Confidence Engine (multi-factor scoring model)
  - Terminology Normalization Engine (LOINC, SNOMED CT, ICD-10)
  - Patient Identity Matching & Encounter Linking Engine (deterministic rule-based)
  - HL7 FHIR R4 Transformer & Validator
- **Persistence Layer**: PostgreSQL / SQLite system of record storing original files, OCR raw text/boxes, extracted JSON, validation results, audit trails, and structured clinical tables.

```mermaid
graph TD
    A[Client App / React Frontend] -->|REST APIs| B[FastAPI Backend]
    B --> C[Document Storage & State Machine]
    C --> D[OCR & Preprocessing Provider]
    D --> E[Document Classifier]
    E --> F[AI Structured Extraction]
    F --> G[Validation & Confidence Engine]
    G --> H[Clinical Review Queue]
    H --> I[Terminology Normalization - LOINC/SNOMED/ICD]
    I --> J[Patient Matching & Encounter Linking]
    J --> K[HL7 FHIR R4 Generator]
    K --> L[PostgreSQL Database]
    L --> M[Patient Timeline & Lab Trends Analytics]
    L --> N[Insurance & Claim Evidence Module]
```

---

## 2. Backend Architecture
The backend is structured into modular Python packages with strict separation of concerns:
- `backend/main.py`: Application entry point, CORS, lifecycle hooks, global exception handlers.
- `backend/config.py`: Pydantic settings loading from `.env` with validation for endpoints and keys.
- `backend/database/`: SQLAlchemy 2.0 models, connection management, session dependencies, and database initialization/seeding.
- `backend/schemas/`: Pydantic models for request/response validation and clinical document schemas.
- `backend/ocr/`: Document preprocessing (contrast, deskew, PDF-to-image) and OCR provider abstractions.
- `backend/ai/`: Azure OpenAI structured extraction, prompt templates, token counting, and multi-factor confidence calculations.
- `backend/validation/`: Rule engines for cross-field validation, range checks, clinical date ordering, and data integrity.
- `backend/terminology/`: Local ontology lookups for LOINC, SNOMED CT, and ICD-10.
- `backend/fhir/`: HL7 FHIR R4 resource generators (`Patient`, `Encounter`, `Observation`, `DiagnosticReport`, `MedicationRequest`, `Coverage`, `Claim`).
- `backend/api/`: REST API route controllers (`documents.py`, `patients.py`, `encounters.py`, `reports.py`, `insurance.py`, `review.py`).

---

## 3. Frontend Architecture
The frontend is a single-page application built with React, Vite, and React Router:
- **Design System**: Modern healthcare interface with responsive layout, custom CSS glassmorphic cards, accessible contrast, typography, and clear status badges.
- **Service Layer**: Axios API client handling request interceptors, error formatting, and endpoints for all backend resources.
- **State & Context**: Document upload state, active patient state, notification alerts.
- **Pages**:
  1. `DashboardPage.jsx`: Key metrics (documents processed, pending reviews, active patients, high-confidence rate).
  2. `DocumentUploadPage.jsx`: Drag-and-drop file upload with format/size validation and immediate processing pipeline trigger.
  3. `ReviewQueuePage.jsx`: List of documents requiring clinical verification with filter by confidence score and urgency.
  4. `DocumentDetailPage.jsx` / `ExtractionReviewPage.jsx`: Split-view with original PDF/image preview on the left and interactive structured extraction form with confidence badges and validation warnings on the right.
  5. `PatientListPage.jsx`: List of patient records with search by MRN, name, and DOB.
  6. `PatientDashboardPage.jsx`: Comprehensive clinical overview including demographics, active medications, diagnoses, recent encounters, and quick actions.
  7. `PatientTimelinePage.jsx`: Interactive longitudinal timeline of clinical events with drill-down to source documents.
  8. `LabTrendsPage.jsx`: Longitudinal charts (Hemoglobin, Fasting Glucose, WBC, etc.) with reference ranges and abnormal flags.
  9. `InsurancePage.jsx`: Claim evidence organizer grouping hospitalizations, diagnoses, procedures, and itemized medications.
  10. `FHIRExportPage.jsx`: Live HL7 FHIR R4 Bundle viewer with syntax highlighting and JSON download.

---

## 4. Database Architecture
PostgreSQL schema implemented with SQLAlchemy 2.0:
- `patients`: `id`, `patient_id` (MRN), `first_name`, `last_name`, `date_of_birth`, `gender`, `contact_phone`, `contact_email`, `address`, `created_at`, `updated_at`.
- `documents`: `id` (UUID), `filename`, `file_path`, `mime_type`, `file_size_bytes`, `document_type`, `processing_status`, `patient_id`, `uploaded_at`, `processed_at`.
- `ocr_results`: `id`, `document_id`, `raw_text`, `pages_count`, `layout_json` (JSONB), `ocr_confidence`, `provider`, `created_at`.
- `ai_extractions`: `id`, `document_id`, `raw_extraction_json` (JSONB), `structured_schema_type`, `model_name`, `prompt_version`, `extraction_confidence`, `created_at`.
- `validation_results`: `id`, `document_id`, `is_valid`, `rule_score`, `validation_errors` (JSONB), `warnings` (JSONB), `overall_confidence`, `review_status`, `created_at`.
- `encounters`: `id`, `patient_id`, `document_id`, `encounter_type`, `encounter_date`, `facility_name`, `provider_name`, `reason_for_visit`, `status`.
- `medications`: `id`, `patient_id`, `encounter_id`, `document_id`, `drug_name`, `dosage`, `form`, `frequency`, `duration`, `instructions`, `prescribed_date`, `status`.
- `observations`: `id`, `patient_id`, `encounter_id`, `document_id`, `test_name`, `loinc_code`, `result_value`, `numeric_value`, `units`, `reference_range`, `abnormal_flag`, `observation_date`.
- `diagnostic_reports`: `id`, `patient_id`, `encounter_id`, `document_id`, `report_type`, `modality`, `body_site`, `findings`, `impression`, `report_date`, `status`.
- `conditions`: `id`, `patient_id`, `encounter_id`, `document_id`, `condition_name`, `snomed_code`, `icd10_code`, `clinical_status`, `onset_date`.
- `procedures`: `id`, `patient_id`, `encounter_id`, `document_id`, `procedure_name`, `snomed_code`, `procedure_date`, `outcome`.
- `insurance`: `id`, `patient_id`, `payer_name`, `policy_number`, `group_number`, `coverage_type`, `valid_from`, `valid_to`, `status`.
- `claims`: `id`, `patient_id`, `encounter_id`, `insurance_id`, `claim_number`, `total_amount`, `currency`, `service_date`, `claim_data` (JSONB), `status`.
- `audit_logs`: `id`, `entity_type`, `entity_id`, `action`, `actor`, `details` (JSONB), `timestamp`.

---

## 5. Document-Processing Pipeline
1. **File Upload & Sanitization**: Reject non-PDF/image files, enforce 20MB limit, compute SHA-256 hash, store raw binary in `data/raw/{doc_id}_{filename}`.
2. **Preprocessing**:
   - For PDFs: Extract page count and render high-resolution raster images for computer vision.
   - For Images: Auto-orient, deskew, adjust contrast and remove shadows using OpenCV / PIL.
3. **OCR Engine**:
   - Submit file to `DocumentOCRProvider` (Azure AI Document Intelligence or Local High-Fidelity OCR).
   - Extract raw text, per-page line items, coordinate bounding boxes, and document layout tables.
   - Persist to `ocr_results` with processing state updated to `OCR_COMPLETED`.

---

## 6. AI Extraction Architecture
1. **Document Classifier**: Identifies document category (`prescription`, `laboratory_report`, `radiology_report`, `pathology_report`, `discharge_summary`, `other`).
2. **Structured Extraction Execution**:
   - Injects document OCR text and metadata into domain-specific prompt templates.
   - Constrains model outputs to strict Pydantic JSON schemas.
   - Requires provenance mapping: each extracted entity includes a `source_page` and confidence estimate.
   - Guardrails: Instructs model to extract ONLY explicitly stated information, never extrapolate or diagnose.

---

## 7. Validation Architecture
Cross-validation rules applied to extracted JSON:
- **Temporal Consistency**: `encounter_date <= document_date <= current_date`; `admission_date <= discharge_date`.
- **Clinical Range Validity**: Laboratory values checked against physiological ranges (e.g., Hemoglobin between 1.0 and 30.0 g/dL; Fasting Blood Sugar > 20 mg/dL).
- **Medication Integrity**: Dosage format verification, frequency validation, duration validation.
- **Completeness**: Ensures primary mandatory fields (patient name/DOB, test name/result, or medication/dosage) are not missing.
- Validation failures produce structured warning/error dictionaries with pinpoint field paths.

---

## 8. Terminology Architecture
- **Synonym Normalization**: Normalizes free-text clinical terms to canonical strings (e.g. `Hb`, `Hgb`, `HGB` $\rightarrow$ `Hemoglobin`).
- **LOINC Mapping**:
  - Hemoglobin $\rightarrow$ `718-7` (Hemoglobin [Mass/volume] in Blood)
  - Fasting Glucose $\rightarrow$ `1558-6` (Fasting glucose [Mass/volume] in Serum or Plasma)
  - HbA1c $\rightarrow$ `4548-4` (Hemoglobin A1c/Hemoglobin.total in Blood)
  - White Blood Cell Count $\rightarrow$ `6690-2` (Leukocytes [#/volume] in Blood by Automated count)
  - Platelet Count $\rightarrow$ `777-3` (Platelets [#/volume] in Blood by Automated count)
  - Serum Creatinine $\rightarrow$ `2160-0` (Creatinine [Mass/volume] in Serum or Plasma)
  - Blood Pressure Systolic $\rightarrow$ `8480-6`
  - Blood Pressure Diastolic $\rightarrow$ `8462-4`
- **SNOMED CT & ICD-10 Mapping**:
  - Type 2 Diabetes Mellitus $\rightarrow$ SNOMED: `44054006`, ICD-10: `E11.9`
  - Essential Hypertension $\rightarrow$ SNOMED: `59621000`, ICD-10: `I10`

---

## 9. Patient Matching Architecture
- **Deterministic-First Matching Pipeline**:
  - Priority 1: Exact Patient Identifier (MRN / National ID) match.
  - Priority 2: Exact DOB + Verified Contact (Phone/Email) + First/Last Name match.
  - Priority 3: Exact DOB + Fuzzy String Distance (Levenshtein ratio $\ge 0.88$) on Name.
  - Ambiguity Guardrail: If multiple candidates match or confidence is below threshold, flag as `REVIEW_REQUIRED` without auto-linking.

---

## 10. FHIR Architecture
- Implements standard HL7 FHIR R4 JSON schemas:
  - `Patient`: Identifier, Name, Telecom, Gender, BirthDate, Address.
  - `Encounter`: Status, Class, Type, Subject, Period, ReasonCode.
  - `MedicationRequest`: Status, Intent, MedicationCodeableConcept, Subject, AuthoredOn, DosageInstruction.
  - `Observation`: Status, Category (`laboratory`, `vital-signs`), Code (LOINC), Subject, EffectiveDateTime, ValueQuantity (value, unit, system, code), Interpretation, ReferenceRange.
  - `DiagnosticReport`: Status, Category, Code, Subject, EffectiveDateTime, Conclusion, PresentedForm.
  - `Coverage`: Status, Type, Subscriber, Beneficiary, Payor.
- Generates valid `Bundle` (type: `transaction` or `collection`) containing all linked patient resources.

---

## 11. Insurance Architecture
- Extracts and summarizes:
  - Coverage details (Payer, Policy Number, Group Number, Validity)
  - Hospitalization episodes (Admission/Discharge dates, Length of Stay)
  - Primary & Secondary Diagnoses with ICD-10/SNOMED codes
  - Itemized investigations & diagnostic reports with dates
  - Administered & prescribed medications with quantities
  - Direct hyperlinks to original PDF source documents for claims verification.

---

## 12. API Architecture
Fully documented FastAPI REST endpoints:
- `POST /api/documents/upload` - Upload document file & create database record.
- `POST /api/documents/{id}/classify` - Classify document category.
- `POST /api/documents/{id}/ocr` - Execute OCR & extract layout text.
- `POST /api/documents/{id}/extract` - Run structured AI extraction.
- `POST /api/documents/{id}/validate` - Run validation rules & compute confidence.
- `POST /api/documents/{id}/process-full` - End-to-end processing pipeline trigger.
- `GET  /api/documents/{id}` - Retrieve document details & provenance.
- `GET  /api/documents/{id}/raw-file` - Stream raw source document.
- `GET  /api/patients` - List all structured patient records.
- `GET  /api/patients/{id}` - Retrieve patient summary & clinical metrics.
- `GET  /api/patients/{id}/timeline` - Retrieve chronological clinical timeline.
- `GET  /api/patients/{id}/medications` - Retrieve structured medications list.
- `GET  /api/patients/{id}/observations` - Retrieve laboratory observations.
- `GET  /api/patients/{id}/reports` - Retrieve diagnostic reports.
- `GET  /api/patients/{id}/lab-trends` - Retrieve longitudinal trend series for charting.
- `GET  /api/patients/{id}/fhir` - Retrieve HL7 FHIR R4 Bundle.
- `GET  /api/patients/{id}/insurance` - Retrieve insurance claim evidence package.
- `GET  /api/review/queue` - Retrieve pending human review documents.
- `POST /api/review/{extraction_id}` - Submit reviewer action (Approve/Edit/Reject).
- `GET  /api/health` - Backend health and subsystem status.

---

## 13. Security Architecture
- Synthetic data only in repositories and development environments.
- Secrets loaded exclusively through environment variables (`.env`).
- File uploads sanitized with extension checking, MIME validation, and random UUID storage paths.
- CORS restricted to configured frontend origins.
- Audit trail logging every clinical review decision, edit, and export.

---

## 14. Testing Strategy
- Unit tests for all database models, Pydantic schemas, OCR providers, AI extractors, validation rules, and confidence formulas.
- Integration tests for FastAPI endpoints using `TestClient` and in-memory databases.
- Synthetic end-to-end integration test simulating Patient P001 from upload through review, normalization, FHIR bundle export, timeline rendering, and lab trends.

---

## 15. Deployment Strategy
- Docker multi-stage builds for backend and frontend.
- `docker-compose.yml` orchestrating PostgreSQL, FastAPI Backend, and React Frontend with network isolation and volume mounts.
- Local startup script / `Makefile` enabling single-command execution.

---

## 16. Development Phases & Dependency Order
- **Phase 0**: Blueprint Analysis & Implementation Plan (Completed)
- **Phase 1**: Project Structure, Environment Setup, Requirements & Configs
- **Phase 2**: Database Architecture (SQLAlchemy Models, Connection, Seeding Synthetic P001)
- **Phase 3**: Pydantic Schemas (Prescription, Lab, Radiology, Discharge, Patient)
- **Phase 4**: FastAPI Foundation (`main.py`, CORS, Health Endpoint)
- **Phase 5**: Document Storage & Upload Engine (`/api/documents/upload`, State Machine)
- **Phase 6**: Preprocessing & OCR Pipeline (Azure Document Intelligence + Local Provider)
- **Phase 7**: Document Classifier (Prescription, Lab, Radiology, Discharge)
- **Phase 8**: AI Structured Extraction Engine (Azure OpenAI + Exact Schemas)
- **Phase 9**: Validation Engine, Confidence Calculator & Human Review Workflow
- **Phase 10**: Terminology Normalization Layer (LOINC, SNOMED CT, ICD-10)
- **Phase 11**: Patient Identity Matching & Encounter Linking
- **Phase 12**: HL7 FHIR R4 Transformer & Validator
- **Phase 13**: Patient Longitudinal Timeline & Lab Trends Analytics
- **Phase 14**: Insurance Claim Evidence Module
- **Phase 15**: Comprehensive Backend Verification & Automated Tests
- **Phase 16**: Modern React + Vite Frontend
- **Phase 17**: Frontend/Backend API Integration & Review UI
- **Phase 18**: Browser Testing & Recording Verification
- **Phase 19**: Docker & Docker Compose Containerization
- **Phase 20**: Documentation, Synthetic Story Demonstration & Acceptance Verification
