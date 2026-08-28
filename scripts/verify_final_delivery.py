import asyncio
import io
import json
import os
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pymupdf
from httpx import AsyncClient, ASGITransport

from backend.main import app
from backend.database.init_db import init_db_async
from backend.database.seed import seed_database


def create_sample_pdf(title: str, mrn: str, name: str, order_text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    page.insert_text((50, 50), title, fontsize=14)
    page.insert_text((50, 80), f"Patient: {name} | MRN: {mrn}", fontsize=10)
    page.insert_text((50, 110), order_text, fontsize=10)
    page.insert_text((50, 140), "Prescriber: Dr. Sarah Connor, MD", fontsize=10)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


async def run_verification():
    print("=== STARTING COMPREHENSIVE FINAL MULTI-PATIENT VERIFICATION ===")

    # 1. Initialize and Seed DB cleanly
    from backend.database.models import Base
    from backend.database.connection import async_engine
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    seed_database()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Step 1: Health check
        res_health = await client.get("/api/health")
        assert res_health.status_code == 200, f"Health check failed: {res_health.text}"
        print("[PASS] 1. GET /api/health returns HTTP 200 (healthy)")

        # Step 2: Baseline Patient Cohort (P001, P002, P003)
        res_patients = await client.get("/api/patients/")
        assert res_patients.status_code == 200
        baseline_patients = res_patients.json()
        assert len(baseline_patients) == 3, f"Expected 3 baseline patients, got {len(baseline_patients)}"

        p1_base = next(p for p in baseline_patients if p["patient_id"] == "P001-EV78")
        p2_base = next(p for p in baseline_patients if p["patient_id"] == "P002-MC82")
        p3_base = next(p for p in baseline_patients if p["patient_id"] == "P003-ER65")

        print(f"[PASS] 2. Baseline Cohort Verified: {p1_base['full_name']} ({p1_base['patient_id']}), {p2_base['full_name']} ({p2_base['patient_id']}), {p3_base['full_name']} ({p3_base['patient_id']})")

        # Step 3: Test Add Patient Flow with Auto-Generated MRN
        new_patient_payload = {
            "first_name": "Clara",
            "last_name": "Oswald",
            "date_of_birth": "1989-11-23",
            "gender": "female",
            "blood_group": "A-",
            "preferred_language": "English",
            "contact_phone": "+1 (555) 345-6789",
            "contact_email": "clara.oswald@example.org",
            "address": "42 Time Travelers Way, London, UK",
            "emergency_contact_name": "Danny Pink",
            "emergency_contact_relationship": "Partner",
            "emergency_contact_phone": "+1 (555) 345-6780",
            "primary_physician": "Dr. John Smith, MD (General Medicine)",
            "care_facility": "St. Jude Metropolitan Medical Center",
            "initial_diagnosis": "Mild Chronic Bronchitis",
            "insurance_provider": "National Health Insurance Group",
            "insurance_policy_number": "NHI-774921",
            "insurance_group_number": "GRP-ACADEMIC",
            "allergies": [
                {
                    "substance": "Erythromycin",
                    "reaction": "Gastrointestinal distress & Urticaria",
                    "severity": "moderate",
                    "verification_status": "confirmed",
                    "type": "allergy",
                }
            ],
            "past_medical_history": [
                {
                    "condition": "Tonsillectomy (2012)",
                    "diagnosed_year": 2012,
                    "status": "resolved",
                    "notes": "Surgical excision uneventful",
                }
            ],
            "family_history": [
                {
                    "relationship": "Mother",
                    "condition": "Hypothyroidism",
                    "status": "living",
                }
            ],
            "social_history": {
                "smoking_status": "Never Smoker",
                "alcohol_use": "Social / Occasional",
                "occupation": "Secondary School Teacher",
            },
            "critical_alerts": [
                "Erythromycin Macrolide Hypersensitivity Precaution",
                "Latex Allergy Alert",
            ],
        }

        res_create = await client.post("/api/patients/", json=new_patient_payload)
        assert res_create.status_code == 201, f"Create patient failed: {res_create.text}"
        new_p = res_create.json()
        new_id = new_p["id"]
        new_mrn = new_p["patient_id"]

        print(f"[PASS] 3. Add Patient Flow Successful: Created {new_p['first_name']} {new_p['last_name']} with auto-assigned MRN: {new_mrn} (ID: {new_id})")
        assert new_mrn.startswith("P"), f"MRN should start with P: {new_mrn}"
        assert "-CO89" in new_mrn, f"MRN should contain initials and DOB: {new_mrn}"

        # Step 4: Confirm new patient appears in Patient Registry
        res_list_after = await client.get("/api/patients/")
        assert res_list_after.status_code == 200
        patients_after = res_list_after.json()
        assert len(patients_after) == 4, f"Expected 4 patients in registry, got {len(patients_after)}"
        assert any(p["patient_id"] == new_mrn for p in patients_after)
        print("[PASS] 4. Patient Registry updated: Total Patients = 4")

        # Step 5: Test Search Functionality
        res_search_name = await client.get("/api/patients/?q=Oswald")
        assert res_search_name.status_code == 200
        assert len(res_search_name.json()) == 1
        assert res_search_name.json()[0]["patient_id"] == new_mrn

        res_search_mrn = await client.get(f"/api/patients/?q={new_mrn}")
        assert res_search_mrn.status_code == 200
        assert len(res_search_mrn.json()) == 1
        print(f"[PASS] 5. Search API Verified for '{new_p['first_name']}' and MRN '{new_mrn}'")

        # Step 6: Verify Clinical Profile & Isolation for Clara Oswald
        res_prof = await client.get(f"/api/patients/{new_id}/clinical-profile")
        assert res_prof.status_code == 200
        clara_prof = res_prof.json()

        assert clara_prof["patient_id"] == new_mrn
        assert clara_prof["blood_group"] == "A-"
        assert len(clara_prof["allergies"]) == 1
        assert clara_prof["allergies"][0]["substance"] == "Erythromycin"
        assert len(clara_prof["critical_alerts"]) == 2
        assert "Latex Allergy Alert" in clara_prof["critical_alerts"]
        assert len(clara_prof["active_conditions"]) >= 1
        assert any("Bronchitis" in c["condition_name"] for c in clara_prof["active_conditions"])

        print("[PASS] 6. Clinical Profile & Safety Alerts verified for new patient")

        # Step 7: Verify P001, P002, P003 Isolation & Integrity
        res_p1_prof = await client.get(f"/api/patients/{p1_base['id']}/clinical-profile")
        p1_prof = res_p1_prof.json()
        assert p1_prof["patient_id"] == "P001-EV78"
        assert p1_prof["blood_group"] == "A+"
        assert not any("Erythromycin" in a["substance"] for a in p1_prof["allergies"])
        assert any("Penicillin" in a["substance"] for a in p1_prof["allergies"])

        res_p2_prof = await client.get(f"/api/patients/{p2_base['id']}/clinical-profile")
        p2_prof = res_p2_prof.json()
        assert p2_prof["patient_id"] == "P002-MC82"
        assert not any("Erythromycin" in a["substance"] for a in p2_prof["allergies"])
        assert any("Peanut" in a["substance"] for a in p2_prof["allergies"])

        res_p3_prof = await client.get(f"/api/patients/{p3_base['id']}/clinical-profile")
        p3_prof = res_p3_prof.json()
        assert p3_prof["patient_id"] == "P003-ER65"
        assert not any("Erythromycin" in a["substance"] for a in p3_prof["allergies"])
        assert any("Radiocontrast" in a["substance"] for a in p3_prof["allergies"])

        print("[PASS] 7. Multi-Patient Isolation Verified: P001, P002, and P003 remain 100% untouched and isolated")

        # Step 8: Test Document Ingestion Linked Specifically to New Patient
        pdf_bytes = create_sample_pdf(
            title="BRONCHODILATOR PRESCRIPTION ORDER",
            mrn=new_mrn,
            name="Clara Oswald",
            order_text="Rx: Ipratropium Bromide HFA Inhaler 17 mcg | Sig: 2 puffs QID PRN shortness of breath",
        )
        files = {"file": ("clara_ipratropium_order.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
        data = {"patient_id": str(new_id), "auto_process": "true"}

        res_upload = await client.post("/api/documents/upload", files=files, data=data)
        assert res_upload.status_code == 201, f"Upload failed: {res_upload.text}"
        uploaded_doc = res_upload.json()
        doc_id = uploaded_doc["document_id"]

        print(f"[PASS] 8. Document uploaded specifically for {new_mrn} (Doc ID: {doc_id})")

        # Check document registry with patient filtering
        res_doc_filter = await client.get(f"/api/documents/?patient_id={new_id}")
        assert res_doc_filter.status_code == 200
        clara_docs = res_doc_filter.json()
        assert len(clara_docs) >= 1
        assert clara_docs[0]["id"] == doc_id
        assert clara_docs[0]["patient_id"] == new_id

        # Verify P001, P002, P003 document counts remain unchanged
        res_p1_docs = await client.get(f"/api/documents/?patient_id={p1_base['id']}")
        assert len(res_p1_docs.json()) == p1_base["total_documents_count"]

        res_p2_docs = await client.get(f"/api/documents/?patient_id={p2_base['id']}")
        assert len(res_p2_docs.json()) == p2_base["total_documents_count"]

        res_p3_docs = await client.get(f"/api/documents/?patient_id={p3_base['id']}")
        assert len(res_p3_docs.json()) == p3_base["total_documents_count"]

        print("[PASS] 9. Document Registry filtering and cross-patient isolation verified")

        # Step 9: Verify HL7 FHIR R4 Bundle for New Patient
        res_fhir = await client.get(f"/api/patients/{new_id}/fhir")
        assert res_fhir.status_code == 200
        bundle = res_fhir.json()
        assert bundle["resourceType"] == "Bundle"
        assert bundle["type"] == "collection"

        p_resource = next(e["resource"] for e in bundle["entry"] if e["resource"]["resourceType"] == "Patient")
        assert p_resource["id"] == new_mrn
        assert p_resource["name"][0]["family"] == "Oswald"
        assert p_resource["gender"] == "female"
        assert p_resource["birthDate"] == "1989-11-23"

        # Check AllergyIntolerance in bundle
        allergies_in_bundle = [e["resource"] for e in bundle["entry"] if e["resource"]["resourceType"] == "AllergyIntolerance"]
        assert len(allergies_in_bundle) >= 1
        assert any("Erythromycin" in a["code"]["text"] for a in allergies_in_bundle)

        # Check that all references strictly point to Clara's Patient ID
        for entry in bundle["entry"]:
            r = entry["resource"]
            if "patient" in r:
                assert r["patient"]["reference"] == f"Patient/{new_mrn}"
            if "subject" in r:
                assert r["subject"]["reference"] == f"Patient/{new_mrn}"

        print(f"[PASS] 10. HL7 FHIR R4 Bundle for {new_mrn} verified with {len(bundle['entry'])} compliant resource entries")

    print("=== ALL 10 FINAL VERIFICATION STEPS PASSED WITH ZERO ERRORS ===")


if __name__ == "__main__":
    asyncio.run(run_verification())
