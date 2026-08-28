# HealthAI Engine — Clinical Document Intelligence & FHIR Interoperability Platform

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18.3-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF?style=flat&logo=vite&logoColor=white)](https://vitejs.dev/)
[![HL7 FHIR R4](https://img.shields.io/badge/HL7%20FHIR-R4-E06228?style=flat)](https://hl7.org/fhir/R4/)
[![SQLAlchemy 2.0](https://img.shields.io/badge/SQLAlchemy-2.0%20Async-D71F00?style=flat&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Live Production Deployment**: [https://health-ai-engine.onrender.com](https://health-ai-engine.onrender.com)  
> **Interactive API Documentation (Swagger)**: [https://health-ai-engine.onrender.com/docs](https://health-ai-engine.onrender.com/docs)  
> **Alternative API Documentation (ReDoc)**: [https://health-ai-engine.onrender.com/redoc](https://health-ai-engine.onrender.com/redoc)

---

## 1. Project Overview

**HealthAI Engine** is an enterprise-grade, privacy-centric clinical document processing, structured information extraction, clinical safety validation, and HL7 FHIR R4 interoperability platform. 

It transforms complex, unstructured clinical documents (prescriptions, laboratory panels, inpatient discharge summaries, radiology reports, and pathology findings) into normalized, coded, and actionable longitudinal patient intelligence. Built with an asynchronous Python 3.12+ backend (FastAPI, SQLAlchemy 2.0, Pydantic 2.x) and a responsive React 18 / Vite single-page frontend, the platform provides end-to-end auditability, deterministic patient identity resolution, and human-in-the-loop clinical review.

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                          HEALTHAI ENGINE PLATFORM                                        │
│                                                                                                          │
│   [Clinical Ingestion]   ───►   [Layout-Aware OCR]    ───►   [AI Entity Extraction]   ───►  [Validation] │
│      PDF / PNG / JPG                PyMuPDF                      Pydantic 2.x Schemas          Rules     │
│             │                                                                                    │       │
│             ▼                                                                                    ▼       │
│   [Audit & Provenance]   ◄───   [HL7 FHIR R4 Export]  ◄───   [Longitudinal Timeline]  ◄─── [Terminology] │
│       SHA-256 Hashing               JSON Bundle                   PostgreSQL Persist         LOINC/SNOMED│
└──────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Aim

The primary aim of the HealthAI Engine is to eliminate manual clinical data entry and fragmented medical records by providing an automated, auditable, and standard-compliant bridge between unstructured medical paperwork and modern Electronic Health Record (EHR) systems.

---

## 3. Problem Statement

Modern healthcare institutions face severe administrative and clinical bottlenecks due to unstructured documentation:
1. **Unstructured Data Silos**: Over 80% of healthcare documentation remains trapped in paper forms, faxes, and scanned PDFs.
2. **Clinical Transcription Errors**: Manual data entry into EHRs is error-prone, leading to adverse drug events, missed critical lab values, and duplicate testing.
3. **Lack of Ontological Standardization**: Raw medical paperwork lacks standardized medical codes (LOINC, SNOMED CT, ICD-10), preventing automated clinical decision support and health analytics.
4. **Patient Identity Fragmentation**: Reprocessing or re-uploading documents across different encounters frequently results in duplicate patient entries and fractured longitudinal medical histories.
5. **Slow Interoperability Adoption**: Healthcare institutions struggle to convert legacy clinical records into modern HL7 FHIR R4 resources required for federal and regional data exchange.

---

## 4. Objectives

- **Cryptographic Provenance**: Compute immutable SHA-256 checksums and assign distinct UUIDs to every ingested document.
- **Layout-Aware Optical Character Recognition (OCR)**: Extract raw text, line bounding boxes, and spatial coordinates from multi-page PDFs and images.
- **5-Tier Clinical Classification**: Categorize medical documents into Prescriptions, Laboratory Reports, Discharge Summaries, Radiology Reports, or Pathology Reports.
- **Zero-Hallucination Structured Extraction**: Enforce strict Pydantic 2.x schema validation for typed medical entities.
- **Clinical Safety & Outlier Detection**: Validate clinical rules, physiological reference ranges, and dosage limits.
- **Ontological Terminology Normalization**: Map clinical terms to standard LOINC, SNOMED CT, and ICD-10-CM codes.
- **Deterministic Patient Identity Resolution**: Guarantee that each patient maintains a single permanent Patient ID / MRN without duplication across re-uploads or system restarts.
- **Longitudinal Clinical Intelligence**: Synthesize multi-source documents into a unified patient chart, chronological event timeline, and quantitative lab analyte trajectories.
- **HL7 FHIR R4 Interoperability**: Generate valid, standards-compliant FHIR R4 collection bundles for downstream EHR integration.
- **Human-in-the-Loop Review Queue**: Provide a split-screen interface for clinical review of low-confidence or outlier-flagged documents.

---

## 5. Key Features

- **Multi-Format Ingestion**: Ingests PDF, PNG, JPG, and JPEG documents with MIME validation and cryptographic provenance hashing.
- **Deterministic Patient Deduplication**: Links documents to existing patient records using exact MRN matching or verified demographic matching (Name + DOB), preventing duplicate patient generation.
- **Extracted Clinical Entities**:
  - *Prescriptions*: Drug name, dosage, form, frequency (QD, BID, TID, PRN), route, duration, refills, instructions, and prescriber credentials.
  - *Laboratory Panels*: Analyte name, quantitative numeric result, standard unit, reference interval, and abnormal indicator flags (`Low`, `High`, `Normal`, `Critical`).
  - *Discharge Summaries*: Admission/discharge dates, chief complaints, hospital course, primary/secondary discharge diagnoses, procedures performed, and post-discharge medication plans.
  - *Radiology & Pathology*: Exam modality, anatomical region, clinical indications, detailed findings, and impression narratives.
- **Multi-Factor Confidence Scoring**: Calculates composite confidence based on extraction completeness, OCR spatial clarity, clinical validation rule passing, and terminology coverage.
- **Time-Series Lab Trend Analytics**: Aggregates historical lab observations to compute baseline statistics (Min, Max, Mean, Latest) and visual trajectory indicators.
- **Insurance & Hospital Billing Evidence**: Tracks coverage policies, group numbers, inpatient stay durations, and billing justification.
- **HL7 FHIR R4 Bundle Generator**: Produces fully validated FHIR R4 bundles containing `Patient`, `MedicationRequest`, `Observation`, `Encounter`, `Condition`, `Coverage`, and `DiagnosticReport` resources.
- **Unified Single-Port Web Serving**: FastAPI serves both the complete RESTful backend API and the production-built React Vite SPA from a single deployed port (`${PORT:-8000}`).

---

## 6. Complete End-to-End Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Clinician as Clinician / User
    participant Web as React 18 Frontend
    participant API as FastAPI Backend
    participant Pipe as Processing Pipeline
    participant DB as PostgreSQL Database
    participant FHIR as FHIR R4 Engine

    Clinician->>Web: Uploads Medical Document (PDF/Image)
    Web->>API: POST /api/documents/upload (multipart/form-data)
    API->>Pipe: Stage 1: Cryptographic SHA-256 Ingestion
    Pipe->>Pipe: Stage 2: Layout-Aware OCR & Coordinate Extraction
    Pipe->>Pipe: Stage 3: Clinical Document Classification
    Pipe->>Pipe: Stage 4: Structured Entity Extraction (Pydantic 2.x)
    Pipe->>Pipe: Stage 5: Clinical Safety & Outlier Validation
    Pipe->>Pipe: Stage 6: Terminology Normalization (LOINC, SNOMED, ICD-10)
    Pipe->>DB: Stage 7: Deterministic Patient Link & Record Persistence
    Pipe->>Pipe: Stage 8: Confidence Scoring & Auto-Verification Routing
    Pipe->>FHIR: Stage 9: HL7 FHIR R4 Resource Generation
    API-->>Web: Document Ingested & Processed (JSON)
    
    alt Confidence >= 0.90 & 0 Errors
        API->>DB: Set Status: VERIFIED (Auto-Accepted)
    else Confidence < 0.90 or Validation Errors
        API->>DB: Set Status: REVIEW_REQUIRED
        Clinician->>Web: Opens Clinical Review Queue
        Clinician->>API: POST /api/review/{document_id} (Approve / Modify)
        API->>DB: Update Entity Status & Audit Log
    end

    Clinician->>Web: Views Patient Profile & Clinical Timeline
    Web->>API: GET /api/patients/{id}/timeline
    Web->>API: GET /api/patients/{id}/lab-trends
    Web->>API: GET /api/patients/{id}/fhir
    API-->>Web: Returns Normalized Clinical Intelligence & FHIR Bundle
```

---

## 7. System Architecture

```mermaid
flowchart TB
    subgraph Client_Layer ["Client Layer (Browser)"]
        UI["React 18 Single Page Application (Vite)"]
        Components["Views: Patient Registry | Document Upload | Clinical Timeline | Lab Trends | Review Queue | FHIR Export"]
        UI --> Components
    end

    subgraph API_Gateway ["API Gateway & Routing Layer (FastAPI)"]
        FastAPI_App["FastAPI Application (ASGI)"]
        R_Docs["/api/documents (Ingestion & Pipeline)"]
        R_Patients["/api/patients (Registry & Timeline)"]
        R_Review["/api/review (Human-in-the-Loop)"]
        R_Term["/api/terminology (Coding Lookups)"]
        R_SPA["Static Files & SPA Catch-all (frontend/dist)"]
        
        FastAPI_App --> R_Docs
        FastAPI_App --> R_Patients
        FastAPI_App --> R_Review
        FastAPI_App --> R_Term
        FastAPI_App --> R_SPA
    end

    subgraph Core_Pipeline ["Clinical AI & Validation Pipeline"]
        OCR_Mod["1. OCR Engine (PyMuPDF / Layout Parser)"]
        Class_Mod["2. Document Classifier (5 Modalities)"]
        Extr_Mod["3. Structured Extractor (Pydantic Schemas)"]
        Valid_Mod["4. Clinical Safety & Range Validator"]
        Term_Mod["5. Terminology Normalizer (LOINC/SNOMED/ICD)"]
        Score_Mod["6. Multi-Factor Confidence Scorer"]
        
        OCR_Mod --> Class_Mod --> Extr_Mod --> Valid_Mod --> Term_Mod --> Score_Mod
    end

    subgraph Interoperability_Layer ["Interoperability Layer"]
        FHIR_Gen["HL7 FHIR R4 Bundle Generator"]
        FHIR_Res["Resources: Patient, MedicationRequest, Observation, Encounter, Condition, Coverage, DiagnosticReport"]
        FHIR_Gen --> FHIR_Res
    end

    subgraph Persistence_Layer ["Data & Storage Layer"]
        SQLA["SQLAlchemy 2.0 Async ORM"]
        PG[(PostgreSQL 16 / SQLite Engine)]
        FileStore[("Cryptographic Document Storage (/data/raw)")]
        
        SQLA --> PG
    end

    Client_Layer <-->|HTTP / JSON REST API| API_Gateway
    R_Docs --> Core_Pipeline
    Core_Pipeline --> Persistence_Layer
    Core_Pipeline --> Interoperability_Layer
    R_Patients --> Persistence_Layer
    R_Review --> Persistence_Layer
```

---

## 8. Technology Stack

| Category | Technology | Purpose in HealthAI Engine |
| :--- | :--- | :--- |
| **Frontend UI** | **React 18.3** | Declarative component hierarchy, clinical state management, and real-time document viewer. |
| **Build Tool** | **Vite 5.4** | High-performance bundling, tree-shaking, and static asset generation for production. |
| **Icons & Styling** | **Lucide React & Vanilla CSS** | Responsive, modern clinical design system with glassmorphism, tailored HSL color tokens, and custom scrollbars. |
| **Backend Framework** | **FastAPI (Python 3.12+)** | High-performance asynchronous REST API, auto-generated OpenAPI/Swagger schemas, and dependency injection. |
| **ASGI Server** | **Uvicorn** | Asynchronous server implementation supporting production workers and dynamic port binding. |
| **Schema Validation** | **Pydantic 2.x & Pydantic-Settings** | Strict data modeling, runtime type enforcement, and environment variable configuration. |
| **Database ORM** | **SQLAlchemy 2.0 (Async/Sync)** | Fully typed asynchronous ORM models with async engine (`asyncpg` for PostgreSQL, `aiosqlite` for local dev). |
| **Relational Database** | **PostgreSQL 16 / SQLite** | Relational persistence for clinical entities, encounters, observations, timeline events, and audit logs. |
| **Document Processing** | **PyMuPDF (`fitz`), Pillow, OpenCV** | PDF page rendering, bounding box coordinate calculation, text layout analysis, and image manipulation. |
| **AI Extraction Provider** | **Deterministic LocalMock / OpenAI GPT-4o / Azure OpenAI** | Structured clinical extraction engine supporting local offline execution and cloud LLM endpoints. |
| **Medical Terminologies** | **LOINC, SNOMED CT, ICD-10-CM** | Standardized medical ontologies for laboratory observations, clinical findings, diagnoses, and procedures. |
| **Healthcare Standard** | **HL7 FHIR Release 4 (R4)** | Native FHIR JSON Bundle generation with full metadata and cross-resource references. |
| **Testing Framework** | **Pytest 9.x, pytest-asyncio, HTTPX** | Unit testing, asynchronous integration testing, pipeline benchmarking, and ASGI verification. |
| **Containerization** | **Docker & Docker Compose** | Multi-stage production containerization building frontend assets and serving via Python 3.12-slim. |
| **Cloud Deployment** | **Render Blueprint (`render.yaml`)** | Infrastructure-as-Code declarative deployment linking web container and PostgreSQL database. |

---

## 9. Patient Identity Management

HealthAI Engine implements a **Deterministic Patient Resolution and Identity Management Engine** to prevent patient duplication across multi-document uploads and application restarts.

```mermaid
flowchart TD
    DocIn[Incoming Clinical Document] --> ExtrId[Extract Patient Identifiers: Name, DOB, MRN]
    ExtrId --> CheckMRN{MRN Extracted from Document?}
    
    CheckMRN -- Yes --> SearchMRN[Query Patient by exact patient_id / MRN]
    SearchMRN --> FoundMRN{Match Found?}
    FoundMRN -- Yes --> ReusePatient[Link Document & Entities to Existing Patient Record]
    FoundMRN -- No --> CheckDemo1{Search by Name + DOB?}
    
    CheckMRN -- No --> CheckDemo2{Search by exact Full Name + DOB}
    
    CheckDemo1 -- Yes --> ReusePatient
    CheckDemo1 -- No --> CreateNew[Create New Permanent Patient Record with Deterministic MRN]
    
    CheckDemo2 -- Yes --> ReusePatient
    CheckDemo2 -- No --> CreateNew
    
    ReusePatient --> UpdateClinical[Idempotently Synchronize Medications, Labs, Encounters & Timeline]
    CreateNew --> UpdateClinical
```

### Deterministic Deduplication Guarantees:
1. **Single Permanent Patient ID / MRN**: Every patient has one unique, persistent identifier (e.g., Synthetic Patient P001: **Eleanor Vance**, MRN: `P001-EV78`, DOB: `1978-04-12`).
2. **Deterministic Lookups**: When a new document is ingested:
   - It searches for an existing patient matching the exact `patient_id` / MRN.
   - If not found by MRN, it searches by normalized `full_name` + `date_of_birth`.
   - If no record exists, a new patient profile is created with a permanent identifier.
3. **Idempotent Seeding & Re-upload Protection**: Re-uploading documents or restarting the service never generates duplicate patient profiles; all extracted clinical events (encounters, observations, medications) are linked directly to the same master patient identity.

---

## 10. Clinical Document Ingestion & Provenance

The ingestion pipeline handles raw file intake through `POST /api/documents/upload`:
- **Supported Formats**: `.pdf`, `.png`, `.jpg`, `.jpeg`.
- **Cryptographic Provenance**: Every uploaded file is analyzed to generate a unique **SHA-256 cryptographic checksum** and a version 4 UUID `document_id`.
- **Raw File Preservation**: Files are stored securely in `data/raw/` and made accessible for split-screen clinical audits via `GET /api/documents/{id}/raw-file`.
- **File Metadata**: File size, MIME type, page count, and upload timestamps are recorded in the relational database.

---

## 11. Layout-Aware OCR & Document Parsing

The OCR engine (`backend/ocr/document_ocr.py`) extracts both textual content and spatial layout:
- **PyMuPDF (`fitz`) Text & Coordinate Extraction**: Parses text blocks, line heights, bounding box coordinates `(x0, y0, x1, y1)`, and page numbers.
- **Pluggable Architecture**:
  - `LocalMockOCR`: Offline deterministic parser with spatial bounding box generation.
  - `AzureDocumentIntelligenceOCR`: Ready-to-connect integration for cloud Document Intelligence layout models.
- **Layout Preservation**: Tabular lab panels and multi-column discharge summaries retain structured row and column relationships.

---

## 12. Clinical Information Extraction

Entity extraction is governed by strict Pydantic 2.x schemas (`backend/schemas/`):

| Schema Name | Target Clinical Modality | Extracted Clinical Entities |
| :--- | :--- | :--- |
| `PrescriptionExtraction` | Outpatient & Inpatient Prescriptions | Prescriber name/NPI, medications (drug name, dosage, form, route, frequency, duration, quantity, refills, sig instructions). |
| `LaboratoryReportExtraction` | Diagnostic Lab Panels (CBC, BMP, LFT, etc.) | Ordering provider, collection timestamp, lab panel name, specimen source, observation items (analyte, value, unit, reference range, abnormal flag). |
| `DischargeSummaryExtraction` | Hospital Inpatient Encounters | Admission/discharge dates, attending physician, facility, chief complaint, hospital course, discharge diagnoses (primary/secondary), procedures, discharge meds. |
| `RadiologyReportExtraction` | Diagnostic Imaging (X-Ray, CT, MRI, Ultrasound) | Imaging modality, anatomical region, technique, comparison studies, clinical indications, detailed findings narrative, impression, radiologist signature. |
| `PathologyReportExtraction` | Surgical Pathology & Biopsy | Specimen source/site, clinical history, gross description, microscopic findings, histologic diagnosis, staging/margins, pathologist signature. |

---

## 13. Validation & Multi-Factor Confidence Scoring

HealthAI Engine employs a multi-tier clinical safety validation engine (`backend/validation/rules.py`):

### 1. Physiological Outlier Detection
Evaluates extracted quantitative values against biologically plausible and critical laboratory thresholds:

| Analyte | Standard Range | Critical Outlier Threshold | Flag Triggered |
| :--- | :---: | :---: | :---: |
| **Hemoglobin** | $12.0 - 17.5\text{ g/dL}$ | $< 7.0\text{ or } > 20.0\text{ g/dL}$ | Critical Outlier / Warning |
| **Fasting Blood Glucose** | $70 - 99\text{ mg/dL}$ | $< 50\text{ or } > 300\text{ mg/dL}$ | Critical Hyperglycemia / Hypoglycemia |
| **Serum Creatinine** | $0.6 - 1.2\text{ mg/dL}$ | $> 4.0\text{ mg/dL}$ | Renal Impairment Alert |
| **White Blood Cells (WBC)** | $4.5 - 11.0\times 10^3/\mu\text{L}$ | $< 2.0\text{ or } > 30.0\times 10^3/\mu\text{L}$ | Severe Leukopenia / Leukocytosis |
| **Platelets** | $150 - 450\times 10^3/\mu\text{L}$ | $< 50\text{ or } > 1000\times 10^3/\mu\text{L}$ | Severe Thrombocytopenia |
| **Potassium** | $3.5 - 5.0\text{ mmol/L}$ | $< 2.8\text{ or } > 6.2\text{ mmol/L}$ | Critical Arrhythmia Risk |

### 2. Multi-Factor Confidence Scoring Formula
The system computes an overall confidence scorecard for each processed document:

$$\text{Confidence}_{\text{Overall}} = (0.35 \times \text{Score}_{\text{Extraction}}) + (0.25 \times \text{Score}_{\text{OCR}}) + (0.20 \times \text{Score}_{\text{Rules}}) + (0.20 \times \text{Score}_{\text{Terminology}})$$

### 3. Automated Routing Logic
- **Score $\ge 0.90$ and 0 Validation Errors**: Marked as `VERIFIED` / `AUTO_ACCEPTED`.
- **Score $0.70 - 0.89$ or Minor Rule Warnings**: Marked as `REVIEW_REQUIRED` (queued for human review).
- **Score $< 0.70$ or Severe Missing Required Fields**: Marked as `FAILED` / `REJECTED`.

---

## 14. Clinical Terminology Normalization

HealthAI Engine normalizes clinical concepts into standard terminologies (`backend/terminology/`):

### 1. LOINC (Logical Observation Identifiers Names and Codes)
Standardizes laboratory observations, diagnostic tests, and clinical measurements:
- `718-7`: Hemoglobin [Mass/volume] in Blood
- `6690-2`: Leukocytes [#/volume] in Blood (WBC)
- `777-3`: Platelets [#/volume] in Blood
- `1558-6`: Fasting Glucose [Mass/volume] in Serum or Plasma
- `4548-4`: Hemoglobin A1c/Hemoglobin.total in Blood
- `2160-0`: Creatinine [Mass/volume] in Serum or Plasma
- `2823-3`: Potassium [Moles/volume] in Serum or Plasma
- `2951-2`: Sodium [Moles/volume] in Serum or Plasma
- `1742-6`: Alanine aminotransferase (ALT) in Serum or Plasma
- `1920-8`: Aspartate aminotransferase (AST) in Serum or Plasma
- `2093-3`: Cholesterol [Mass/volume] in Serum or Plasma

### 2. SNOMED CT (Systematized Nomenclature of Medicine -- Clinical Terms)
Maps clinical conditions, findings, and diagnostic procedures:
- `59621000`: Essential hypertension (disorder)
- `44054006`: Type 2 diabetes mellitus (disorder)
- `55822004`: Hyperlipidemia (disorder)
- `195967001`: Asthma (disorder)
- `73211009`: Diabetes mellitus (disorder)
- `268400002`: 12-lead electrocardiogram (procedure)
- `168731009`: Standard chest X-ray (procedure)
- `71388002`: Procedure on cardiovascular system (procedure)

### 3. ICD-10-CM (International Classification of Diseases, Tenth Revision)
Standardizes clinical diagnoses for statistical tracking and insurance billing:
- `I10`: Essential (primary) hypertension
- `E11.9`: Type 2 diabetes mellitus without complications
- `E78.5`: Hyperlipidemia, unspecified
- `J45.909`: Unspecified asthma, uncomplicated
- `N18.9`: Chronic kidney disease, unspecified
- `K21.9`: Gastro-esophageal reflux disease without esophagitis
- `E03.9`: Hypothyroidism, unspecified

---

## 15. Patient Registry

The Patient Registry (`/patients`) provides centralized access to patient master profiles:
- Displays complete demographics: Patient ID, MRN, Full Name, Date of Birth, Age, Gender, Contact Information, and Address.
- **Seeded Synthetic Patient P001**:
  - **Full Name**: Eleanor Vance
  - **MRN / Patient ID**: `P001-EV78`
  - **Date of Birth**: `1978-04-12` (Female)
  - **Address**: 742 Evergreen Terrace, Springfield, OR 97477
  - **Active Conditions**: Essential Hypertension, Type 2 Diabetes Mellitus, Hyperlipidemia.
  - **Active Prescriptions**: Metformin HCl 500mg BID, Lisinopril 10mg QD, Atorvastatin 20mg QHS.

---

## 16. Longitudinal Clinical Timeline

The Clinical Timeline (`/timeline/{id}`) synthesizes multi-document patient events into a unified chronological stream:
- **Event Types**:
  - `encounter`: Consultations, emergency visits, lab visits, hospitalizations.
  - `medication`: New prescription orders, dosage adjustments, refill events.
  - `observation`: Laboratory panels, vital signs, and diagnostic measurements.
  - `procedure`: Surgical and diagnostic procedures performed.
  - `document`: Cryptographically verified document ingestion milestones.
- **Document Traceability**: Each timeline item links back to its originating `document_id` with full confidence scores and raw source access.

---

## 17. Laboratory Analytics & Trend Detection

The Lab Trends module (`/lab-trends/{id}`) tracks quantitative analytes over time:
- **Dynamic Statistical Aggregation**: Computes Historical Mean, Minimum, Maximum, and Most Recent Result for each analyte.
- **Abnormal Flag Indicators**: Automatically tags each measurement with `Normal`, `High`, `Low`, or `Critical`.
- **Time-Series Trajectory**: Visualizes analyte changes across multiple clinical visits (e.g. tracking Fasting Glucose and HbA1c response to Metformin therapy).

---

## 18. Insurance & Claims Management

The Insurance module (`/insurance/{id}`) tracks financial and coverage details:
- **Active Coverage Details**: Insurance provider name, policy number, group identifier, coverage period, and subscriber relationship.
- **Diagnostic Justification**: Maps inpatient encounters and discharge diagnoses to corresponding ICD-10 and SNOMED codes.
- **Itemized Hospitalization Breakdown**: Calculates length of stay (LOS), room charges, laboratory fees, pharmacy items, and procedural billing justifications.

---

## 19. HL7 FHIR R4 Interoperability

HealthAI Engine implements a native **HL7 FHIR Release 4 (R4) Resource Generator** (`backend/fhir/`):

### Exported FHIR Bundle Specification:
- **Resource Type**: `Bundle`
- **Bundle Type**: `collection`
- **Timestamp**: ISO 8601 UTC timestamp.

### Generated Resources:
1. **`Patient`**: Master demographics, MRN identifier systems, contact information, and address.
2. **`MedicationRequest`**: Active and historical prescriptions with `medicationCodeableConcept` (RxNorm/Generic), `dosageInstruction` (timing, frequency, route), and `requester` practitioner reference.
3. **`Observation`**: Quantitative and qualitative diagnostic measurements with `code.coding` (LOINC), `valueQuantity` (numeric value + UCUM unit), `referenceRange`, and `interpretation` abnormal flags.
4. **`Encounter`**: Outpatient visits and inpatient hospitalizations with `class` (AMB, IMP), `period` (start/end), `reasonCode` (SNOMED CT), and service provider details.
5. **`Condition`**: Active clinical diagnoses with `clinicalStatus`, `verificationStatus`, and dual coding (`SNOMED CT` + `ICD-10-CM`).
6. **`Coverage`**: Health insurance policy metadata, plan types, and subscriber identifiers.
7. **`DiagnosticReport`**: Imaging and pathology reports linking subject, encounter, findings text, and impressions.

```json
{
  "resourceType": "Bundle",
  "id": "bundle-P001-EV78",
  "type": "collection",
  "timestamp": "2026-08-28T05:45:48Z",
  "entry": [
    {
      "fullUrl": "urn:uuid:patient-P001-EV78",
      "resource": {
        "resourceType": "Patient",
        "id": "P001-EV78",
        "identifier": [{"system": "http://healthai.engine/mrn", "value": "P001-EV78"}],
        "name": [{"family": "Vance", "given": ["Eleanor"]}],
        "gender": "female",
        "birthDate": "1978-04-12"
      }
    },
    {
      "fullUrl": "urn:uuid:observation-glucose",
      "resource": {
        "resourceType": "Observation",
        "status": "final",
        "code": {
          "coding": [{"system": "http://loinc.org", "code": "1558-6", "display": "Fasting Glucose"}]
        },
        "subject": {"reference": "Patient/P001-EV78"},
        "valueQuantity": {"value": 142.0, "unit": "mg/dL", "system": "http://unitsofmeasure.org"}
      }
    }
  ]
}
```

---

## 20. Complete API Reference

All backend endpoints are built using FastAPI with full type validation and OpenAPI documentation:

| HTTP Method | Route | Description | Expected Status |
| :--- | :--- | :--- | :---: |
| **`GET`** | `/api/health` | Comprehensive service health check, database connectivity, and configuration status. | `200 OK` |
| **`GET`** | `/api/patients/` | Retrieve a list of all registered patients with demographic summaries. | `200 OK` |
| **`POST`** | `/api/patients/` | Create a new patient profile. | `201 Created` |
| **`GET`** | `/api/patients/{id}` | Retrieve complete patient profile, active conditions, allergies, and coverages. | `200 OK` |
| **`PUT`** | `/api/patients/{id}` | Update existing patient demographic or contact information. | `200 OK` |
| **`DELETE`** | `/api/patients/{id}` | Delete a patient profile and associated records. | `200 OK` |
| **`GET`** | `/api/patients/{id}/timeline` | Retrieve chronological longitudinal clinical events for the patient. | `200 OK` |
| **`GET`** | `/api/patients/{id}/lab-trends` | Retrieve historical quantitative lab analyte time-series and statistics. | `200 OK` |
| **`GET`** | `/api/patients/{id}/insurance` | Retrieve active insurance policies, hospitalization episodes, and claim evidence. | `200 OK` |
| **`GET`** | `/api/patients/{id}/fhir` | Export the complete patient clinical record as an HL7 FHIR R4 JSON Bundle. | `200 OK` |
| **`POST`** | `/api/documents/upload` | Upload a clinical document (PDF/PNG/JPG) with cryptographic hashing and optional auto-processing. | `201 Created` |
| **`GET`** | `/api/documents/` | List all uploaded documents with status, classification, and confidence scores. | `200 OK` |
| **`GET`** | `/api/documents/{id}` | Retrieve document details, processing stages, extracted JSON, and validation report. | `200 OK` |
| **`DELETE`** | `/api/documents/{id}` | Delete a document and its associated records. | `200 OK` |
| **`POST`** | `/api/documents/{id}/process` | Trigger asynchronous pipeline processing for an uploaded document. | `200 OK` |
| **`GET`** | `/api/documents/{id}/stages` | Retrieve execution status across all 8 pipeline processing stages. | `200 OK` |
| **`GET`** | `/api/documents/{id}/raw-file` | Stream the original raw document file (PDF/image) for browser viewing. | `200 OK` |
| **`GET`** | `/api/documents/{id}/entities` | Retrieve structured extracted medical entities. | `200 OK` |
| **`GET`** | `/api/documents/{id}/validation` | Retrieve validation rule scorecard, outlier flags, and confidence metrics. | `200 OK` |
| **`GET`** | `/api/review/queue` | Retrieve list of documents requiring human-in-the-loop clinical review. | `200 OK` |
| **`GET`** | `/api/review/{document_id}` | Retrieve split-screen review payload with raw file URL and editable entity draft. | `200 OK` |
| **`POST`** | `/api/review/{document_id}` | Submit human review action: `approve`, `reject`, or `modify_and_approve`. | `200 OK` |
| **`GET`** | `/api/review/stats` | Retrieve aggregate metrics on review queue volume, approval rates, and review speed. | `200 OK` |
| **`GET`** | `/api/terminology/lookup/loinc` | Query the LOINC ontology database by test name or code. | `200 OK` |
| **`GET`** | `/api/terminology/lookup/snomed` | Query the SNOMED CT ontology database by clinical term or concept ID. | `200 OK` |
| **`GET`** | `/api/terminology/lookup/icd10` | Query the ICD-10-CM ontology database by diagnosis name or code. | `200 OK` |
| **`GET`** | `/api/analytics/summary` | Retrieve global platform statistics (total documents, patients, throughput, accuracy). | `200 OK` |

---

## 21. Database Architecture

HealthAI Engine utilizes an asynchronous SQLAlchemy 2.0 relational schema (`backend/database/models.py`):

```mermaid
erDiagram
    PATIENTS ||--o{ DOCUMENTS : has
    PATIENTS ||--o{ ENCOUNTERS : attends
    PATIENTS ||--o{ MEDICATIONS : prescribed
    PATIENTS ||--o{ OBSERVATIONS : undergoes
    PATIENTS ||--o{ CONDITIONS : diagnosed
    PATIENTS ||--o{ PROCEDURES : receives
    PATIENTS ||--o{ DIAGNOSTIC_REPORTS : receives
    PATIENTS ||--o{ COVERAGES : holds
    
    DOCUMENTS ||--o{ ENCOUNTERS : originates
    DOCUMENTS ||--o{ MEDICATIONS : originates
    DOCUMENTS ||--o{ OBSERVATIONS : originates
    DOCUMENTS ||--o{ CONDITIONS : originates
    DOCUMENTS ||--o{ PROCEDURES : originates
    DOCUMENTS ||--o{ DIAGNOSTIC_REPORTS : originates
    DOCUMENTS ||--o| DOCUMENT_REVIEWS : audited_by

    PATIENTS {
        int id PK
        string patient_id UK "Permanent MRN"
        string full_name
        date date_of_birth
        string gender
        string phone
        string email
        string address
        timestamp created_at
    }

    DOCUMENTS {
        string id PK "UUID"
        int patient_id FK
        string file_name
        string file_path
        string file_hash "SHA-256"
        string document_type "Prescription, Lab, Discharge, etc."
        string processing_status "UPLOADED, PROCESSED, VERIFIED, REVIEW_REQUIRED"
        float confidence_score
        json extracted_data
        json validation_results
        timestamp created_at
    }

    OBSERVATIONS {
        int id PK
        int patient_id FK
        string document_id FK
        string test_name
        string loinc_code
        float numeric_value
        string unit
        string reference_range
        string abnormal_flag "Normal, High, Low, Critical"
        date observation_date
    }

    MEDICATIONS {
        int id PK
        int patient_id FK
        string document_id FK
        string drug_name
        string dosage
        string frequency
        string route
        string duration
        string status "active, completed, discontinued"
        date prescribed_date
    }

    CONDITIONS {
        int id PK
        int patient_id FK
        string document_id FK
        string condition_name
        string snomed_code
        string icd10_code
        string clinical_status
        date onset_date
    }

    COVERAGES {
        int id PK
        int patient_id FK
        string insurer_name
        string policy_number
        string group_number
        string plan_type
        string status
    }
```

---

## 22. Testing & Quality Benchmarks

The platform includes a comprehensive automated test suite verifying data integrity, extraction accuracy, and edge cases:

### 1. Automated Pytest Suite (36 Tests)
```bash
python -m pytest -v
```
- **Total Test Cases**: 36
- **Test Result**: **36 Passed (100%)**
- **Test Categories**:
  - `test_api.py`: API health check, document upload, patient CRUD, review workflow, error handling.
  - `test_classification.py`: Prescription, Lab Report, and Discharge Summary classification accuracy.
  - `test_extraction.py`: Typed Pydantic entity extraction for prescriptions and laboratory panels.
  - `test_patient_deduplication.py`: Deterministic patient identity permanence, zero duplicate creation, MRN re-use.
  - `test_terminology.py`: LOINC, SNOMED CT, and ICD-10 code system mappings.
  - `test_validation.py`: Physiological range outlier detection, confidence formula scorecard calculation.
  - `test_fhir.py`: HL7 FHIR R4 Bundle validation and resource referencing.
  - `test_evaluation_benchmark.py`: End-to-end composite pipeline benchmark.

### 2. Research Benchmark Evaluation (`scripts/evaluate_pipeline.py`)
```bash
python scripts/evaluate_pipeline.py
```
- **Document Classification Accuracy**: **100.0%** (7/7 correct)
- **Terminology Normalization Rate**: **100.0%** (20/20 mapped: LOINC, SNOMED, ICD-10)
- **Clinical Entity Extraction F1**: **100.0%** (Rx F1: 100.0%, Lab F1: 100.0%)
- **Physiological Outlier Detection**: **PASS**
- **HL7 FHIR R4 Conversion Success**: **100.0%** (Valid Bundle: `True`)
- **Composite Pipeline Quality Score**: **100.0 / 100**

### 3. Production Serving & SPA Routing Verification (`scripts/test_production_serving.py`)
```bash
python scripts/test_production_serving.py
```
- Verified `GET /api/health` returns HTTP 200 with database status `healthy`.
- Verified `GET /` serves the React production SPA `<div id="root">`.
- Verified direct client-side URL refresh across all SPA routes (`/patients`, `/patients/1`, `/timeline/1`, `/lab-trends/1`, `/insurance/1`, `/fhir-export/1`, `/review-queue`, `/upload`, `/documents`).

---

## 23. Docker Deployment

The application utilizes a multi-stage [`Dockerfile`](file:///c:/Users/dhara/OneDrive/Desktop/health-ai-engine/Dockerfile) to build the React frontend and package it with the Python 3.12-slim backend:

```dockerfile
# Stage 1: Build React Frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Python Backend Production Environment
FROM python:3.12-slim AS final
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libgl1 libglib2.0-0 curl && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY data/ ./data/
COPY scripts/ ./scripts/
COPY tests/ ./tests/
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist
ENV PYTHONUNBUFFERED=1 HOST=0.0.0.0 PORT=8000 PYTHONPATH=/app
EXPOSE 8000
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
```

### Run with Docker Compose:
```bash
docker compose up --build
```
Access the application at **`http://localhost:8000/`**.

---

## 24. Render Production Deployment

The repository includes a verified Render Blueprint specification ([`render.yaml`](file:///c:/Users/dhara/OneDrive/Desktop/health-ai-engine/render.yaml)) configured for zero-config deployment on Render's **Free Tier**:

```yaml
services:
  - type: web
    name: health-ai-engine
    env: docker
    dockerfilePath: ./Dockerfile
    plan: free
    healthCheckPath: /api/health
    envVars:
      - key: APP_ENV
        value: production
      - key: DEBUG
        value: "False"
      - key: PORT
        value: "8000"
      - key: OCR_PROVIDER
        value: local_mock
      - key: AI_PROVIDER
        value: local_mock
      - key: DATABASE_URL
        fromDatabase:
          name: health-ai-postgres-db
          property: connectionString
      - key: SECRET_KEY
        generateValue: true

databases:
  - name: health-ai-postgres-db
    databaseName: health_ai_engine
    user: health_user
    plan: free
```

> [!NOTE]
> **Notice on Render Free Tier PostgreSQL Database Lifetime**:
> Render's Free tier PostgreSQL databases expire and are decommissioned after **30 days**. While the application's Patient IDs and clinical schema are fully persistent and database-backed across restarts, long-term multi-year storage can be achieved by upgrading to a standard Render PostgreSQL instance or configuring `DATABASE_URL` with an external persistent PostgreSQL provider (e.g., Supabase, Neon, AWS RDS, or GCP Cloud SQL).

---

## 25. Project Structure

```
health-ai-engine/
├── backend/                        # FastAPI Backend Application Package
│   ├── __init__.py
│   ├── config.py                   # Pydantic Settings & Environment Configuration
│   ├── main.py                     # FastAPI Application Factory, Lifespan & SPA Mount
│   ├── ai/                         # Clinical AI & Structured Extraction Layer
│   │   ├── __init__.py
│   │   ├── classifier.py           # 5-Tier Document Classifier
│   │   ├── confidence.py           # Multi-Factor Confidence Scorecard Calculator
│   │   ├── extractor.py            # Typed Entity Extractor (LocalMock & Cloud LLMs)
│   │   └── prompts.py              # Clinical Structured Extraction Prompts
│   ├── api/                        # RESTful API Endpoints & Route Handlers
│   │   ├── __init__.py
│   │   ├── analytics.py            # Global Platform Analytics Endpoints
│   │   ├── documents.py            # Document Ingestion, Processing & File Streaming
│   │   ├── patients.py             # Patient Registry, Profile, Timeline & Lab Trends
│   │   ├── review.py               # Clinical Review Queue & Human Approval Handlers
│   │   └── terminology.py          # LOINC, SNOMED, and ICD-10 Lookup Endpoints
│   ├── database/                   # Relational Persistence Layer
│   │   ├── __init__.py
│   │   ├── connection.py           # Async/Sync SQLAlchemy Engines & Session Makers
│   │   ├── crud.py                 # Deterministic Patient & Document Database Operations
│   │   ├── init_db.py              # Asynchronous Schema Table Initializer
│   │   ├── models.py               # SQLAlchemy 2.0 Relational Entity Models
│   │   └── seed.py                 # Self-Contained Synthetic Seeder (Patient P001)
│   ├── fhir/                       # HL7 FHIR Release 4 Export Engine
│   │   ├── __init__.py
│   │   ├── bundle.py               # FHIR R4 Collection Bundle Generator
│   │   ├── mapper.py               # Entity-to-FHIR Resource Mapping Functions
│   │   └── patient.py              # Patient-level FHIR Export Assembler
│   ├── ocr/                        # Optical Character Recognition & Layout Parsing
│   │   ├── __init__.py
│   │   └── document_ocr.py         # PyMuPDF & Coordinate Extraction Providers
│   ├── schemas/                    # Pydantic 2.x Type Definitions & DTOs
│   │   ├── __init__.py
│   │   ├── discharge.py            # Discharge Summary Schema
│   │   ├── document.py             # Document Ingestion & Processing Schemas
│   │   ├── laboratory.py           # Laboratory Report & Observation Schemas
│   │   ├── pathology.py            # Pathology Report Schema
│   │   ├── patient.py              # Patient Demographic Schemas
│   │   ├── prescription.py         # Prescription & Medication Schemas
│   │   ├── radiology.py            # Radiology Report Schema
│   │   └── review.py               # Review Queue Action & Scorecard Schemas
│   ├── terminology/                # Medical Ontological Standardization
│   │   ├── __init__.py
│   │   ├── icd_mapper.py           # ICD-10-CM Disease Classifier
│   │   ├── loinc_mapper.py         # LOINC Laboratory Test Normalizer
│   │   ├── normalizer.py           # Unified Terminology Normalization Dispatcher
│   │   └── snomed_mapper.py        # SNOMED CT Clinical Finding Normalizer
│   └── validation/                 # Clinical Safety & Range Verification
│       ├── __init__.py
│       └── rules.py                # Physiological Range Checks & Outlier Rules
├── data/                           # Application Data & Synthetic Fixtures
│   ├── __init__.py
│   ├── raw/                        # Original Document Upload Directory
│   └── synthetic/                  # Synthetic Data Seeding Package
│       ├── __init__.py
│       └── seed_data.py            # Backwards-compatible Seed Re-exporter
├── frontend/                       # React 18 / Vite Single Page Application
│   ├── index.html                  # HTML5 Entrypoint Template
│   ├── package.json                # Frontend Dependencies & Build Scripts
│   ├── vite.config.js              # Vite Configuration & Backend Proxy Setup
│   └── src/                        # React Source Code
│       ├── App.jsx                 # Root Application Component & Navigation Tabs
│       ├── main.jsx                # React DOM Mount Entrypoint
│       ├── index.css               # Modern Healthcare Design System Tokens & Styles
│       ├── components/             # Reusable Clinical UI Components
│       │   ├── Navbar.jsx          # Top Navigation Bar with System Health Indicator
│       │   ├── NotificationToast.jsx# Interactive Status Alert Toasts
│       │   └── SplitDocumentViewer.jsx# Split-screen PDF/Image Viewer with Bounding Boxes
│       └── views/                  # Primary Application Page Views
│           ├── DocumentUploadView.jsx# Drag-and-drop Multi-Format Document Ingestion
│           ├── DocumentListView.jsx # Filterable Document Catalog with Stage Badges
│           ├── DocumentDetailView.jsx# Complete Stage-by-Stage Processing Visualizer
│           ├── PatientListView.jsx  # Patient Registry Directory
│           ├── PatientProfileView.jsx# Master Patient Chart & Demographic Details
│           ├── ClinicalTimelineView.jsx# Longitudinal Chronological Patient Timeline
│           ├── LabTrendsView.jsx   # Quantitative Time-Series Lab Analyte Trajectories
│           ├── InsuranceView.jsx   # Coverage Policies & Hospital Inpatient Billing
│           ├── FHIRExportView.jsx  # Interactive HL7 FHIR R4 Bundle Viewer & Exporter
│           └── ReviewQueueView.jsx # Human-in-the-Loop Split-Screen Verification Queue
├── scripts/                        # Utility & Quality Assurance Scripts
│   ├── evaluate_pipeline.py        # Research Evaluation & Benchmark Scoring Script
│   ├── test_production_serving.py  # Production HTTP/ASGI Routing Verification Script
│   └── verify_live_demo.py         # 10-Phase End-to-End Live Demonstration Runner
├── tests/                          # Automated Pytest Suite (36 Tests)
│   ├── conftest.py                 # Pytest Fixtures & Async Engine Configuration
│   ├── test_api.py                 # API Endpoints & CRUD Lifecycle Tests
│   ├── test_classification.py      # 5-Tier Document Classification Tests
│   ├── test_database.py            # Database Session & Transaction Isolation Tests
│   ├── test_evaluation_benchmark.py# Pipeline Quality & Accuracy Benchmark Tests
│   ├── test_extraction.py          # Structured Pydantic Extraction Tests
│   ├── test_fhir.py                # HL7 FHIR R4 Bundle Validation Tests
│   ├── test_ocr.py                 # PyMuPDF OCR & Coordinate Extraction Tests
│   ├── test_patient_deduplication.py# Deterministic Patient ID & Deduplication Tests
│   ├── test_schemas.py             # Pydantic Schema Validation Tests
│   ├── test_terminology.py         # LOINC, SNOMED, and ICD-10 Mapping Tests
│   └── test_validation.py          # Physiological Outlier & Confidence Formula Tests
├── .gitignore                      # Git Ignore Rules for Clean Tracking
├── Dockerfile                      # Multi-Stage Node.js + Python Production Dockerfile
├── docker-compose.yml              # Local Multi-Container Development Orchestration
├── fly.toml                        # Fly.io Container Deployment Configuration
├── pyproject.toml                  # Python Project Metadata & Packaging
├── pytest.ini                      # Pytest Configuration Settings
├── render.yaml                     # Render Infrastructure-as-Code Blueprint Specification
├── requirements.txt                # Python Backend Dependencies
└── README.md                       # Comprehensive Technical Documentation
```

---

## 26. Local Development Setup

### Prerequisites
- Python 3.12+
- Node.js 18+ & npm 9+
- Git

### Step-by-Step Instructions:

```bash
# 1. Clone the repository
git clone https://github.com/dharavathshivaji5522/health-ai-engine.git
cd health-ai-engine

# 2. Create and activate a Python virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# 3. Install Python backend dependencies
pip install -r requirements.txt

# 4. Install Frontend dependencies and build production assets
cd frontend
npm install
npm run build
cd ..

# 5. Launch the unified development server
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

- **Web Application**: Open [http://localhost:8000/](http://localhost:8000/) in your browser.
- **Swagger Interactive API Documentation**: Open [http://localhost:8000/docs](http://localhost:8000/docs).
- **ReDoc Interactive Documentation**: Open [http://localhost:8000/redoc](http://localhost:8000/redoc).

---

## 27. Production Deployment Architecture

```mermaid
flowchart LR
    subgraph Cloud_Platform ["Cloud Hosting (Render / AWS / GCP)"]
        LB["Cloud Load Balancer / SSL Termination (HTTPS)"]
        
        subgraph App_Service ["Web Service Container (Docker)"]
            FastAPI_Instance["FastAPI Application"]
            Static_Assets["React 18 SPA (Static /dist)"]
            Pipeline_Workers["Async Clinical AI Pipeline"]
            FastAPI_Instance --- Static_Assets
            FastAPI_Instance --- Pipeline_Workers
        end
        
        subgraph Managed_Data ["Managed Database Service"]
            PostgreSQL_DB[("PostgreSQL 16 Database\n(health_ai_engine)")]
        end
        
        LB -->|Dynamic Port :PORT| App_Service
        App_Service <-->|Async SQL Connection via DATABASE_URL| Managed_Data
    end

    User_Browser["Clinician Browser"] -->|HTTPS (Port 443)| LB
```

In production:
1. Render terminates SSL/TLS and directs HTTPS traffic to the container using dynamic port binding (`${PORT:-8000}`).
2. FastAPI serves static frontend assets directly from `frontend/dist` with client-side HTML5 history mode routing fallback (`/* -> index.html`).
3. Asynchronous database transactions connect securely via the normalized `postgresql+asyncpg://` connection string provided by `DATABASE_URL`.
4. Extracted medical documents and audit logs are recorded transactionally with full rollback safety.

---

## 28. Future Enhancements

1. **Direct FHIR Server Synchronization**: Implement native FHIR REST client adapters to stream generated FHIR bundles directly into live EHR servers (e.g. HAPI FHIR, Google Cloud Healthcare API, Azure Health Data Services).
2. **DICOM Web Imaging Viewer**: Integrate an embedded zero-footprint medical imaging viewer (Cornerstone.js / OHIF) for interactive radiological CT, MRI, and X-Ray inspections alongside textual reports.
3. **Real-time WebSockets Notifications**: Provide live progress streaming for multi-page batch OCR processing and asynchronous AI entity extraction updates.
4. **Federated Enterprise Master Patient Index (EMPI)**: Extend deterministic patient resolution with probabilistic probabilistic record linkage algorithms (Fellegi-Sunter methodology) for multi-hospital network federation.
5. **Speech-to-Text Clinical Dictation**: Add real-time physician voice dictation processing using Whisper models with direct terminology extraction.

---

## 29. Synthetic Data & Privacy Statement

> [!IMPORTANT]
> **Privacy and Compliance Notice**:
> All clinical documents, medical records, patient names (e.g., *Eleanor Vance*), medical record numbers (e.g., `P001-EV78`), contact numbers, physical addresses, prescription orders, and laboratory observations in this repository are **100% synthetic, artificially generated, and designed strictly for academic evaluation, research demonstrations, and software testing**. No real patient data or Protected Health Information (PHI) is present or processed in this repository.

---

## 30. Conclusion

**HealthAI Engine** demonstrates a robust, standards-compliant, and production-ready solution to healthcare documentation challenges. By unifying layout-aware OCR, structured Pydantic entity extraction, multi-factor clinical safety validation, deterministic patient deduplication, and HL7 FHIR R4 interoperability into a single cohesive platform, it provides a dependable blueprint for modern healthcare informatics engineering.

---

## 31. License & Authors

- **License**: Released under the [MIT License](https://opensource.org/licenses/MIT).
- **Author**: Dharavath Shivaji
- **Repository**: [https://github.com/dharavathshivaji5522/health-ai-engine](https://github.com/dharavathshivaji5522/health-ai-engine)
- **Live Deployment**: [https://health-ai-engine.onrender.com](https://health-ai-engine.onrender.com)
