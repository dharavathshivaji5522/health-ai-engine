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


def generate_sample_pdf(filepath: str, title: str, sections: list, footer_text: str = None) -> str:
    """Generates a clean clinical PDF document for testing and returns its SHA256 hash."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)  # A4 size in points

    # Header
    page.insert_text((50, 50), "METROPOLITAN GENERAL HOSPITAL & CLINICAL NETWORK", fontsize=14, fontname="helv", color=(0.1, 0.2, 0.5))
    page.insert_text((50, 70), "Department of Clinical Intelligence & Electronic Health Records", fontsize=9, fontname="helv", color=(0.4, 0.4, 0.4))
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
    footer = footer_text or f"Confidential Medical Record - HealthAI Platform | Generated: {datetime.now(UTC).strftime('%Y-%m-%d')}"
    page.insert_text((50, 795), footer, fontsize=8, color=(0.5, 0.5, 0.5))

    doc.save(filepath)
    doc.close()

    with open(filepath, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def seed_patient_p001(session) -> int:
    """Seeds or backfills Primary Synthetic Demonstration Patient P001 (Eleanor Vance)."""
    patient = session.query(Patient).filter_by(patient_id="P001-EV78").first()
    if patient:
        # Backfill rich clinical attributes if missing or empty on existing patient
        if not patient.allergies or len(patient.allergies) == 0:
            patient.blood_group = "A+"
            patient.preferred_language = "English"
            patient.allergies = [
                {"substance": "Penicillin", "reaction": "Anaphylaxis / Generalized Urticaria", "severity": "severe", "verification_status": "confirmed", "type": "allergy"},
                {"substance": "Sulfonamide Antibiotics", "reaction": "Maculopapular Rash", "severity": "moderate", "verification_status": "confirmed", "type": "allergy"},
            ]
            patient.past_medical_history = [
                {"condition": "Gestational Diabetes Mellitus", "diagnosed_year": 2010, "status": "resolved", "notes": "Diet-controlled during singleton pregnancy; resolved postpartum"},
                {"condition": "Laparoscopic Appendectomy", "diagnosed_year": 1998, "status": "resolved", "notes": "Uncomplicated surgical appendectomy"},
            ]
            patient.immunizations = [
                {"vaccine_name": "Influenza, seasonal, injectable", "cvx_code": "141", "administered_date": "2025-10-12", "lot_number": "FL-99281", "status": "completed"},
                {"vaccine_name": "COVID-19 mRNA (Bivalent Booster)", "cvx_code": "229", "administered_date": "2025-09-18", "lot_number": "CV-44810", "status": "completed"},
                {"vaccine_name": "Tdap (Tetanus, Diphtheria, Pertussis)", "cvx_code": "115", "administered_date": "2022-04-10", "lot_number": "TD-11048", "status": "completed"},
            ]
            patient.family_history = [
                {"relationship": "Father", "condition": "Type 2 Diabetes Mellitus", "onset_age": 52, "status": "deceased (age 78)"},
                {"relationship": "Mother", "condition": "Essential Hypertension & Osteoarthritis", "onset_age": 58, "status": "living"},
                {"relationship": "Maternal Grandfather", "condition": "Coronary Artery Disease", "onset_age": 64, "status": "deceased (age 71)"},
            ]
            patient.social_history = {
                "smoking_status": "Former Smoker (0.5 pack/day for 6 years, Quit 2018)",
                "alcohol_use": "Occasional / Social (1-2 drinks/week)",
                "exercise": "Moderate Walking (30 min 3x/week)",
                "occupation": "Administrative Operations Lead",
            }
            patient.critical_alerts = [
                "Severe Penicillin Allergy - High Risk Anaphylaxis",
                "Fall Risk Precaution during hypertensive episodes",
            ]
            patient.emergency_contact_name = "Robert Vance"
            patient.emergency_contact_relationship = "Spouse"
            patient.emergency_contact_phone = "+1 (555) 234-5679"
            patient.primary_physician = "Dr. Marcus Brody, MD"
            patient.care_facility = "Metropolitan General Hospital & Clinics"
            patient.next_followup_date = "2026-11-15 - Comprehensive Metabolic & Diabetes Review"
            patient.vital_signs_summary = {
                "blood_pressure": "128/82 mmHg",
                "heart_rate": "72 bpm",
                "temperature": "98.6 °F (37.0 °C)",
                "respiratory_rate": "16 breaths/min",
                "height": "168 cm (5 ft 6 in)",
                "weight": "74.5 kg (164.2 lbs)",
                "bmi": "26.4 kg/m² (Overweight)",
                "oxygen_saturation": "98% on room air",
                "fasting_glucose": "142 mg/dL",
                "hba1c": "7.2%",
                "last_recorded": "2025-12-12",
            }
            session.commit()
        return patient.id

    if not patient:
        print("Seeding Synthetic Patient P001 (Eleanor Vance)...")
        patient = Patient(
            patient_id="P001-EV78",
            first_name="Eleanor",
            last_name="Vance",
            date_of_birth=date(1978, 4, 12),
            gender="female",
            contact_phone="+1 (555) 234-8910",
            contact_email="eleanor.vance@example-health.org",
            address="742 Evergreen Terrace, Springfield, IL 62704",
            blood_group="A+",
            preferred_language="English",
            allergies=[
                {"substance": "Penicillin", "reaction": "Anaphylaxis / Generalized Urticaria", "severity": "severe", "verification_status": "confirmed", "type": "allergy"},
                {"substance": "Sulfonamide Antibiotics", "reaction": "Maculopapular Rash", "severity": "moderate", "verification_status": "confirmed", "type": "allergy"},
            ],
            past_medical_history=[
                {"condition": "Gestational Diabetes Mellitus", "diagnosed_year": 2010, "status": "resolved", "notes": "Diet-controlled during singleton pregnancy; resolved postpartum"},
                {"condition": "Laparoscopic Appendectomy", "diagnosed_year": 1998, "status": "resolved", "notes": "Uncomplicated surgical appendectomy"},
            ],
            immunizations=[
                {"vaccine_name": "Influenza, seasonal, injectable", "cvx_code": "141", "administered_date": "2025-10-12", "lot_number": "FL-99281", "status": "completed"},
                {"vaccine_name": "COVID-19 mRNA (Bivalent Booster)", "cvx_code": "229", "administered_date": "2025-09-18", "lot_number": "CV-44810", "status": "completed"},
                {"vaccine_name": "Tdap (Tetanus, Diphtheria, Pertussis)", "cvx_code": "115", "administered_date": "2022-04-10", "lot_number": "TD-11048", "status": "completed"},
            ],
            family_history=[
                {"relationship": "Father", "condition": "Type 2 Diabetes Mellitus", "onset_age": 52, "status": "deceased (age 78)"},
                {"relationship": "Mother", "condition": "Essential Hypertension & Osteoarthritis", "onset_age": 58, "status": "living"},
                {"relationship": "Maternal Grandfather", "condition": "Coronary Artery Disease", "onset_age": 64, "status": "deceased (age 71)"},
            ],
            social_history={
                "smoking_status": "Former Smoker (0.5 pack/day for 6 years, Quit 2018)",
                "alcohol_use": "Occasional / Social (1-2 drinks/week)",
                "exercise": "Moderate Walking (30 min 3x/week)",
                "occupation": "Administrative Operations Lead",
            },
            critical_alerts=[
                "Severe Penicillin Allergy - High Risk Anaphylaxis",
                "Fall Risk Precaution during hypertensive episodes",
            ],
            emergency_contact_name="Robert Vance",
            emergency_contact_relationship="Spouse",
            emergency_contact_phone="+1 (555) 234-5679",
            primary_physician="Dr. Marcus Brody, MD",
            care_facility="Metropolitan General Hospital & Clinics",
            next_followup_date="2026-11-15 - Comprehensive Metabolic & Diabetes Review",
            vital_signs_summary={
                "blood_pressure": "128/82 mmHg",
                "heart_rate": "72 bpm",
                "temperature": "98.6 °F (37.0 °C)",
                "respiratory_rate": "16 breaths/min",
                "height": "168 cm (5 ft 6 in)",
                "weight": "74.5 kg (164.2 lbs)",
                "bmi": "26.4 kg/m² (Overweight)",
                "oxygen_saturation": "98% on room air",
                "fasting_glucose": "142 mg/dL",
                "hba1c": "7.2%",
                "last_recorded": "2025-12-12",
            },
            created_at=datetime(2025, 10, 1, 9, 0, 0),
        )
        session.add(patient)
        session.flush()

        # Insurance Policy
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

        # Documents
        os.makedirs(settings.SYNTHETIC_DATA_DIR, exist_ok=True)
        os.makedirs(settings.RAW_DATA_DIR, exist_ok=True)

        rx_path = os.path.join(settings.SYNTHETIC_DATA_DIR, "p001_prescription_metformin.pdf")
        rx_hash = generate_sample_pdf(
            rx_path,
            "OUTPATIENT PRESCRIPTION & CLINICAL ORDER",
            [
                ("Patient Information", ["Name: Eleanor Vance", "DOB: 1978-04-12 | Gender: Female", "MRN: P001-EV78", "Address: 742 Evergreen Terrace, Springfield, IL"]),
                ("Clinical Order", ["1. Metformin Hydrochloride 500 mg Tablet", "   Sig: Take 1 tablet orally twice daily with meals (BID)", "   Dispense: 180 tablets | Refills: 3", "2. Lisinopril 10 mg Tablet", "   Sig: Take 1 tablet orally once daily in the morning (QD)", "   Dispense: 90 tablets | Refills: 3"]),
                ("Diagnoses", ["Primary: Type 2 Diabetes Mellitus without complications (ICD-10: E11.9, SNOMED: 44054006)", "Secondary: Essential (primary) hypertension (ICD-10: I10, SNOMED: 59621000)"]),
                ("Prescribing Clinician", ["Provider: Dr. Marcus Brody, MD | NPI: 1992837465 | DEA: AB1234567", "Clinic: Metro Primary Care Associates", "Date: 2025-10-14"]),
            ],
            footer_text="Confidential Medical Record - Patient: Eleanor Vance (MRN: P001-EV78)",
        )

        doc_rx = Document(
            patient_id=patient.id,
            filename="p001_prescription_metformin.pdf",
            file_path=rx_path,
            file_size_bytes=os.path.getsize(rx_path),
            sha256_hash=rx_hash,
            mime_type="application/pdf",
            document_type=DocumentType.PRESCRIPTION,
            processing_status=ProcessingStatus.VERIFIED,
            uploaded_at=datetime(2025, 10, 14, 10, 30, 0),
            processed_at=datetime(2025, 10, 14, 10, 30, 5),
        )
        session.add(doc_rx)
        session.flush()

        val_rx = ValidationResult(
            document_id=doc_rx.id,
            is_valid=True,
            rule_score=1.0,
            ocr_quality_score=0.98,
            extraction_score=0.98,
            terminology_score=1.0,
            overall_confidence=0.99,
            review_status=ReviewStatus.AUTO_VERIFIED,
        )
        session.add(val_rx)

        lab_path = os.path.join(settings.SYNTHETIC_DATA_DIR, "p001_lab_report_metabolic.pdf")
        lab_hash = generate_sample_pdf(
            lab_path,
            "COMPREHENSIVE METABOLIC & HEMATOLOGY REPORT",
            [
                ("Patient Information", ["Name: Eleanor Vance | DOB: 1978-04-12 | MRN: P001-EV78", "Ordering Physician: Dr. Marcus Brody, MD", "Collection Date: 2025-11-02 08:30 CST | Report Date: 2025-11-02 11:45 CST"]),
                ("Complete Blood Count (CBC)", ["Hemoglobin: 13.4 g/dL (Ref: 12.0 - 15.5) [LOINC: 718-7] NORMAL", "White Blood Cell Count (WBC): 6.8 10*3/uL (Ref: 4.5 - 11.0) [LOINC: 6690-2] NORMAL", "Platelet Count: 245 10*3/uL (Ref: 150 - 450) [LOINC: 777-3] NORMAL"]),
                ("Comprehensive Metabolic Panel (CMP)", ["Fasting Blood Glucose: 142 mg/dL (Ref: 70 - 99) [LOINC: 1558-6] HIGH", "Hemoglobin A1c: 7.2 % (Ref: 4.0 - 5.6) [LOINC: 4548-4] HIGH", "Serum Creatinine: 0.9 mg/dL (Ref: 0.5 - 1.1) [LOINC: 2160-0] NORMAL"]),
            ],
            footer_text="Confidential Medical Record - Patient: Eleanor Vance (MRN: P001-EV78)",
        )

        doc_lab = Document(
            patient_id=patient.id,
            filename="p001_lab_report_metabolic.pdf",
            file_path=lab_path,
            file_size_bytes=os.path.getsize(lab_path),
            sha256_hash=lab_hash,
            mime_type="application/pdf",
            document_type=DocumentType.LABORATORY_REPORT,
            processing_status=ProcessingStatus.VERIFIED,
            uploaded_at=datetime(2025, 11, 2, 9, 0, 0),
            processed_at=datetime(2025, 11, 2, 9, 0, 8),
        )
        session.add(doc_lab)
        session.flush()

        val_lab = ValidationResult(
            document_id=doc_lab.id,
            is_valid=True,
            rule_score=1.0,
            ocr_quality_score=0.99,
            extraction_score=0.98,
            terminology_score=1.0,
            overall_confidence=0.99,
            review_status=ReviewStatus.AUTO_VERIFIED,
        )
        session.add(val_lab)

        disch_path = os.path.join(settings.SYNTHETIC_DATA_DIR, "p001_discharge_summary.pdf")
        disch_hash = generate_sample_pdf(
            disch_path,
            "INPATIENT CLINICAL DISCHARGE SUMMARY",
            [
                ("Patient Demographics", ["Name: Eleanor Vance | DOB: 1978-04-12 | MRN: P001-EV78", "Admission Date: 2025-12-10 14:15 | Discharge Date: 2025-12-12 11:00", "Attending Physician: Dr. Marcus Brody, MD | Facility: Metropolitan General Hospital"]),
                ("Discharge Diagnoses", ["1. Hypertensive urgency without acute end-organ damage (ICD-10: I10)", "2. Type 2 Diabetes Mellitus - suboptimally controlled (ICD-10: E11.9)"]),
                ("Hospital Course & Procedures", ["Patient admitted following acute blood pressure elevation (178/104 mmHg).", "Administered oral antihypertensive therapy and monitored continuous telemetry.", "Procedure: 12-Lead Electrocardiogram (ECG) performed - Normal Sinus Rhythm (SNOMED: 268400002).", "Patient stabilized to 128/82 mmHg prior to discharge."]),
            ],
            footer_text="Confidential Medical Record - Patient: Eleanor Vance (MRN: P001-EV78)",
        )

        doc_disch = Document(
            patient_id=patient.id,
            filename="p001_discharge_summary.pdf",
            file_path=disch_path,
            file_size_bytes=os.path.getsize(disch_path),
            sha256_hash=disch_hash,
            mime_type="application/pdf",
            document_type=DocumentType.DISCHARGE_SUMMARY,
            processing_status=ProcessingStatus.VERIFIED,
            uploaded_at=datetime(2025, 12, 12, 12, 0, 0),
            processed_at=datetime(2025, 12, 12, 12, 0, 10),
        )
        session.add(doc_disch)
        session.flush()

        val_disch = ValidationResult(
            document_id=doc_disch.id,
            is_valid=True,
            rule_score=1.0,
            ocr_quality_score=0.97,
            extraction_score=0.96,
            terminology_score=1.0,
            overall_confidence=0.98,
            review_status=ReviewStatus.AUTO_VERIFIED,
        )
        session.add(val_disch)

        # Encounters
        enc_consult = Encounter(
            patient_id=patient.id,
            document_id=doc_rx.id,
            encounter_type=EncounterType.CONSULTATION,
            encounter_date=datetime(2025, 10, 14, 10, 0, 0),
            facility_name="Metro Primary Care Associates",
            provider_name="Dr. Marcus Brody, MD",
            reason_for_visit="Routine diabetic and hypertensive management evaluation",
            status="finished",
        )
        enc_lab = Encounter(
            patient_id=patient.id,
            document_id=doc_lab.id,
            encounter_type=EncounterType.LAB_VISIT,
            encounter_date=datetime(2025, 11, 2, 8, 30, 0),
            facility_name="Metropolitan Clinical Diagnostic Laboratories",
            provider_name="Dr. Sarah Jenkins, MD (Pathology)",
            reason_for_visit="Fasting metabolic panel and complete blood count",
            status="finished",
        )
        enc_hosp = Encounter(
            patient_id=patient.id,
            document_id=doc_disch.id,
            encounter_type=EncounterType.HOSPITALIZATION,
            encounter_date=datetime(2025, 12, 10, 14, 15, 0),
            facility_name="Metropolitan General Hospital - Acute Care Pavilion",
            provider_name="Dr. Marcus Brody, MD",
            reason_for_visit="Inpatient observation for hypertensive urgency",
            status="finished",
        )
        session.add_all([enc_consult, enc_lab, enc_hosp])
        session.flush()

        # Medications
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

        # Observations (Longitudinal lab series)
        obs_data = [
            ("Hemoglobin", "Hemoglobin", "718-7", "13.4", 13.4, "g/dL", "12.0 - 15.5", "Normal", datetime(2025, 11, 2, 8, 30)),
            ("White Blood Cell Count", "White blood cell count", "6690-2", "6.8", 6.8, "10*3/uL", "4.5 - 11.0", "Normal", datetime(2025, 11, 2, 8, 30)),
            ("Platelet Count", "Platelet count", "777-3", "245", 245.0, "10*3/uL", "150 - 450", "Normal", datetime(2025, 11, 2, 8, 30)),
            ("Fasting Blood Glucose", "Glucose", "1558-6", "142", 142.0, "mg/dL", "70 - 99", "High", datetime(2025, 11, 2, 8, 30)),
            ("Hemoglobin A1c", "Hemoglobin A1c", "4548-4", "7.2", 7.2, "%", "4.0 - 5.6", "High", datetime(2025, 11, 2, 8, 30)),
            ("Serum Creatinine", "Creatinine", "2160-0", "0.9", 0.9, "mg/dL", "0.5 - 1.1", "Normal", datetime(2025, 11, 2, 8, 30)),
            ("Hemoglobin", "Hemoglobin", "718-7", "13.1", 13.1, "g/dL", "12.0 - 15.5", "Normal", datetime(2025, 12, 10, 15, 0)),
            ("White Blood Cell Count", "White blood cell count", "6690-2", "7.4", 7.4, "10*3/uL", "4.5 - 11.0", "Normal", datetime(2025, 12, 10, 15, 0)),
            ("Fasting Blood Glucose", "Glucose", "1558-6", "135", 135.0, "mg/dL", "70 - 99", "High", datetime(2025, 12, 10, 15, 0)),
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

        # Conditions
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

        # Procedures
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

        # Claim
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

        # Audit Log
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
    return patient.id


def seed_patient_p002(session) -> int:
    """Seeds or backfills Secondary Synthetic Demonstration Patient P002 (Marcus Chen - Respiratory / Allergy)."""
    patient = session.query(Patient).filter_by(patient_id="P002-MC82").first()
    if patient:
        if not patient.allergies or len(patient.allergies) == 0:
            patient.blood_group = "O+"
            patient.preferred_language = "English"
            patient.allergies = [
                {"substance": "Peanuts & Tree Nuts", "reaction": "Anaphylaxis / Severe Airway Angioedema", "severity": "severe", "verification_status": "confirmed", "type": "allergy"},
                {"substance": "Aspirin (NSAIDs)", "reaction": "Bronchospasm & Rhinorrhea", "severity": "moderate", "verification_status": "confirmed", "type": "allergy"},
            ]
            patient.past_medical_history = [
                {"condition": "Childhood Bronchial Asthma", "diagnosed_year": 1990, "status": "active", "notes": "Mild persistent asthma triggered by viral infections and cold air"},
                {"condition": "Right Clavicle Fracture", "diagnosed_year": 2005, "status": "resolved", "notes": "Conservative management with figure-of-8 brace"},
            ]
            patient.immunizations = [
                {"vaccine_name": "Influenza seasonal", "cvx_code": "141", "administered_date": "2025-10-05", "lot_number": "FL-88120", "status": "completed"},
                {"vaccine_name": "Pneumococcal Conjugate (PCV20)", "cvx_code": "216", "administered_date": "2024-11-12", "lot_number": "PN-10492", "status": "completed"},
            ]
            patient.family_history = [
                {"relationship": "Mother", "condition": "Bronchial Asthma & Atopic Dermatitis", "onset_age": 28, "status": "living"},
                {"relationship": "Paternal Uncle", "condition": "Colorectal Carcinoma", "onset_age": 59, "status": "deceased"},
            ]
            patient.social_history = {
                "smoking_status": "Never Smoker",
                "alcohol_use": "Rare / Social (1 glass wine/month)",
                "exercise": "Running 5km 3x/week",
                "occupation": "Software Engineering Architect",
            }
            patient.critical_alerts = [
                "Severe Peanut & Tree Nut Allergy - Epinephrine Auto-Injector Required",
                "Aspirin-Exacerbated Respiratory Disease (AERD) Precautions",
            ]
            patient.emergency_contact_name = "Sarah Chen"
            patient.emergency_contact_relationship = "Spouse"
            patient.emergency_contact_phone = "+1 (555) 789-1024"
            patient.primary_physician = "Dr. Rachel Adams, MD (Pulmonology)"
            patient.care_facility = "Lakeside Academic Medical Center"
            patient.next_followup_date = "2026-10-20 - Annual Pulmonary Function & Asthma Review"
            patient.vital_signs_summary = {
                "blood_pressure": "118/76 mmHg",
                "heart_rate": "68 bpm",
                "temperature": "98.4 °F (36.9 °C)",
                "respiratory_rate": "14 breaths/min",
                "height": "178 cm (5 ft 10 in)",
                "weight": "78.0 kg (172 lbs)",
                "bmi": "24.6 kg/m² (Normal)",
                "oxygen_saturation": "99% on room air",
                "fasting_glucose": "92 mg/dL",
                "hba1c": "5.4%",
                "last_recorded": "2026-01-10",
            }
            session.commit()
        return patient.id

    if not patient:
        print("Seeding Synthetic Patient P002 (Marcus Chen)...")
        patient = Patient(
            patient_id="P002-MC82",
            first_name="Marcus",
            last_name="Chen",
            date_of_birth=date(1982, 8, 24),
            gender="male",
            contact_phone="+1 (555) 789-1023",
            contact_email="marcus.chen@example-health.org",
            address="1204 Pine Ridge Ave, Chicago, IL 60611",
            blood_group="O+",
            preferred_language="English",
            allergies=[
                {"substance": "Peanuts & Tree Nuts", "reaction": "Anaphylaxis / Severe Airway Angioedema", "severity": "severe", "verification_status": "confirmed", "type": "allergy"},
                {"substance": "Aspirin (NSAIDs)", "reaction": "Bronchospasm & Rhinorrhea", "severity": "moderate", "verification_status": "confirmed", "type": "allergy"},
            ],
            past_medical_history=[
                {"condition": "Childhood Bronchial Asthma", "diagnosed_year": 1990, "status": "active", "notes": "Mild persistent asthma triggered by viral infections and cold air"},
                {"condition": "Right Clavicle Fracture", "diagnosed_year": 2005, "status": "resolved", "notes": "Conservative management with figure-of-8 brace"},
            ],
            immunizations=[
                {"vaccine_name": "Influenza seasonal", "cvx_code": "141", "administered_date": "2025-10-05", "lot_number": "FL-88120", "status": "completed"},
                {"vaccine_name": "Pneumococcal Conjugate (PCV20)", "cvx_code": "216", "administered_date": "2024-11-12", "lot_number": "PN-10492", "status": "completed"},
            ],
            family_history=[
                {"relationship": "Mother", "condition": "Bronchial Asthma & Atopic Dermatitis", "onset_age": 28, "status": "living"},
                {"relationship": "Paternal Uncle", "condition": "Colorectal Carcinoma", "onset_age": 59, "status": "deceased"},
            ],
            social_history={
                "smoking_status": "Never Smoker",
                "alcohol_use": "Rare / Social (1 glass wine/month)",
                "exercise": "Running 5km 3x/week",
                "occupation": "Software Engineering Architect",
            },
            critical_alerts=[
                "Severe Peanut & Tree Nut Allergy - Epinephrine Auto-Injector Required",
                "Aspirin-Exacerbated Respiratory Disease (AERD) Precautions",
            ],
            emergency_contact_name="Sarah Chen",
            emergency_contact_relationship="Spouse",
            emergency_contact_phone="+1 (555) 789-1024",
            primary_physician="Dr. Rachel Adams, MD (Pulmonology)",
            care_facility="Lakeside Academic Medical Center",
            next_followup_date="2026-10-20 - Annual Pulmonary Function & Asthma Review",
            vital_signs_summary={
                "blood_pressure": "118/76 mmHg",
                "heart_rate": "68 bpm",
                "temperature": "98.4 °F (36.9 °C)",
                "respiratory_rate": "14 breaths/min",
                "height": "178 cm (5 ft 10 in)",
                "weight": "78.0 kg (172 lbs)",
                "bmi": "24.6 kg/m² (Normal)",
                "oxygen_saturation": "99% on room air",
                "fasting_glucose": "92 mg/dL",
                "hba1c": "5.4%",
                "last_recorded": "2026-01-10",
            },
            created_at=datetime(2025, 10, 5, 9, 0, 0),
        )
        session.add(patient)
        session.flush()

        # Insurance Policy
        insurance = Insurance(
            patient_id=patient.id,
            payer_name="Aetna Choice POS II",
            policy_number="AET-552190",
            group_number="GRP-4410",
            coverage_type="Point of Service (POS)",
            valid_from=date(2025, 1, 1),
            valid_to=date(2026, 12, 31),
            status="active",
        )
        session.add(insurance)
        session.flush()

        # Documents
        rx_path = os.path.join(settings.SYNTHETIC_DATA_DIR, "p002_prescription_inhalers.pdf")
        rx_hash = generate_sample_pdf(
            rx_path,
            "PULMONARY CLINICAL ORDER & INHALER PRESCRIPTION",
            [
                ("Patient Information", ["Name: Marcus Chen", "DOB: 1982-08-24 | Gender: Male", "MRN: P002-MC82", "Address: 1204 Pine Ridge Ave, Chicago, IL"]),
                ("Clinical Prescription", ["1. Fluticasone Propionate / Salmeterol 250/50 mcg Diskus", "   Sig: Inhale 1 blister twice daily (BID) 12 hours apart", "   Dispense: 3 inhalers (90-day supply) | Refills: 3", "2. Albuterol Sulfate 90 mcg HFA Inhalation Aerosol", "   Sig: Inhale 2 puffs every 4-6 hours PRN for acute shortness of breath", "   Dispense: 2 inhalers | Refills: 5"]),
                ("Diagnoses", ["Primary: Moderate persistent asthma without acute exacerbation (ICD-10: J45.40, SNOMED: 195967001)", "Secondary: Allergic rhinitis due to pollen and environmental triggers (ICD-10: J30.9, SNOMED: 61582004)"]),
                ("Prescribing Clinician", ["Provider: Dr. Rachel Adams, MD | License: #IL-9938102", "Clinic: Lakeside Comprehensive Pulmonary & Allergy Center", "Date: 2025-11-18"]),
            ],
            footer_text="Confidential Medical Record - Patient: Marcus Chen (MRN: P002-MC82)",
        )

        doc_rx = Document(
            patient_id=patient.id,
            filename="p002_prescription_inhalers.pdf",
            file_path=rx_path,
            file_size_bytes=os.path.getsize(rx_path),
            sha256_hash=rx_hash,
            mime_type="application/pdf",
            document_type=DocumentType.PRESCRIPTION,
            processing_status=ProcessingStatus.VERIFIED,
            uploaded_at=datetime(2025, 11, 18, 11, 0, 0),
            processed_at=datetime(2025, 11, 18, 11, 0, 4),
        )
        session.add(doc_rx)
        session.flush()

        val_rx = ValidationResult(
            document_id=doc_rx.id,
            is_valid=True,
            rule_score=1.0,
            ocr_quality_score=0.98,
            extraction_score=0.98,
            terminology_score=1.0,
            overall_confidence=0.99,
            review_status=ReviewStatus.AUTO_VERIFIED,
        )
        session.add(val_rx)

        spiro_path = os.path.join(settings.SYNTHETIC_DATA_DIR, "p002_spirometry_allergy_report.pdf")
        spiro_hash = generate_sample_pdf(
            spiro_path,
            "PULMONARY FUNCTION TEST & ALLERGY IMMUNODIAGNOSTIC REPORT",
            [
                ("Patient Information", ["Name: Marcus Chen | DOB: 1982-08-24 | MRN: P002-MC82", "Ordering Physician: Dr. Rachel Adams, MD", "Test Date: 2025-12-05 09:30 CST"]),
                ("Spirometry & Mechanics", ["FEV1 Post-Bronchodilator: 3.85 L (94% predicted) [LOINC: 20150-9] NORMAL", "FVC Post-Bronchodilator: 4.90 L (98% predicted) [LOINC: 19868-9] NORMAL", "FEV1/FVC Ratio: 0.78 (Normal reference >= 0.75) NORMAL", "Fractional Exhaled Nitric Oxide (FeNO): 42 ppb (High eosinophilic airway inflammation)"]),
                ("Serum Immunoglobulin & Eosinophils", ["Total Serum IgE: 340 IU/mL (Ref: < 100 IU/mL) [LOINC: 19113-0] HIGH", "Absolute Eosinophil Count: 520 cells/uL (Ref: 15 - 500) [LOINC: 711-2] HIGH"]),
            ],
            footer_text="Confidential Medical Record - Patient: Marcus Chen (MRN: P002-MC82)",
        )

        doc_spiro = Document(
            patient_id=patient.id,
            filename="p002_spirometry_allergy_report.pdf",
            file_path=spiro_path,
            file_size_bytes=os.path.getsize(spiro_path),
            sha256_hash=spiro_hash,
            mime_type="application/pdf",
            document_type=DocumentType.LABORATORY_REPORT,
            processing_status=ProcessingStatus.VERIFIED,
            uploaded_at=datetime(2025, 12, 5, 10, 0, 0),
            processed_at=datetime(2025, 12, 5, 10, 0, 6),
        )
        session.add(doc_spiro)
        session.flush()

        val_spiro = ValidationResult(
            document_id=doc_spiro.id,
            is_valid=True,
            rule_score=1.0,
            ocr_quality_score=0.99,
            extraction_score=0.98,
            terminology_score=1.0,
            overall_confidence=0.99,
            review_status=ReviewStatus.AUTO_VERIFIED,
        )
        session.add(val_spiro)

        # Encounters
        enc_pulm = Encounter(
            patient_id=patient.id,
            document_id=doc_rx.id,
            encounter_type=EncounterType.CONSULTATION,
            encounter_date=datetime(2025, 11, 18, 10, 30, 0),
            facility_name="Lakeside Comprehensive Pulmonary Center",
            provider_name="Dr. Rachel Adams, MD",
            reason_for_visit="Asthma maintenance optimization and maintenance inhaler prescription renewal",
            status="finished",
        )
        enc_test = Encounter(
            patient_id=patient.id,
            document_id=doc_spiro.id,
            encounter_type=EncounterType.LAB_VISIT,
            encounter_date=datetime(2025, 12, 5, 9, 30, 0),
            facility_name="Lakeside Pulmonary Diagnostics Lab",
            provider_name="Dr. Rachel Adams, MD",
            reason_for_visit="Diagnostic Spirometry and allergic airway inflammatory marker panel",
            status="finished",
        )
        session.add_all([enc_pulm, enc_test])
        session.flush()

        # Medications
        m1 = Medication(
            patient_id=patient.id,
            encounter_id=enc_pulm.id,
            document_id=doc_rx.id,
            drug_name="Fluticasone Propionate / Salmeterol",
            dosage="250/50 mcg",
            form="inhalation powder",
            frequency="Twice daily (BID)",
            duration="90 days",
            instructions="Inhale 1 blister twice daily approximately 12 hours apart. Rinse mouth after use.",
            rxnorm_code="896011",
            prescribed_date=datetime(2025, 11, 18),
            status="active",
        )
        m2 = Medication(
            patient_id=patient.id,
            encounter_id=enc_pulm.id,
            document_id=doc_rx.id,
            drug_name="Albuterol Sulfate",
            dosage="90 mcg",
            form="HFA inhalation aerosol",
            frequency="2 puffs PRN",
            duration="Ongoing",
            instructions="Inhale 2 puffs every 4 to 6 hours as needed for wheezing or bronchospasm.",
            rxnorm_code="745678",
            prescribed_date=datetime(2025, 11, 18),
            status="active",
        )
        session.add_all([m1, m2])

        # Observations
        obs_p2 = [
            ("Total Serum IgE", "Immunoglobulin E", "19113-0", "340", 340.0, "IU/mL", "< 100", "High", datetime(2025, 12, 5, 9, 30)),
            ("Absolute Eosinophil Count", "Eosinophils", "711-2", "520", 520.0, "cells/uL", "15 - 500", "High", datetime(2025, 12, 5, 9, 30)),
            ("FEV1 Post-Bronchodilator", "FEV1", "20150-9", "3.85", 3.85, "L", "3.20 - 4.50", "Normal", datetime(2025, 12, 5, 9, 30)),
            ("FVC Post-Bronchodilator", "FVC", "19868-9", "4.90", 4.90, "L", "4.00 - 5.50", "Normal", datetime(2025, 12, 5, 9, 30)),
        ]
        for name, norm_name, loinc, res_val, num_val, unit, ref_range, flag, obs_dt in obs_p2:
            obs = Observation(
                patient_id=patient.id,
                encounter_id=enc_test.id,
                document_id=doc_spiro.id,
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

        # Conditions
        cond_p2 = Condition(
            patient_id=patient.id,
            encounter_id=enc_pulm.id,
            document_id=doc_rx.id,
            condition_name="Moderate Persistent Asthma",
            snomed_code="195967001",
            icd10_code="J45.40",
            clinical_status="active",
            onset_date=date(1990, 6, 1),
        )
        session.add(cond_p2)

        # Procedures
        proc_p2 = Procedure(
            patient_id=patient.id,
            encounter_id=enc_test.id,
            document_id=doc_spiro.id,
            procedure_name="Diagnostic Spirometry with Pre/Post Bronchodilator",
            snomed_code="127783003",
            procedure_date=datetime(2025, 12, 5, 9, 45, 0),
            outcome="Mild reversible airflow limitation with 12% post-bronchodilator FEV1 improvement",
            notes="Technically valid effort meeting ATS/ERS acceptability criteria.",
        )
        session.add(proc_p2)

        audit = AuditLog(
            entity_type="patient",
            entity_id=str(patient.id),
            action="seed_synthetic_p002",
            actor="system_seeder",
            details={"patient_id": patient.patient_id, "specialty": "pulmonology"},
            timestamp=datetime.now(UTC),
        )
        session.add(audit)
        session.commit()
    return patient.id


def seed_patient_p003(session) -> int:
    """Seeds or backfills Tertiary Synthetic Demonstration Patient P003 (Evelyn Reed - Cardiology / Geriatric)."""
    patient = session.query(Patient).filter_by(patient_id="P003-ER65").first()
    if patient:
        if not patient.allergies or len(patient.allergies) == 0:
            patient.blood_group = "B+"
            patient.preferred_language = "English"
            patient.allergies = [
                {"substance": "Iodinated Radiocontrast Media", "reaction": "Severe Hypotension & Generalized Angioedema", "severity": "severe", "verification_status": "confirmed", "type": "allergy"},
            ]
            patient.past_medical_history = [
                {"condition": "Paroxysmal Atrial Fibrillation", "diagnosed_year": 2019, "status": "active", "notes": "On direct oral anticoagulant (DOAC) therapy for stroke prevention"},
                {"condition": "Postmenopausal Osteoporosis", "diagnosed_year": 2021, "status": "active", "notes": "DEXA lumbar spine T-score -2.8; compliant with Calcium & Vitamin D3"},
            ]
            patient.immunizations = [
                {"vaccine_name": "Herpes Zoster (Shingrix Dose 1)", "cvx_code": "187", "administered_date": "2025-06-14", "lot_number": "HZ-39101", "status": "completed"},
                {"vaccine_name": "Herpes Zoster (Shingrix Dose 2)", "cvx_code": "187", "administered_date": "2025-08-20", "lot_number": "HZ-40291", "status": "completed"},
                {"vaccine_name": "Influenza seasonal", "cvx_code": "141", "administered_date": "2025-10-18", "lot_number": "FL-99310", "status": "completed"},
            ]
            patient.family_history = [
                {"relationship": "Father", "condition": "Acute Myocardial Infarction", "onset_age": 60, "status": "deceased (age 72)"},
                {"relationship": "Sister", "condition": "Osteopenia & Hip Fracture", "onset_age": 55, "status": "living"},
            ]
            patient.social_history = {
                "smoking_status": "Never Smoker",
                "alcohol_use": "Occasional (1 glass wine/week)",
                "exercise": "Low-impact water aerobics 2x/week",
                "occupation": "Retired High School Principal",
            }
            patient.critical_alerts = [
                "Anticoagulated with Apixaban - High Bleeding Risk Alert",
                "Severe Iodinated Contrast Media Allergy - Pre-medication Protocol Required",
            ]
            patient.emergency_contact_name = "David Reed"
            patient.emergency_contact_relationship = "Son"
            patient.emergency_contact_phone = "+1 (555) 912-3457"
            patient.primary_physician = "Dr. Gregory Vance, MD (Cardiology)"
            patient.care_facility = "Heart & Vascular Institute of Illinois"
            patient.next_followup_date = "2026-09-14 - Semi-annual Cardiology & Echocardiogram Follow-up"
            patient.vital_signs_summary = {
                "blood_pressure": "134/86 mmHg",
                "heart_rate": "64 bpm (Irregularly Irregular)",
                "temperature": "98.7 °F (37.1 °C)",
                "respiratory_rate": "15 breaths/min",
                "height": "162 cm (5 ft 4 in)",
                "weight": "68.0 kg (150 lbs)",
                "bmi": "25.9 kg/m² (Overweight)",
                "oxygen_saturation": "97% on room air",
                "fasting_glucose": "104 mg/dL",
                "hba1c": "5.8%",
                "last_recorded": "2026-01-22",
            }
            session.commit()
        return patient.id

    if not patient:
        print("Seeding Synthetic Patient P003 (Evelyn Reed)...")
        patient = Patient(
            patient_id="P003-ER65",
            first_name="Evelyn",
            last_name="Reed",
            date_of_birth=date(1965, 11, 3),
            gender="female",
            contact_phone="+1 (555) 912-3456",
            contact_email="evelyn.reed@example-health.org",
            address="450 Oak Tree Lane, Naperville, IL 60540",
            blood_group="B+",
            preferred_language="English",
            allergies=[
                {"substance": "Iodinated Radiocontrast Media", "reaction": "Severe Hypotension & Generalized Angioedema", "severity": "severe", "verification_status": "confirmed", "type": "allergy"},
            ],
            past_medical_history=[
                {"condition": "Paroxysmal Atrial Fibrillation", "diagnosed_year": 2019, "status": "active", "notes": "On direct oral anticoagulant (DOAC) therapy for stroke prevention"},
                {"condition": "Postmenopausal Osteoporosis", "diagnosed_year": 2021, "status": "active", "notes": "DEXA lumbar spine T-score -2.8; compliant with Calcium & Vitamin D3"},
            ],
            immunizations=[
                {"vaccine_name": "Herpes Zoster (Shingrix Dose 1)", "cvx_code": "187", "administered_date": "2025-06-14", "lot_number": "HZ-39101", "status": "completed"},
                {"vaccine_name": "Herpes Zoster (Shingrix Dose 2)", "cvx_code": "187", "administered_date": "2025-08-20", "lot_number": "HZ-40291", "status": "completed"},
                {"vaccine_name": "Influenza seasonal", "cvx_code": "141", "administered_date": "2025-10-18", "lot_number": "FL-99310", "status": "completed"},
            ],
            family_history=[
                {"relationship": "Father", "condition": "Acute Myocardial Infarction", "onset_age": 60, "status": "deceased (age 72)"},
                {"relationship": "Sister", "condition": "Osteopenia & Hip Fracture", "onset_age": 55, "status": "living"},
            ],
            social_history={
                "smoking_status": "Never Smoker",
                "alcohol_use": "Occasional (1 glass wine/week)",
                "exercise": "Low-impact water aerobics 2x/week",
                "occupation": "Retired High School Principal",
            },
            critical_alerts=[
                "Anticoagulated with Apixaban - High Bleeding Risk Alert",
                "Severe Iodinated Contrast Media Allergy - Pre-medication Protocol Required",
            ],
            emergency_contact_name="David Reed",
            emergency_contact_relationship="Son",
            emergency_contact_phone="+1 (555) 912-3457",
            primary_physician="Dr. Gregory Vance, MD (Cardiology)",
            care_facility="Heart & Vascular Institute of Illinois",
            next_followup_date="2026-09-14 - Semi-annual Cardiology & Echocardiogram Follow-up",
            vital_signs_summary={
                "blood_pressure": "134/86 mmHg",
                "heart_rate": "64 bpm (Irregularly Irregular)",
                "temperature": "98.7 °F (37.1 °C)",
                "respiratory_rate": "15 breaths/min",
                "height": "162 cm (5 ft 4 in)",
                "weight": "68.0 kg (150 lbs)",
                "bmi": "25.9 kg/m² (Overweight)",
                "oxygen_saturation": "97% on room air",
                "fasting_glucose": "104 mg/dL",
                "hba1c": "5.8%",
                "last_recorded": "2026-01-22",
            },
            created_at=datetime(2025, 10, 20, 9, 0, 0),
        )
        session.add(patient)
        session.flush()

        # Insurance Policy
        insurance = Insurance(
            patient_id=patient.id,
            payer_name="UnitedHealthcare Medicare Advantage Choice",
            policy_number="UHC-881920",
            group_number="GRP-9011",
            coverage_type="Medicare Advantage PPO",
            valid_from=date(2025, 1, 1),
            valid_to=date(2026, 12, 31),
            status="active",
        )
        session.add(insurance)
        session.flush()

        # Documents
        rx_path = os.path.join(settings.SYNTHETIC_DATA_DIR, "p003_prescription_cardiology.pdf")
        rx_hash = generate_sample_pdf(
            rx_path,
            "CARDIOLOGY ORDER & ANTICOAGULATION PRESCRIPTION",
            [
                ("Patient Information", ["Name: Evelyn Reed", "DOB: 1965-11-03 | Gender: Female", "MRN: P003-ER65", "Address: 450 Oak Tree Lane, Naperville, IL"]),
                ("Prescribed Pharmacotherapy", ["1. Apixaban (Eliquis) 5 mg Tablet", "   Sig: Take 1 tablet orally twice daily (BID) for thromboembolism prophylaxis in Afib", "   Dispense: 180 tablets | Refills: 3", "2. Atorvastatin Calcium 40 mg Tablet", "   Sig: Take 1 tablet orally once daily at bedtime (QHS)", "   Dispense: 90 tablets | Refills: 3", "3. Metoprolol Succinate ER 50 mg Tablet", "   Sig: Take 1 tablet orally once daily for ventricular rate control", "   Dispense: 90 tablets | Refills: 3"]),
                ("Diagnoses", ["Primary: Paroxysmal atrial fibrillation (ICD-10: I48.0, SNOMED: 49436004)", "Secondary: Primary hyperlipidemia (ICD-10: E78.00, SNOMED: 55822004)"]),
                ("Prescribing Cardiologist", ["Provider: Dr. Gregory Vance, MD | License: #IL-8829104", "Clinic: Heart & Vascular Institute of Illinois", "Date: 2025-10-25"]),
            ],
            footer_text="Confidential Medical Record - Patient: Evelyn Reed (MRN: P003-ER65)",
        )

        doc_rx = Document(
            patient_id=patient.id,
            filename="p003_prescription_cardiology.pdf",
            file_path=rx_path,
            file_size_bytes=os.path.getsize(rx_path),
            sha256_hash=rx_hash,
            mime_type="application/pdf",
            document_type=DocumentType.PRESCRIPTION,
            processing_status=ProcessingStatus.VERIFIED,
            uploaded_at=datetime(2025, 10, 25, 14, 0, 0),
            processed_at=datetime(2025, 10, 25, 14, 0, 4),
        )
        session.add(doc_rx)
        session.flush()

        val_rx = ValidationResult(
            document_id=doc_rx.id,
            is_valid=True,
            rule_score=1.0,
            ocr_quality_score=0.98,
            extraction_score=0.97,
            terminology_score=1.0,
            overall_confidence=0.99,
            review_status=ReviewStatus.AUTO_VERIFIED,
        )
        session.add(val_rx)

        echo_path = os.path.join(settings.SYNTHETIC_DATA_DIR, "p003_echocardiogram_report.pdf")
        echo_hash = generate_sample_pdf(
            echo_path,
            "TRANSTHORACIC ECHOCARDIOGRAPHY & LIPID REPORT",
            [
                ("Patient Information", ["Name: Evelyn Reed | DOB: 1965-11-03 | MRN: P003-ER65", "Ordering Physician: Dr. Gregory Vance, MD", "Examination Date: 2025-12-14 11:00 CST"]),
                ("Echocardiographic Measurements", ["Left Ventricular Ejection Fraction (LVEF): 58% (Normal >= 55%) [LOINC: 88062-5] NORMAL", "Left Atrial Volume Index (LAVI): 38 mL/m2 (Mild left atrial enlargement)", "Mitral Valve Doppler: Normal flow velocity without significant regurgitation"]),
                ("Comprehensive Fasting Lipid Profile", ["Total Cholesterol: 210 mg/dL (Ref: < 200) [LOINC: 2093-3] HIGH", "LDL-Cholesterol: 132 mg/dL (Ref: < 100) [LOINC: 2089-1] HIGH", "HDL-Cholesterol: 54 mg/dL (Ref: > 50) [LOINC: 2085-9] NORMAL", "Serum Triglycerides: 120 mg/dL (Ref: < 150) [LOINC: 2571-8] NORMAL"]),
            ],
            footer_text="Confidential Medical Record - Patient: Evelyn Reed (MRN: P003-ER65)",
        )

        doc_echo = Document(
            patient_id=patient.id,
            filename="p003_echocardiogram_report.pdf",
            file_path=echo_path,
            file_size_bytes=os.path.getsize(echo_path),
            sha256_hash=echo_hash,
            mime_type="application/pdf",
            document_type=DocumentType.RADIOLOGY_REPORT,
            processing_status=ProcessingStatus.VERIFIED,
            uploaded_at=datetime(2025, 12, 14, 12, 0, 0),
            processed_at=datetime(2025, 12, 14, 12, 0, 8),
        )
        session.add(doc_echo)
        session.flush()

        val_echo = ValidationResult(
            document_id=doc_echo.id,
            is_valid=True,
            rule_score=1.0,
            ocr_quality_score=0.99,
            extraction_score=0.98,
            terminology_score=1.0,
            overall_confidence=0.99,
            review_status=ReviewStatus.AUTO_VERIFIED,
        )
        session.add(val_echo)

        # Encounters
        enc_card = Encounter(
            patient_id=patient.id,
            document_id=doc_rx.id,
            encounter_type=EncounterType.CONSULTATION,
            encounter_date=datetime(2025, 10, 25, 13, 30, 0),
            facility_name="Heart & Vascular Institute Outpatient Clinic",
            provider_name="Dr. Gregory Vance, MD",
            reason_for_visit="Atrial fibrillation rate control review and anticoagulant monitoring",
            status="finished",
        )
        enc_echo = Encounter(
            patient_id=patient.id,
            document_id=doc_echo.id,
            encounter_type=EncounterType.CONSULTATION,
            encounter_date=datetime(2025, 12, 14, 11, 0, 0),
            facility_name="Heart & Vascular Non-Invasive Cardiovascular Imaging Lab",
            provider_name="Dr. Gregory Vance, MD",
            reason_for_visit="Annual transthoracic echocardiogram and lipid profile assessment",
            status="finished",
        )
        session.add_all([enc_card, enc_echo])
        session.flush()

        # Medications
        m1 = Medication(
            patient_id=patient.id,
            encounter_id=enc_card.id,
            document_id=doc_rx.id,
            drug_name="Apixaban",
            dosage="5 mg",
            form="oral film-coated tablet",
            frequency="Twice daily (BID)",
            duration="90 days",
            instructions="Take 1 tablet orally twice daily with or without food. Do not skip doses.",
            rxnorm_code="1364430",
            prescribed_date=datetime(2025, 10, 25),
            status="active",
        )
        m2 = Medication(
            patient_id=patient.id,
            encounter_id=enc_card.id,
            document_id=doc_rx.id,
            drug_name="Atorvastatin Calcium",
            dosage="40 mg",
            form="oral tablet",
            frequency="Once daily at bedtime (QHS)",
            duration="90 days",
            instructions="Take 1 tablet orally at bedtime.",
            rxnorm_code="259255",
            prescribed_date=datetime(2025, 10, 25),
            status="active",
        )
        m3 = Medication(
            patient_id=patient.id,
            encounter_id=enc_card.id,
            document_id=doc_rx.id,
            drug_name="Metoprolol Succinate ER",
            dosage="50 mg",
            form="extended-release oral tablet",
            frequency="Once daily in the morning (QD)",
            duration="90 days",
            instructions="Take 1 tablet orally once daily with food.",
            rxnorm_code="866514",
            prescribed_date=datetime(2025, 10, 25),
            status="active",
        )
        session.add_all([m1, m2, m3])

        # Observations
        obs_p3 = [
            ("Total Cholesterol", "Cholesterol", "2093-3", "210", 210.0, "mg/dL", "< 200", "High", datetime(2025, 12, 14, 11, 0)),
            ("LDL Cholesterol", "Cholesterol in LDL", "2089-1", "132", 132.0, "mg/dL", "< 100", "High", datetime(2025, 12, 14, 11, 0)),
            ("HDL Cholesterol", "Cholesterol in HDL", "2085-9", "54", 54.0, "mg/dL", "> 50", "Normal", datetime(2025, 12, 14, 11, 0)),
            ("Triglycerides", "Triglycerides", "2571-8", "120", 120.0, "mg/dL", "< 150", "Normal", datetime(2025, 12, 14, 11, 0)),
        ]
        for name, norm_name, loinc, res_val, num_val, unit, ref_range, flag, obs_dt in obs_p3:
            obs = Observation(
                patient_id=patient.id,
                encounter_id=enc_echo.id,
                document_id=doc_echo.id,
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

        # Diagnostic Reports
        rep_p3 = DiagnosticReport(
            patient_id=patient.id,
            encounter_id=enc_echo.id,
            document_id=doc_echo.id,
            report_type="echocardiography",
            modality="Ultrasound",
            body_site="Heart / Transthoracic",
            findings="Normal left ventricular chamber size with preserved systolic ejection fraction (LVEF 58%). Mild left atrial dilatation (LAVI 38 mL/m2). No hemodynamically significant valvular stenosis or regurgitation.",
            impression="Preserved ejection fraction. Mild left atrial enlargement consistent with chronic atrial fibrillation. No evidence of intracardiac thrombus.",
            report_date=datetime(2025, 12, 14, 11, 30, 0),
            status="final",
        )
        session.add(rep_p3)

        # Conditions
        c_p3 = Condition(
            patient_id=patient.id,
            encounter_id=enc_card.id,
            document_id=doc_rx.id,
            condition_name="Paroxysmal Atrial Fibrillation",
            snomed_code="49436004",
            icd10_code="I48.0",
            clinical_status="active",
            onset_date=date(2019, 4, 15),
        )
        session.add(c_p3)

        # Procedures
        proc_p3 = Procedure(
            patient_id=patient.id,
            encounter_id=enc_echo.id,
            document_id=doc_echo.id,
            procedure_name="Complete Transthoracic Echocardiography with Spectral Doppler",
            snomed_code="433112001",
            procedure_date=datetime(2025, 12, 14, 11, 0, 0),
            outcome="LVEF 58%; mild left atrial enlargement",
            notes="High acoustic quality examination; baseline structural cardiac anatomy documented.",
        )
        session.add(proc_p3)

        audit = AuditLog(
            entity_type="patient",
            entity_id=str(patient.id),
            action="seed_synthetic_p003",
            actor="system_seeder",
            details={"patient_id": patient.patient_id, "specialty": "cardiology"},
            timestamp=datetime.now(UTC),
        )
        session.add(audit)
        session.commit()
    return patient.id


def seed_database():
    """Seeds the database with all 3 distinct Synthetic Demonstration Patients (P001, P002, P003) and their clinical records."""
    Base.metadata.create_all(bind=sync_engine)
    session = SyncSessionLocal()

    try:
        id1 = seed_patient_p001(session)
        id2 = seed_patient_p002(session)
        id3 = seed_patient_p003(session)
        print(f"Database seeded successfully with 3 distinct demonstration patients (P001: {id1}, P002: {id2}, P003: {id3})!")
        return id1
    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
