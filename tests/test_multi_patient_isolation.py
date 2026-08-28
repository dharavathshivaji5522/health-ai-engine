import io
import pytest
import pytest_asyncio
import pymupdf
from httpx import AsyncClient, ASGITransport
from datetime import date

from backend.main import app
from backend.database.init_db import init_db_async
from backend.database.connection import async_engine
from backend.database.seed import seed_database


def create_sample_pdf_bytes(title: str, mrn: str, name: str, dob: str, order_text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    page.insert_text((50, 50), title, fontsize=14)
    page.insert_text((50, 80), f"Patient: {name} | DOB: {dob} | MRN: {mrn}", fontsize=10)
    page.insert_text((50, 110), order_text, fontsize=10)
    page.insert_text((50, 140), "Prescriber: Dr. Rachel Adams, MD", fontsize=10)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


@pytest_asyncio.fixture(autouse=True)
async def setup_app_db():
    await init_db_async()
    seed_database()
    yield


@pytest.mark.asyncio
async def test_multi_patient_listing_and_demographic_separation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/patients/")
        assert res.status_code == 200
        patients = res.json()
        assert len(patients) >= 3

        mrns = {p["patient_id"] for p in patients}
        assert "P001-EV78" in mrns
        assert "P002-MC82" in mrns
        assert "P003-ER65" in mrns

        p1 = next(p for p in patients if p["patient_id"] == "P001-EV78")
        p2 = next(p for p in patients if p["patient_id"] == "P002-MC82")
        p3 = next(p for p in patients if p["patient_id"] == "P003-ER65")

        assert "Eleanor" in p1["full_name"]
        assert "Marcus" in p2["full_name"]
        assert "Evelyn" in p3["full_name"]

        assert p1["blood_group"] == "A+"
        assert p2["blood_group"] == "O+"
        assert p3["blood_group"] == "B+"


@pytest.mark.asyncio
async def test_multi_patient_clinical_profile_isolation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_all = await client.get("/api/patients/")
        patients = res_all.json()
        p1 = next(p for p in patients if p["patient_id"] == "P001-EV78")
        p2 = next(p for p in patients if p["patient_id"] == "P002-MC82")
        p3 = next(p for p in patients if p["patient_id"] == "P003-ER65")

        # 1. Profile 1 (Eleanor Vance)
        res_prof1 = await client.get(f"/api/patients/{p1['id']}/clinical-profile")
        prof1 = res_prof1.json()
        assert prof1["patient_id"] == "P001-EV78"
        p1_allergies = [a["substance"] for a in prof1["allergies"]]
        assert any("Penicillin" in a for a in p1_allergies)
        assert not any("Peanut" in a for a in p1_allergies)
        p1_conds = [c["condition_name"] for c in prof1["active_conditions"]]
        assert any("Diabetes" in c for c in p1_conds)
        assert not any("Asthma" in c for c in p1_conds)

        # 2. Profile 2 (Marcus Chen)
        res_prof2 = await client.get(f"/api/patients/{p2['id']}/clinical-profile")
        prof2 = res_prof2.json()
        assert prof2["patient_id"] == "P002-MC82"
        p2_allergies = [a["substance"] for a in prof2["allergies"]]
        assert any("Peanut" in a for a in p2_allergies)
        assert not any("Penicillin" in a for a in p2_allergies)
        p2_conds = [c["condition_name"] for c in prof2["active_conditions"]]
        assert any("Asthma" in c for c in p2_conds)
        assert not any("Diabetes" in c for c in p2_conds)

        # 3. Profile 3 (Evelyn Reed)
        res_prof3 = await client.get(f"/api/patients/{p3['id']}/clinical-profile")
        prof3 = res_prof3.json()
        assert prof3["patient_id"] == "P003-ER65"
        p3_allergies = [a["substance"] for a in prof3["allergies"]]
        assert any("Radiocontrast" in a for a in p3_allergies)
        p3_conds = [c["condition_name"] for c in prof3["active_conditions"]]
        assert any("Atrial Fibrillation" in c for c in p3_conds)


@pytest.mark.asyncio
async def test_multi_patient_timeline_and_lab_trends_isolation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_all = await client.get("/api/patients/")
        patients = res_all.json()
        p1 = next(p for p in patients if p["patient_id"] == "P001-EV78")
        p2 = next(p for p in patients if p["patient_id"] == "P002-MC82")

        # Timeline P1
        res_tl1 = await client.get(f"/api/reports/patients/{p1['id']}/timeline")
        tl1 = res_tl1.json()
        assert tl1["mrn"] == "P001-EV78"
        p1_event_titles = [e["title"] for e in tl1["timeline"]]
        assert any("Metformin" in t for t in p1_event_titles)
        assert not any("Fluticasone" in t for t in p1_event_titles)

        # Timeline P2
        res_tl2 = await client.get(f"/api/reports/patients/{p2['id']}/timeline")
        tl2 = res_tl2.json()
        assert tl2["mrn"] == "P002-MC82"
        p2_event_titles = [e["title"] for e in tl2["timeline"]]
        assert any("Fluticasone" in t for t in p2_event_titles)
        assert not any("Metformin" in t for t in p2_event_titles)

        # Lab Trends P1 vs P2
        res_lt1 = await client.get(f"/api/reports/patients/{p1['id']}/lab-trends")
        res_lt2 = await client.get(f"/api/reports/patients/{p2['id']}/lab-trends")
        lt1_analytes = [a["test_name"] for a in res_lt1.json()["analytes"]]
        lt2_analytes = [a["test_name"] for a in res_lt2.json()["analytes"]]

        assert any("Glucose" in a or "Hemoglobin" in a for a in lt1_analytes)
        assert not any("Immunoglobulin E" in a or "FEV1" in a for a in lt1_analytes)
        assert any("Immunoglobulin E" in a or "FEV1" in a for a in lt2_analytes)


@pytest.mark.asyncio
async def test_multi_patient_fhir_bundle_isolation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_all = await client.get("/api/patients/")
        patients = res_all.json()
        p1 = next(p for p in patients if p["patient_id"] == "P001-EV78")
        p2 = next(p for p in patients if p["patient_id"] == "P002-MC82")

        res_fhir1 = await client.get(f"/api/patients/{p1['id']}/fhir")
        res_fhir2 = await client.get(f"/api/patients/{p2['id']}/fhir")
        bundle1 = res_fhir1.json()
        bundle2 = res_fhir2.json()

        assert bundle1["resourceType"] == "Bundle"
        assert bundle2["resourceType"] == "Bundle"

        p1_res = next(e["resource"] for e in bundle1["entry"] if e["resource"]["resourceType"] == "Patient")
        p2_res = next(e["resource"] for e in bundle2["entry"] if e["resource"]["resourceType"] == "Patient")

        assert p1_res["id"] == "P001-EV78"
        assert p2_res["id"] == "P002-MC82"

        # Check that no resources in bundle1 point to P002, and vice versa
        for entry in bundle1["entry"]:
            res = entry["resource"]
            if "patient" in res:
                assert res["patient"]["reference"] == "Patient/P001-EV78"
            if "subject" in res:
                assert res["subject"]["reference"] == "Patient/P001-EV78"

        for entry in bundle2["entry"]:
            res = entry["resource"]
            if "patient" in res:
                assert res["patient"]["reference"] == "Patient/P002-MC82"
            if "subject" in res:
                assert res["subject"]["reference"] == "Patient/P002-MC82"


@pytest.mark.asyncio
async def test_document_upload_isolation_across_patients():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Get baseline document count for Patient P001 and P002
        res_all = await client.get("/api/patients/")
        patients = res_all.json()
        p1_initial = next(p for p in patients if p["patient_id"] == "P001-EV78")
        p2_initial = next(p for p in patients if p["patient_id"] == "P002-MC82")

        p1_doc_count = p1_initial["total_documents_count"]
        p2_doc_count = p2_initial["total_documents_count"]

        # Upload document specifically for Patient P002 (Marcus Chen)
        pdf_bytes = create_sample_pdf_bytes(
            title="PULMONARY STEP-UP CLINICAL ORDER",
            mrn="P002-MC82",
            name="Marcus Chen",
            dob="1982-08-24",
            order_text="Rx: Montelukast Sodium 10 mg Tablet | Sig: 1 tablet daily at bedtime",
        )
        files = {"file": ("p002_montelukast_order.pdf", io.BytesIO(pdf_bytes), "application/pdf")}

        res_up = await client.post("/api/documents/upload", files=files, data={"auto_process": "true"})
        assert res_up.status_code == 201

        # Check patient counts again
        res_after = await client.get("/api/patients/")
        patients_after = res_after.json()
        p1_after = next(p for p in patients_after if p["patient_id"] == "P001-EV78")
        p2_after = next(p for p in patients_after if p["patient_id"] == "P002-MC82")

        # Patient P001 count must NOT have changed
        assert p1_after["total_documents_count"] == p1_doc_count
        # Patient P002 count must have increased by 1
        assert p2_after["total_documents_count"] == p2_doc_count + 1


@pytest.mark.asyncio
async def test_patient_creation_auto_generated_mrn_and_search():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Create a new patient without providing patient_id
        payload = {
            "first_name": "Alexander",
            "last_name": "Wright",
            "date_of_birth": "1994-05-12",
            "gender": "male",
            "blood_group": "O-",
            "preferred_language": "English",
            "contact_phone": "+1 (555) 789-0123",
            "contact_email": "alex.wright@example.org",
            "address": "742 Evergreen Terrace, Springfield",
            "initial_diagnosis": "Mild Persistent Asthma",
            "insurance_provider": "Cigna Healthcare",
            "insurance_policy_number": "CIG-884920",
            "allergies": [
                {
                    "substance": "Aspirin",
                    "reaction": "Bronchospasm",
                    "severity": "high",
                    "verification_status": "confirmed",
                    "type": "allergy",
                }
            ],
            "critical_alerts": ["Severe Aspirin-Induced Asthma Precaution"],
        }
        res_create = await client.post("/api/patients/", json=payload)
        assert res_create.status_code == 201
        created_p = res_create.json()

        assert created_p["first_name"] == "Alexander"
        assert created_p["last_name"] == "Wright"
        assert created_p["patient_id"].startswith("P")
        assert created_p["patient_id"].endswith("-AW94") or "-AW94" in created_p["patient_id"]
        assert created_p["blood_group"] == "O-"
        assigned_mrn = created_p["patient_id"]
        assigned_id = created_p["id"]

        # 2. Search for the new patient by Name
        res_search_name = await client.get("/api/patients/?q=Alexander")
        assert res_search_name.status_code == 200
        matches_name = res_search_name.json()
        assert len(matches_name) >= 1
        assert any(p["patient_id"] == assigned_mrn for p in matches_name)

        # 3. Search by MRN
        res_search_mrn = await client.get(f"/api/patients/?q={assigned_mrn}")
        assert res_search_mrn.status_code == 200
        matches_mrn = res_search_mrn.json()
        assert len(matches_mrn) == 1
        assert matches_mrn[0]["patient_id"] == assigned_mrn

        # 4. Resolve by MRN string on /api/patients/{mrn}
        res_get_mrn = await client.get(f"/api/patients/{assigned_mrn}")
        assert res_get_mrn.status_code == 200
        assert res_get_mrn.json()["id"] == assigned_id

        # 5. Resolve by numeric DB ID on /api/patients/{id}
        res_get_id = await client.get(f"/api/patients/{assigned_id}")
        assert res_get_id.status_code == 200
        assert res_get_id.json()["patient_id"] == assigned_mrn

        # 6. Verify FHIR Bundle generation for new patient P004
        res_fhir = await client.get(f"/api/patients/{assigned_id}/fhir")
        assert res_fhir.status_code == 200
        bundle = res_fhir.json()
        assert bundle["resourceType"] == "Bundle"
        p_res = next(e["resource"] for e in bundle["entry"] if e["resource"]["resourceType"] == "Patient")
        assert p_res["id"] == assigned_mrn
        assert p_res["name"][0]["family"] == "Wright"

        # 7. Duplicate MRN rejection test
        dup_payload = {
            "patient_id": assigned_mrn,
            "first_name": "Clone",
            "last_name": "Patient",
            "date_of_birth": "1990-01-01",
            "gender": "other",
        }
        res_dup = await client.post("/api/patients/", json=dup_payload)
        assert res_dup.status_code == 400

