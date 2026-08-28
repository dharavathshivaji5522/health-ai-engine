# HealthAI Engine

### Multi-Patient Clinical Document Intelligence & HL7 FHIR R4 Platform

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=111111)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![FHIR](https://img.shields.io/badge/HL7-FHIR%20R4-E06228)](https://hl7.org/fhir/R4/)
[![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

> **HealthAI Engine** converts unstructured clinical documents into structured, longitudinal, patient-specific healthcare intelligence. It combines document ingestion, OCR, clinical extraction and validation, terminology normalization, patient identity resolution, laboratory analytics, insurance evidence, human review, and HL7 FHIR R4 export in one full-stack application.

## 🔗 Live Demo

- **Web application:** https://health-ai-engine.onrender.com
- **Swagger API:** https://health-ai-engine.onrender.com/docs
- **ReDoc:** https://health-ai-engine.onrender.com/redoc

## ✨ Why this project

Healthcare records often arrive as disconnected PDFs, scans, images, prescriptions, laboratory reports, discharge summaries, and diagnostic reports. HealthAI Engine creates a single patient-centric workflow that connects those documents to a persistent clinical record.

The central design principle is **strict patient isolation**:

```text
Patient → Unique Patient ID / MRN → Documents → Clinical Entities
                                      ↓
                         Timeline / Labs / Insurance / FHIR
```

Every patient has an independent longitudinal record. Documents and extracted clinical entities are associated with the correct patient instead of being mixed into a global dataset.

---

## 🚀 Core Capabilities

### 👤 Multi-Patient Registry

- Create new patients through the **Add Patient** workflow.
- Generate a unique Patient ID / MRN for each patient.
- Search patients by name or MRN.
- Open an individual patient chart.
- Maintain independent demographics, conditions, medications, allergies, encounters, observations, documents, insurance information, and FHIR resources.
- Resolve existing patients using identifiers and verified demographics to reduce duplicate records.

### 📄 Clinical Document Intelligence

Supports clinical document ingestion across common formats including:

- PDF
- PNG
- JPG / JPEG

The processing workflow includes:

1. Document ingestion and SHA-256 provenance hashing
2. Layout-aware PDF/image text extraction
3. Document classification
4. Structured clinical entity extraction
5. Clinical validation and safety checks
6. Terminology normalization
7. Patient association and persistence
8. Confidence/status handling
9. FHIR resource generation

### 🧬 Clinical Data Extraction

The platform can structure information such as:

- Prescriptions and medication instructions
- Laboratory observations and reference intervals
- Diagnoses and clinical conditions
- Allergies and adverse drug reactions
- Encounters and hospitalizations
- Procedures
- Immunizations
- Radiology/diagnostic reports
- Insurance coverage and claim evidence

### 📈 Longitudinal Laboratory Analytics

Patient-specific laboratory analysis provides:

- Latest recorded value
- Longitudinal mean
- Observed range
- Trend/trajectory
- Measurement history
- LOINC mapping
- Reference intervals
- Clinical status flags

Lab analytics are explicitly scoped to the selected patient.

### 🕒 Clinical Timeline

A chronological provenance view brings together patient-specific:

- Encounters
- Prescriptions
- Laboratory observations
- Procedures
- Imaging/diagnostic events
- Hospitalization and discharge information

### 🛡️ Clinical Review Queue

Documents can be routed for human review when confidence or validation criteria require additional inspection. The workflow supports a human-in-the-loop model rather than treating automated extraction as an unquestionable clinical decision.

### 💳 Insurance & Claims Evidence

Patient-specific insurance information includes coverage context, hospitalization evidence, diagnosis coding, and claim/billing justification.

### 🔄 HL7 FHIR R4 Interoperability

The platform generates FHIR R4 collection bundles with linked resources such as:

- `Patient`
- `Observation`
- `Condition`
- `Encounter`
- `MedicationRequest`
- `AllergyIntolerance`
- `Immunization`
- `DiagnosticReport`
- `Coverage`

FHIR resources reference the appropriate patient record and are designed for interoperability with downstream healthcare systems.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A[Clinical Documents\nPDF / PNG / JPG] --> B[Ingestion & SHA-256]
    B --> C[OCR / Layout Extraction]
    C --> D[Document Classification]
    D --> E[Structured Clinical Extraction]
    E --> F[Validation & Confidence]
    F --> G[LOINC / SNOMED / ICD-10]
    G --> H[Patient Identity Resolution]
    H --> I[(PostgreSQL)]
    I --> J[Patient Chart]
    I --> K[Clinical Timeline]
    I --> L[Lab Trends]
    I --> M[Insurance & Claims]
    I --> N[FHIR R4 Bundle]
    F --> O[Human Review Queue]
```

### Application layers

```text
┌──────────────────────────────────────────────────────────────┐
│                     React 18 + Vite                         │
│ Dashboard • Patients • Documents • Timeline • Labs • FHIR │
└──────────────────────────────┬───────────────────────────────┘
                               │ REST / JSON
┌──────────────────────────────▼───────────────────────────────┐
│                       FastAPI Backend                        │
│ Patient APIs • Document APIs • Review • Reports • FHIR     │
└───────────────┬──────────────────────────┬──────────────────┘
                │                          │
        ┌───────▼────────┐        ┌────────▼────────┐
        │ Clinical AI   │        │ FHIR R4 Engine  │
        │ OCR / Extract │        │ Resource Bundle │
        │ Validate / Map│        │ Generation      │
        └───────┬────────┘        └────────┬────────┘
                │                          │
                └──────────┬───────────────┘
                           ▼
                 ┌──────────────────┐
                 │ PostgreSQL /     │
                 │ SQLite           │
                 └──────────────────┘
```

---

## 🔐 Patient Identity & Data Isolation

Patient isolation is a core architectural requirement, not only a frontend convention.

```mermaid
flowchart TD
    D[Incoming Document] --> I[Extract MRN / Name / DOB]
    I --> M{Existing Patient?}
    M -->|MRN match| P[Resolve Existing Patient]
    M -->|Name + DOB match| P
    M -->|No verified match| N[Create New Patient + Unique MRN]
    P --> S[Persist Patient-Scoped Clinical Entities]
    N --> S
    S --> T[Patient Timeline / Labs / Insurance / FHIR]
```

All patient-dependent endpoints resolve the selected patient before returning clinical records. This prevents a patient such as `P001` from receiving laboratory observations, documents, or clinical history belonging to `P002` or `P003`.

The application also supports patient-specific routes such as:

```text
/patients/1
/timeline/1
/lab-trends/1
/insurance/1
/fhir-export/1
```

The Lab Trends workspace additionally provides a cohort-level patient selection screen when no patient ID is present.

---

## 🖥️ Main Application Areas

| Area | Purpose |
|---|---|
| **Dashboard** | System overview, ingestion status, active patients and recent documents |
| **Document Ingestion** | Upload and process clinical documents |
| **Document Registry** | Search, inspect and track processed documents and provenance |
| **Review Queue** | Human-in-the-loop verification of records requiring review |
| **Patient Registry** | Search, create and examine individual patient records |
| **Patient Chart** | Demographics, conditions, medications, allergies, history and baseline measurements |
| **Clinical Timeline** | Chronological patient-specific clinical events |
| **Lab Trends & Analytics** | Longitudinal LOINC-standardized laboratory analysis |
| **Insurance & Claims** | Coverage and clinical claim evidence |
| **FHIR R4 Export** | Interoperability bundle generation and inspection |

---

## 🧰 Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 18, Vite, JavaScript, Lucide React, CSS |
| Backend | Python 3.12+, FastAPI, Uvicorn |
| Validation | Pydantic 2.x |
| Persistence | SQLAlchemy 2.0, PostgreSQL 16, SQLite for local development |
| Document processing | PyMuPDF, Pillow, OpenCV |
| Analytics | Pandas, NumPy |
| Medical terminology | LOINC, SNOMED CT, ICD-10-CM |
| Interoperability | HL7 FHIR R4 |
| Testing | Pytest, pytest-asyncio, HTTPX |
| Deployment | Docker, Docker Compose, Render |

---

## 🔌 API Surface

Representative API capabilities include:

```text
GET  /api/health
GET  /api/patients
POST /api/patients
GET  /api/patients/{patient_id}/clinical-profile
GET  /api/patients/{patient_id}/timeline
GET  /api/patients/{patient_id}/lab-trends
GET  /api/patients/{patient_id}/fhir
GET  /api/insurance/patients/{patient_id}
POST /api/documents/upload
GET  /api/documents
GET  /api/review-queue
```

For the complete interactive API, use the deployed Swagger documentation linked above.

---

## 🧪 Verification

The latest project verification completed successfully with:

- **44 / 44 automated tests passing**
- **Frontend production build successful**
- **Production API/SPА route verification successful**
- **Multi-patient isolation verification successful**
- **Add Patient and unique MRN generation verified**
- **Patient-specific Lab Trends routes verified for P001, P002 and P003**
- **HL7 FHIR R4 bundle validation successful**
- **Live Render deployment health verified**

The repository's automated tests and verification scripts are included in the project for repeatable validation.

---

## 📁 Repository Structure

```text
health-ai-engine/
├── backend/
│   ├── ai/                  # Classification, extraction, confidence
│   ├── api/                 # FastAPI routes
│   ├── database/            # Models, CRUD, connection, seed data
│   ├── fhir/                # FHIR R4 resource/bundle generation
│   ├── schemas/             # Pydantic schemas
│   └── main.py              # Application entry point
├── frontend/
│   └── src/
│       ├── layouts/         # Application shell/navigation
│       ├── pages/           # Dashboard and clinical views
│       └── services/        # Frontend API integration
├── scripts/                 # Evaluation and production verification
├── tests/                   # Automated test suite
├── data/                    # Development/sample document data
├── docs/                    # Architecture and project documentation
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── requirements.txt
└── README.md
```

---

## ⚙️ Local Development

### 1. Clone

```bash
git clone https://github.com/dharavathshivaji5522/health-ai-engine.git
cd health-ai-engine
```

### 2. Backend environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment configuration

Copy `.env.example` to `.env` and configure the required application/database settings for your environment.

### 4. Run the application

Use the repository's Makefile/Docker configuration or start the FastAPI application according to the project documentation.

### 5. Run tests

```bash
pytest -q
```

### 6. Build the frontend

```bash
cd frontend
npm install
npm run build
```

---

## 🐳 Docker

The repository includes a multi-stage Docker build and deployment configuration.

```bash
docker compose up --build
```

The production architecture can serve the built React application alongside the FastAPI backend.

---

## ☁️ Deployment

The application is deployed on Render and includes deployment configuration in `render.yaml`.

**Production:** https://health-ai-engine.onrender.com

The deployed system exposes the React application and backend API through the production service, with database persistence configured for the deployment environment.

---

## 🎬 Recommended Demo Flow

For a project presentation, use this sequence:

```text
Dashboard
   ↓
Patient Registry
   ↓
Add Patient
   ↓
Create / Select Patient
   ↓
Patient Chart
   ↓
Upload Clinical Document
   ↓
Document Registry / Review
   ↓
Clinical Timeline
   ↓
Lab Trends & Analytics
   ↓
Insurance & Claims
   ↓
FHIR R4 Export
```

This demonstrates the complete journey from an unstructured clinical document to a patient-specific, interoperable clinical record.

---

## 📌 Project Highlights

- Full-stack healthcare application built with **React + FastAPI + SQLAlchemy + PostgreSQL**
- Multi-patient architecture with **unique patient IDs/MRNs and patient-scoped clinical history**
- Clinical document ingestion with provenance tracking
- Structured clinical extraction and validation
- LOINC/SNOMED/ICD-10 normalization
- Longitudinal laboratory analytics using Pandas/NumPy
- Human-in-the-loop clinical review workflow
- Patient-specific insurance and claims evidence
- HL7 FHIR R4 interoperability
- Automated test and production verification suite
- Containerized deployment with Render

---

## ⚠️ Data & Safety Notice

This repository and its deployed demonstration are intended for **software demonstration, research, and portfolio use with synthetic/sample data**. Do not upload real patient PHI or other sensitive healthcare information unless the deployment has been independently secured, authorized, and configured to meet all applicable privacy, security, regulatory, and organizational requirements.

HealthAI Engine is a software platform and does not replace clinical judgment or constitute medical advice.

---

## 📄 License

MIT License.

---

## 👨‍💻 Project

**HealthAI Engine — Multi-Patient Clinical Document Intelligence & HL7 FHIR R4 Platform**

**GitHub:** https://github.com/dharavathshivaji5522/health-ai-engine  
**Live Demo:** https://health-ai-engine.onrender.com
