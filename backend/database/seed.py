import os
import hashlib
import uuid
from datetime import datetime, date, timedelta, UTC
import pymupdf

from backend.database.connection import SyncSessionLocal, Base, sync_engine
from backend.database.models import (
    Patient,
    Document,
    OCRResult,
    AIExtraction,
    ValidationResult,
    Encounter,
    Medication,
    Observation,
    DiagnosticReport,
    Condition,
    Procedure,
    Insurance,
    Claim,
    AuditLog,
    DocumentType,
    ProcessingStatus,
    ReviewStatus,
    EncounterType,
)
from backend.config import settings


def generate_sample_pdf(filepath: str, title: str, sections: list) -> str:
    """Generates a clean clinical PDF document for testing and returns its SHA256 hash."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)  # A4 size in points

    # Header
    page.insert_text((50, 50), "METROPOLITAN GENERAL HOSPITAL & CLINICS", fontsize=14, fontname="helv", color=(0.1, 0.2, 0.5))
    page.insert_text((50, 70), "Department of Clinical Services | Electronic Health Record Record", fontsize=9, fontname="helv", color=(0.4, 0.4, 0.4))
    page.draw_line((50, 80), (545, 80), color=(0.1, 0.2, 0.5), width=1.5)

    # Document Title
    page.insert_text((50, 110), title, fontsize=16, fontname="helv", color=(0, 0, 0))

    y = 140
    for heading, content in sections:
        page.insert_text((50, y), heading.upper(), fontsize=11, fontname="helv", color=(0.1, 0.2, 0.5))
        y += 18
        for line in content:
            page.insert_text((60, y), line, fontsize=10, fontname="helv", color=(0.1, 0.1, 0.1))
            y += 15
        y += 10

    # Footer
    page.draw_line((50, 780), (545, 780), color=(0.8, 0.8, 0.8), width=0.8)
    page.insert_text((50, 795), f"Confidential Medical Record - Patient: Eleanor Vance (MRN: P001-EV78) | Generated: {datetime.now(UTC).strftime('%Y-%m-%d')}", fontsize=8, color=(0.5, 0.5, 0.5))

    doc.save(filepath)
    doc.close()

    with open(filepath, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def seed_database():
    """Seeds the database with Synthetic Patient P001 and connected clinical records."""
    Base.metadata.create_all(bind=sync_engine)
    session = SyncSessionLocal()

    try:
        # Check if P001 already exists
        existing_patient = session.query(Patient).filter_by(patient_id="P001-EV78").first()
        if existing_patient:
            print("Patient P001-EV78 already seeded in database.")
            return existing_patient.id

        print("Seeding Synthetic Patient P001 (Eleanor Vance)...")

        # 1. Create Patient P001
        patient = Patient(
            patient_id="P001-EV78",
            first_name="Eleanor",
            last_name="Vance",
            date_of_birth=date(1978, 4, 12),
            gender="female",
            contact_phone="+1 (555) 234-8910",
            contact_email="eleanor.vance@example-health.org",
            address="742 Evergreen Terrace, Springfield, IL 62704",
            created_at=datetime(2025, 10, 1, 9, 0, 0),
        )
        session.add(patient)
        session.flush()

        # 2. Insurance Policy
        insurance = Insurance(
            patient_id=patient.id,
            payer_name="BlueCross BlueShield Comprehensive Health",
            policy_number="BCBS-994821",
            group_number="GRP-7822",
            coverage_type="Preferred Provider Organization (PPO)",
            valid_from=date(2025, 1, 1),
            valid_to=date(2026, 12, 31),
            status="active",
        )
        session.add(insurance)
        session.flush()

        # 3. Create Sample Physical PDF Documents
        os.makedirs(settings.SYNTHETIC_DATA_DIR, exist_ok=True)
        os.makedirs(settings.RAW_DATA_DIR, exist_ok=True)

        rx_pdf_path = os.path.join(settings.RAW_DATA_DIR, "prescription_p001.pdf")
        rx_hash = generate_sample_pdf(
            rx_pdf_path,
            "OUTPATIENT PRESCRIPTION & CLINICAL ORDER",
            [
                ("Patient Information", [
                    "Name: Eleanor Vance",
                    "DOB: 1978-04-12 (Age: 47) | Gender: Female",
                    "MRN: P001-EV78 | Encounter Date: 2025-10-14",
                    "Prescribing Physician: Dr. Marcus Brody, MD (License #ME-883921)",
                ]),
                ("Prescribed Medications", [
                    "1. Metformin Hydrochloride 500 mg Tablet",
                    "   Sig: Take 1 tablet orally twice daily with meals (BID)",
                    "   Duration: 90 days | Quantity: 180 tablets | Refills: 3",
                    "2. Lisinopril 10 mg Oral Tablet",
                    "   Sig: Take 1 tablet orally once daily in the morning (QD)",
                    "   Duration: 90 days | Quantity: 90 tablets | Refills: 3",
                ]),
                ("Clinical Notes & Indications", [
                    "Indications: Type 2 Diabetes Mellitus without complications (E11.9)",
                    "Essential Hypertension (I10)",
                    "Next follow-up appointment in 3 months with fasting metabolic panel.",
                ]),
            ],
        )

        lab_pdf_path = os.path.join(settings.RAW_DATA_DIR, "lab_report_p001.pdf")
        lab_hash = generate_sample_pdf(
            lab_pdf_path,
            "DIAGNOSTIC LABORATORY EXAMINATION REPORT",
            [
                ("Patient Demographics & Specimen Details", [
                    "Patient: Eleanor Vance | MRN: P001-EV78",
                    "DOB: 1978-04-12 | Sex: F",
                    "Collection Date/Time: 2025-11-02 08:30 AM",
                    "Reporting Facility: Metro Core Diagnostic Laboratory",
                ]),
                ("Complete Blood Count (CBC) Panel", [
                    "Hemoglobin (LOINC 718-7): 13.4 g/dL [Reference: 12.0 - 15.5 g/dL] (Normal)",
                    "White Blood Cell Count (LOINC 6690-2): 6.8 x10^3/uL [Reference: 4.5 - 11.0 x10^3/uL] (Normal)",
                    "Platelet Count (LOINC 777-3): 245 x10^3/uL [Reference: 150 - 450 x10^3/uL] (Normal)",
                ]),
                ("Comprehensive Metabolic Panel (CMP)", [
                    "Fasting Blood Glucose (LOINC 1558-6): 142 mg/dL [Reference: 70 - 99 mg/dL] (HIGH)",
                    "Hemoglobin A1c (LOINC 4548-4): 7.2 % [Reference: 4.0 - 5.6 %] (HIGH)",
                    "Serum Creatinine (LOINC 2160-0): 0.9 mg/dL [Reference: 0.5 - 1.1 mg/dL] (Normal)",
                    "Blood Urea Nitrogen (BUN): 16 mg/dL [Reference: 7 - 20 mg/dL] (Normal)",
                ]),
            ],
        )

        disch_pdf_path = os.path.join(settings.RAW_DATA_DIR, "discharge_summary_p001.pdf")
        disch_hash = generate_sample_pdf(
            disch_pdf_path,
            "HOSPITAL DISCHARGE SUMMARY & CLINICAL COURSE",
            [
                ("Hospitalization Summary", [
                    "Patient: Eleanor Vance | MRN: P001-EV78",
                    "Admission Date: 2025-12-10 14:15 | Discharge Date: 2025-12-12 11:00",
                    "Attending Physician: Dr. Sarah Jenkins, MD",
                    "Service: General Internal Medicine Observation Unit",
                ]),
                ("Diagnoses", [
                    "Primary Discharge Diagnosis: Hypertensive Urgency, Resolved (ICD-10 I10)",
                    "Secondary Diagnoses: Type 2 Diabetes Mellitus, Fair Control (ICD-10 E11.9)",
                ]),
                ("Hospital Course & Procedures", [
                    "Patient admitted via Urgent Care with BP 184/108 mmHg and occipital headache.",
                    "No acute end-organ damage identified. 12-Lead ECG performed (Normal Sinus Rhythm).",
                    "Blood pressure titrated with oral Labetalol; Lisinopril optimized.",
                    "Discharged in stable condition with ambulatory BP 128/82 mmHg.",
                ]),
                ("Discharge Medications & Follow-up", [
                    "1. Lisinopril 20 mg PO daily (Increased dose)",
                    "2. Metformin 500 mg PO BID with meals",
                    "Follow-up with Primary Care Provider in 1 week.",
                ]),
            ],
        )

        # 4. Create Document Records
        doc_rx = Document(
            id=str(uuid.uuid4()),
            filename="prescription_p001.pdf",
            file_path=rx_pdf_path,
            mime_type="application/pdf",
            file_size_bytes=os.path.getsize(rx_pdf_path),
            sha256_hash=rx_hash,
            document_type=DocumentType.PRESCRIPTION,
            processing_status=ProcessingStatus.STORED,
            patient_id=patient.id,
            uploaded_at=datetime(2025, 10, 14, 10, 30, 0),
            processed_at=datetime(2025, 10, 14, 10, 32, 0),
        )
        session.add(doc_rx)

        doc_lab = Document(
            id=str(uuid.uuid4()),
            filename="lab_report_p001.pdf",
            file_path=lab_pdf_path,
            mime_type="application/pdf",
            file_size_bytes=os.path.getsize(lab_pdf_path),
            sha256_hash=lab_hash,
            document_type=DocumentType.LABORATORY_REPORT,
            processing_status=ProcessingStatus.STORED,
            patient_id=patient.id,
            uploaded_at=datetime(2025, 11, 2, 14, 0, 0),
            processed_at=datetime(2025, 11, 2, 14, 2, 0),
        )
        session.add(doc_lab)

        doc_disch = Document(
            id=str(uuid.uuid4()),
            filename="discharge_summary_p001.pdf",
            file_path=disch_pdf_path,
            mime_type="application/pdf",
            file_size_bytes=os.path.getsize(disch_pdf_path),
            sha256_hash=disch_hash,
            document_type=DocumentType.DISCHARGE_SUMMARY,
            processing_status=ProcessingStatus.STORED,
            patient_id=patient.id,
            uploaded_at=datetime(2025, 12, 12, 16, 0, 0),
            processed_at=datetime(2025, 12, 12, 16, 3, 0),
        )
        session.add(doc_disch)

        # Seed sample demo document with standard UUID
        demo_id = "f25f2bd3-06c8-4bc1-b8e8-5f090c1784ab"
        demo_path = os.path.join(settings.RAW_DATA_DIR, f"{demo_id}_medical demo.jpg")
        if not os.path.exists(demo_path):
            with open(demo_path, "wb") as f_demo:
                f_demo.write(b"SAMPLE DEMO IMAGE DATA")
        doc_demo = Document(
            id=demo_id,
            filename="medical demo.jpg",
            file_path=demo_path,
            mime_type="image/jpeg",
            file_size_bytes=os.path.getsize(demo_path),
            sha256_hash=hashlib.sha256(open(demo_path, "rb").read()).hexdigest(),
            document_type=DocumentType.PRESCRIPTION,
            processing_status=ProcessingStatus.VERIFIED,
            patient_id=patient.id,
            uploaded_at=datetime(2025, 12, 15, 10, 0, 0),
            processed_at=datetime(2025, 12, 15, 10, 2, 0),
        )
        session.add(doc_demo)
        session.flush()

        # 5. Encounters
        enc_consult = Encounter(
            patient_id=patient.id,
            document_id=doc_rx.id,
            encounter_type=EncounterType.CONSULTATION,
            encounter_date=datetime(2025, 10, 14, 10, 0, 0),
            facility_name="Metro Primary Care Clinic",
            provider_name="Dr. Marcus Brody, MD",
            reason_for_visit="Routine chronic disease management for T2D and Hypertension",
            status="finished",
        )
        session.add(enc_consult)

        enc_lab = Encounter(
            patient_id=patient.id,
            document_id=doc_lab.id,
            encounter_type=EncounterType.LAB_VISIT,
            encounter_date=datetime(2025, 11, 2, 8, 30, 0),
            facility_name="Metro Core Diagnostic Laboratory",
            provider_name="Dr. Alan Walker, Pathologist",
            reason_for_visit="Fasting CBC and Comprehensive Metabolic Panel",
            status="finished",
        )
        session.add(enc_lab)

        enc_hosp = Encounter(
            patient_id=patient.id,
            document_id=doc_disch.id,
            encounter_type=EncounterType.HOSPITALIZATION,
            encounter_date=datetime(2025, 12, 10, 14, 15, 0),
            facility_name="Metropolitan General Hospital",
            provider_name="Dr. Sarah Jenkins, MD",
            reason_for_visit="Hypertensive urgency evaluation and blood pressure stabilization",
            status="finished",
        )
        session.add(enc_hosp)
        session.flush()

        # 6. Medications
        med1 = Medication(
            patient_id=patient.id,
            encounter_id=enc_consult.id,
            document_id=doc_rx.id,
            drug_name="Metformin Hydrochloride",
            dosage="500 mg",
            form="oral tablet",
            frequency="Twice daily with meals (BID)",
            duration="90 days",
            instructions="Take 1 tablet orally twice daily with meals.",
            rxnorm_code="860975",
            prescribed_date=datetime(2025, 10, 14),
            status="active",
        )
        med2 = Medication(
            patient_id=patient.id,
            encounter_id=enc_consult.id,
            document_id=doc_rx.id,
            drug_name="Lisinopril",
            dosage="10 mg",
            form="oral tablet",
            frequency="Once daily in the morning (QD)",
            duration="90 days",
            instructions="Take 1 tablet orally each morning.",
            rxnorm_code="314076",
            prescribed_date=datetime(2025, 10, 14),
            status="active",
        )
        session.add_all([med1, med2])

        # 7. Observations (Longitudinal lab series for trend analysis)
        obs_data = [
            # Panel 1: Nov 2, 2025
            ("Hemoglobin", "Hemoglobin", "718-7", "13.4", 13.4, "g/dL", "12.0 - 15.5", "Normal", datetime(2025, 11, 2, 8, 30)),
            ("White Blood Cell Count", "White blood cell count", "6690-2", "6.8", 6.8, "10*3/uL", "4.5 - 11.0", "Normal", datetime(2025, 11, 2, 8, 30)),
            ("Platelet Count", "Platelet count", "777-3", "245", 245.0, "10*3/uL", "150 - 450", "Normal", datetime(2025, 11, 2, 8, 30)),
            ("Fasting Blood Glucose", "Glucose", "1558-6", "142", 142.0, "mg/dL", "70 - 99", "High", datetime(2025, 11, 2, 8, 30)),
            ("Hemoglobin A1c", "Hemoglobin A1c", "4548-4", "7.2", 7.2, "%", "4.0 - 5.6", "High", datetime(2025, 11, 2, 8, 30)),
            ("Serum Creatinine", "Creatinine", "2160-0", "0.9", 0.9, "mg/dL", "0.5 - 1.1", "Normal", datetime(2025, 11, 2, 8, 30)),

            # Panel 2: Inpatient Dec 10, 2025
            ("Hemoglobin", "Hemoglobin", "718-7", "13.1", 13.1, "g/dL", "12.0 - 15.5", "Normal", datetime(2025, 12, 10, 15, 0)),
            ("White Blood Cell Count", "White blood cell count", "6690-2", "7.4", 7.4, "10*3/uL", "4.5 - 11.0", "Normal", datetime(2025, 12, 10, 15, 0)),
            ("Fasting Blood Glucose", "Glucose", "1558-6", "135", 135.0, "mg/dL", "70 - 99", "High", datetime(2025, 12, 10, 15, 0)),

            # Panel 3: Follow-up Jan 15, 2026 (Demonstrating therapeutic improvement)
            ("Hemoglobin", "Hemoglobin", "718-7", "13.6", 13.6, "g/dL", "12.0 - 15.5", "Normal", datetime(2026, 1, 15, 9, 0)),
            ("White Blood Cell Count", "White blood cell count", "6690-2", "6.5", 6.5, "10*3/uL", "4.5 - 11.0", "Normal", datetime(2026, 1, 15, 9, 0)),
            ("Fasting Blood Glucose", "Glucose", "1558-6", "118", 118.0, "mg/dL", "70 - 99", "High", datetime(2026, 1, 15, 9, 0)),
            ("Hemoglobin A1c", "Hemoglobin A1c", "4548-4", "6.8", 6.8, "%", "4.0 - 5.6", "High", datetime(2026, 1, 15, 9, 0)),
        ]

        for name, norm_name, loinc, res_val, num_val, unit, ref_range, flag, obs_dt in obs_data:
            obs = Observation(
                patient_id=patient.id,
                encounter_id=enc_lab.id,
                document_id=doc_lab.id,
                test_name=name,
                normalized_test_name=norm_name,
                loinc_code=loinc,
                result_value=res_val,
                numeric_value=num_val,
                units=unit,
                reference_range=ref_range,
                abnormal_flag=flag,
                observation_date=obs_dt,
            )
            session.add(obs)

        # 8. Conditions
        c1 = Condition(
            patient_id=patient.id,
            encounter_id=enc_consult.id,
            document_id=doc_rx.id,
            condition_name="Type 2 Diabetes Mellitus",
            snomed_code="44054006",
            icd10_code="E11.9",
            clinical_status="active",
            onset_date=date(2022, 5, 10),
        )
        c2 = Condition(
            patient_id=patient.id,
            encounter_id=enc_hosp.id,
            document_id=doc_disch.id,
            condition_name="Essential (Primary) Hypertension",
            snomed_code="59621000",
            icd10_code="I10",
            clinical_status="active",
            onset_date=date(2023, 8, 19),
        )
        session.add_all([c1, c2])

        # 9. Procedures
        proc = Procedure(
            patient_id=patient.id,
            encounter_id=enc_hosp.id,
            document_id=doc_disch.id,
            procedure_name="12-Lead Electrocardiogram (ECG)",
            snomed_code="268400002",
            procedure_date=datetime(2025, 12, 10, 15, 30, 0),
            outcome="Normal Sinus Rhythm without acute ST-segment changes",
            notes="Performed in emergency observation unit during hypertensive crisis workup.",
        )
        session.add(proc)

        # 10. Claim
        claim = Claim(
            patient_id=patient.id,
            encounter_id=enc_hosp.id,
            insurance_id=insurance.id,
            claim_number="CLM-2025-88419",
            total_amount=3850.00,
            currency="USD",
            service_date=date(2025, 12, 10),
            claim_data={
                "hospital_stay_days": 2,
                "room_and_board": 2200.00,
                "diagnostic_tests": 850.00,
                "pharmacy_charges": 400.00,
                "physician_services": 400.00,
                "supporting_documents": [doc_disch.id, doc_lab.id],
            },
            status="approved",
        )
        session.add(claim)

        # 11. Audit Log
        audit = AuditLog(
            entity_type="patient",
            entity_id=str(patient.id),
            action="seed_synthetic_p001",
            actor="system_seeder",
            details={"patient_id": patient.patient_id, "documents_seeded": 3, "encounters": 3},
            timestamp=datetime.now(UTC),
        )
        session.add(audit)

        session.commit()
        print(f"Successfully seeded Synthetic Patient P001 (ID: {patient.id}, MRN: {patient.patient_id}) with complete clinical dataset!")
        return patient.id

    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
