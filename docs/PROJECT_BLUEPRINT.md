# AI-Powered Healthcare Document Intelligence & Patient Data Structuring Engine
## Project Blueprint & Authoritative Specification

### 1. Executive Summary & Objective
The Healthcare Document Intelligence Engine is an enterprise-grade, privacy-first, clinical document parsing and patient structuring platform. It ingests unstructured healthcare documents (PDFs, scans, photos of prescriptions, laboratory reports, discharge summaries, radiology/pathology notes), processes them through computer vision preprocessing and OCR, executes document classification and AI-powered structured data extraction, subjects the data to clinical validation and multi-factor confidence scoring, normalizes clinical terms to standard medical ontologies (LOINC, SNOMED CT, ICD-10), deterministically matches patient identities and clinical encounters, converts validated data into HL7 FHIR R4 compliant bundles, and surfaces complete patient longitudinal timelines, lab trend analytics, insurance claims evidence, and a human-in-the-loop review interface.

---

### 2. Architectural Principles & Safety Guardrails
1. **Source Preservation & Provenance**: Raw documents, preprocessed images, raw OCR outputs with bounding boxes/page indexes, and raw AI extraction outputs are immutably persisted. Source page numbers and field coordinates trace every structured datapoint back to the exact physical page.
2. **Deterministic & Safe AI**: The extraction layer uses strict Pydantic schemas with structured output guarantees. AI models are strictly prohibited from diagnosing, recommending treatments, hallucinating unstated values, or making final identity matching decisions.
3. **Multi-Factor Confidence Scoring**:
   $$\text{Overall Confidence} = 0.35 \times C_{\text{extraction}} + 0.25 \times C_{\text{OCR}} + 0.20 \times C_{\text{rules}} + 0.20 \times C_{\text{terminology}}$$
   - $\ge 0.90$: Auto-accept candidate
   - $0.70 - 0.89$: Review recommended
   - $< 0.70$: Mandatory human review
4. **Human-in-the-Loop Review**: Split-screen clinical review interface allowing clinicians to view the original document, OCR layout, extracted fields, confidence scores, and validation warnings with one-click Edit, Approve, or Reject workflows recorded in tamper-evident audit logs.
5. **Standardized Interoperability**: Validated structured clinical data exports to HL7 FHIR R4 (`Patient`, `Encounter`, `Observation`, `DiagnosticReport`, `MedicationRequest`, `Coverage`, `Claim`).

---

### 3. Core Technology Stack
- **Backend**: Python 3.12+ (tested on Python 3.14), FastAPI, Pydantic 2.x, SQLAlchemy 2.0, PostgreSQL (with SQLite zero-config development fallback).
- **Document Processing & OCR**: PyMuPDF (`fitz`), Pillow, OpenCV, Azure AI Document Intelligence SDK (with pluggable `DocumentOCRProvider` interface and built-in high-fidelity local extractor for offline/testing development).
- **AI Structured Extraction**: Azure OpenAI / Microsoft Foundry with JSON Schema constraints (with pluggable `AIExtractorProvider` and deterministic offline mock provider for automated unit/integration testing).
- **Clinical Terminology**: LOINC, SNOMED CT, ICD-10 synonym matching tables and normalization engine.
- **Analytics**: Pandas, NumPy, Plotly JSON data structures for longitudinal trends.
- **Frontend**: React 18 / Vite, Axios, React Router, modern custom CSS design system with healthcare data dashboarding and split-screen document review.
- **Testing & DevOps**: Pytest, Pytest-Asyncio, Docker, Docker Compose.

---

### 4. Document Types Supported
- **Prescription**: Patient details, Prescriber details, Encounter date, Medications (name, dosage, form, frequency, duration, instructions, refills).
- **Laboratory Report**: Test name, specimen date/time, collection method, panel name, laboratory observations (test code, test name, result value, units, reference range, abnormal flag, interpretation).
- **Radiology / Pathology Report**: Modality, study date, body site, clinical history, findings, impression, radiologist/pathologist signature.
- **Discharge Summary**: Admission date, discharge date, admission diagnosis, discharge diagnosis, hospital course, discharge medications, follow-up plan.
- **Other**: Generic clinical records flagged for human categorization.

---

### 5. Document Processing State Machine
```
[UPLOADED] ──> [CLASSIFIED] ──> [OCR_COMPLETED] ──> [EXTRACTED] ──> [VALIDATED]
                                                                        │
                 ┌──────────────────────────────────────────────────────┴──────────────┐
                 ▼                                                                     ▼
     [REVIEW_REQUIRED] (if Conf < 0.90 or Flags)                          [AUTO_VERIFIED] (if Conf >= 0.90)
                 │                                                                     │
                 ▼ (Human Clinician Edit/Approve)                                      │
             [VERIFIED] ◄──────────────────────────────────────────────────────────────┘
                 │
                 ▼
            [NORMALIZED] (LOINC / SNOMED / ICD)
                 │
                 ▼
            [FHIR_READY]
                 │
                 ▼
             [STORED] (Patient Record / Encounter / Timeline / Insurance Linked)
```

---

### 6. Synthetic Patient Story (P001)
The system provides out-of-the-box seed data and sample documents telling the coherent clinical journey of synthetic patient **P001 (Eleanor Vance, DOB: 1978-04-12, MRN: P001-EV78)**:
1. **Encounter 1 (Consultation / Prescription)**: Outpatient visit for Type 2 Diabetes and Hypertension; prescribed Metformin 500mg and Lisinopril 10mg.
2. **Encounter 2 (Diagnostic Lab Panel)**: Comprehensive Metabolic Panel & Complete Blood Count tracking Fasting Glucose, HbA1c, Hemoglobin, and White Blood Cell Count over multiple visits.
3. **Encounter 3 (Inpatient Discharge)**: Brief observation admission for hypertensive urgency, resolved with medication adjustment and discharge instructions.
4. **Longitudinal Intelligence**: Generates FHIR bundle, chronological timeline, lab trend charts (Hb, WBC, Glucose), and insurance claims summary linking all original source documents.
