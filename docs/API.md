# HealthAI Engine - REST API Specification

Interactive Swagger UI documentation is available at:
`http://localhost:8000/api/docs`

---

## 1. System Health
### `GET /api/health`
Returns system status, database connectivity, and configured AI/OCR providers.
- **Response 200 OK**:
  ```json
  {
    "status": "healthy",
    "app_name": "Healthcare Document Intelligence Engine",
    "environment": "development",
    "version": "1.0.0",
    "database": "healthy",
    "ocr_provider": "local_mock",
    "ai_provider": "local_mock",
    "timestamp": "2026-08-26T11:07:15.226050+00:00"
  }
  ```

---

## 2. Documents & Ingestion
### `POST /api/documents/upload`
Uploads and processes an unstructured healthcare document (PDF, PNG, JPG).
- **Form Data**:
  - `file`: Binary file stream
  - `patient_id` (optional): Linked patient ID
  - `auto_process` (optional): `true` / `false`
- **Response 201 Created**:
  ```json
  {
    "document_id": "8f3992b1-12c8-4791-8841-f89a91039841",
    "filename": "prescription_p001.pdf",
    "mime_type": "application/pdf",
    "file_size_bytes": 14205,
    "sha256_hash": "c88f98a2874112e4...",
    "processing_status": "VERIFIED",
    "uploaded_at": "2026-08-26T11:00:00"
  }
  ```

### `GET /api/documents/{id}`
Returns complete document detail, OCR layout, extracted clinical entities, and validation results.

### `GET /api/documents/{id}/raw-file`
Streams the original raw source document (PDF/Image) for split-screen review.

### `POST /api/documents/{id}/process-full`
Triggers end-to-end processing pipeline for a stored document.

---

## 3. Patients & Clinical Data
### `GET /api/patients/`
Returns all registered patients with demographic summaries and active condition counts.

### `GET /api/patients/{id}`
Returns patient demographic record.

### `GET /api/patients/{id}/medications`
Returns active and historical medications extracted from patient documents.

### `GET /api/patients/{id}/observations`
Returns laboratory observations and vital signs with normalized LOINC codes.

### `GET /api/patients/{id}/reports`
Returns diagnostic radiology and pathology reports.

### `GET /api/patients/{id}/fhir`
Exports an HL7 FHIR R4 Bundle (`resourceType: Bundle`, `type: collection`) containing `Patient`, `Encounter`, `Observation`, `MedicationRequest`, `DiagnosticReport`, and `Coverage`.

---

## 4. Longitudinal Analytics & Reports
### `GET /api/reports/patients/{id}/timeline`
Returns unified chronological events across consultations, prescriptions, lab panels, imaging, and hospitalizations with source document links.

### `GET /api/reports/patients/{id}/lab-trends`
Returns statistical variations and longitudinal time-series data for quantitative lab tests (calculated with Pandas & NumPy).

---

## 5. Insurance & Claims
### `GET /api/insurance/patients/{id}`
Returns insurance coverage details, hospitalization episodes, diagnoses, itemized procedures, medications, and claim-supporting source documents.

---

## 6. Clinical Review Queue
### `GET /api/review/queue`
Returns pending documents requiring human clinical review.

### `POST /api/review/{document_id}`
Submits clinician decision (`APPROVED`, `EDITED`, `REJECTED`) with notes and logs audit trail.
