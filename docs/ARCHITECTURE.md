# HealthAI Engine Architecture & System Design

## 1. Architectural Principles

The AI-Powered Healthcare Document Intelligence & Patient Data Structuring Engine is designed around six foundational clinical safety and engineering tenets:

1. **Source Preservation & Immutability**:
   Raw documents (PDF, scans, images), preprocessed binaries, OCR bounding boxes, and raw AI extraction responses are stored immutably. Every clinical entity maintains a `source_page` and document ID linking directly back to physical evidence.
2. **Deterministic-First AI Constraints**:
   LLMs are restricted to structured extraction into strict Pydantic JSON schemas with zero temperature. Models are strictly prohibited from diagnosing, recommending clinical treatments, or guessing unstated values.
3. **Multi-Factor Confidence Engine**:
   Confidence is calculated through a calibrated multi-factor formula combining AI confidence, OCR character quality, rule-based clinical validation, and ontology mapping accuracy:
   $$\text{Overall Confidence} = 0.35 \times \text{Extraction} + 0.25 \times \text{OCR} + 0.20 \times \text{Rules} + 0.20 \times \text{Terminology}$$
4. **Human-in-the-Loop Clinical Verification**:
   Split-screen review interface allows clinicians to inspect original PDFs alongside structured fields with one-click Edit, Approve, or Reject workflows logged to tamper-evident audit trails.
5. **Healthcare Interoperability (HL7 FHIR R4)**:
   Structured, verified clinical data transforms into HL7 FHIR R4 JSON Bundles (`Patient`, `Encounter`, `MedicationRequest`, `Observation`, `DiagnosticReport`, `Coverage`).
6. **Longitudinal Patient Structuring**:
   Extracts and correlates data across multiple encounters into a unified chronological timeline, longitudinal lab analyte trends (analyzed with Pandas/NumPy), and insurance claims packages.

---

## 2. Processing Pipeline State Machine

```
[UPLOADED] ──> [OCR_COMPLETED] ──> [CLASSIFIED] ──> [EXTRACTED] ──> [VALIDATED]
                                                                        │
                 ┌──────────────────────────────────────────────────────┴──────────────┐
                 ▼                                                                     ▼
     [REVIEW_REQUIRED] (if Conf < 0.90 or Flags)                          [AUTO_VERIFIED] (if Conf >= 0.90)
                 │                                                                     │
                 ▼ (Clinician Edit / Approve)                                          │
             [VERIFIED] ◄──────────────────────────────────────────────────────────────┘
                 │
                 ▼
            [NORMALIZED] (LOINC / SNOMED CT / ICD-10)
                 │
                 ▼
            [FHIR_READY]
                 │
                 ▼
             [STORED] (Patient Timeline / Lab Trends / Insurance Linked)
```

---

## 3. Technology Stack

- **Backend**: Python 3.12+, FastAPI, Pydantic 2.x, SQLAlchemy 2.0, PostgreSQL / SQLite.
- **Document Preprocessing & OCR**: PyMuPDF (`pymupdf`), Pillow, OpenCV, Azure AI Document Intelligence (with pluggable `DocumentOCRProvider` interface).
- **AI Extraction Engine**: Azure OpenAI / OpenAI GPT-4o with JSON Schema enforcement & local high-fidelity deterministic provider.
- **Terminology & Ontologies**: LOINC, SNOMED CT, ICD-10-CM.
- **Analytics**: Pandas, NumPy.
- **Frontend**: React 18, Vite, Axios, React Router, Custom CSS Design System.
- **Testing**: Pytest, Pytest-Asyncio.
- **Containerization**: Docker, Docker Compose.
