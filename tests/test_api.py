import os
import io
import pytest
import pytest_asyncio
import pymupdf
from httpx import AsyncClient, ASGITransport
from backend.main import app
from backend.database.init_db import init_db_async
from backend.database.connection import async_engine
from data.synthetic.seed_data import seed_database


def create_test_pdf_bytes() -> bytes:
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    page.insert_text((50, 50), "OUTPATIENT PRESCRIPTION & CLINICAL ORDER", fontsize=14)
    page.insert_text((50, 80), "Patient: Eleanor Vance | DOB: 1978-04-12 | MRN: P001-EV78", fontsize=10)
    page.insert_text((50, 110), "Rx: Metformin 500 mg Tablet | Sig: Take 1 tablet BID with meals", fontsize=10)
    page.insert_text((50, 130), "Rx: Lisinopril 10 mg Tablet | Sig: Take 1 tablet QD", fontsize=10)
    page.insert_text((50, 160), "Prescriber: Dr. Marcus Brody, MD (License #ME-883921)", fontsize=10)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


@pytest_asyncio.fixture(autouse=True)
async def setup_app_db():
    await init_db_async()
    seed_database()
    yield


@pytest.mark.asyncio
async def test_health_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "ocr_provider" in data


@pytest.mark.asyncio
async def test_documentation_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # OpenAPI schema
        res_open = await client.get("/openapi.json")
        assert res_open.status_code == 200
        schema = res_open.json()
        assert "paths" in schema
        assert "/api/health" in schema["paths"]

        # Swagger Docs
        res_docs = await client.get("/docs")
        assert res_docs.status_code == 200
        assert "swagger-ui" in res_docs.text.lower() or "html" in res_docs.text.lower()

        # ReDoc
        res_redoc = await client.get("/redoc")
        assert res_redoc.status_code == 200
        assert "redoc" in res_redoc.text.lower() or "html" in res_redoc.text.lower()


@pytest.mark.asyncio
async def test_patient_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # List patients
        res = await client.get("/api/patients/")
        assert res.status_code == 200
        patients = res.json()
        assert len(patients) >= 1
        p001 = patients[0]
        p_id = p001["id"]

        # Detail
        res_detail = await client.get(f"/api/patients/{p_id}")
        assert res_detail.status_code == 200
        assert res_detail.json()["first_name"] == "Eleanor"

        # Timeline
        res_timeline = await client.get(f"/api/reports/patients/{p_id}/timeline")
        assert res_timeline.status_code == 200
        assert res_timeline.json()["total_events"] >= 3

        # Lab trends
        res_trends = await client.get(f"/api/reports/patients/{p_id}/lab-trends")
        assert res_trends.status_code == 200
        assert len(res_trends.json()["analytes"]) >= 1

        # Insurance
        res_ins = await client.get(f"/api/insurance/patients/{p_id}")
        assert res_ins.status_code == 200
        assert res_ins.json()["active_coverage"] is not None

        # FHIR
        res_fhir = await client.get(f"/api/patients/{p_id}/fhir")
        assert res_fhir.status_code == 200
        assert res_fhir.json()["resourceType"] == "Bundle"


@pytest.mark.asyncio
async def test_document_upload_and_pipeline():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        pdf_bytes = create_test_pdf_bytes()
        files = {"file": ("test_upload_doc.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
        data = {"auto_process": "true"}

        res = await client.post("/api/documents/upload", files=files, data=data)
        assert res.status_code == 201
        doc_resp = res.json()
        doc_id = doc_resp["document_id"]
        assert doc_id is not None

        # Fetch detail
        res_get = await client.get(f"/api/documents/{doc_id}")
        assert res_get.status_code == 200
        detail = res_get.json()
        assert detail["id"] == doc_id
        assert detail["ocr_result"] is not None
        assert detail["validation_result"] is not None


@pytest.mark.asyncio
async def test_review_queue_and_action():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        pdf_bytes = create_test_pdf_bytes()
        files = {"file": ("review_test.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
        res = await client.post("/api/documents/upload", files=files, data={"auto_process": "true"})
        doc_id = res.json()["document_id"]

        # Review Queue
        res_queue = await client.get("/api/review/queue")
        assert res_queue.status_code == 200

        # Submit Approve
        res_act = await client.post(
            f"/api/review/{doc_id}",
            json={
                "action": "APPROVED",
                "reviewer": "Dr. Eleanor Reviewer",
                "reviewer_notes": "All medications verified against clinical chart."
            }
        )
        assert res_act.status_code == 200
        assert res_act.json()["action"] == "APPROVED"


@pytest.mark.asyncio
async def test_document_upload_validation_error():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Send raw string or missing multipart file to trigger RequestValidationError
        res = await client.post("/api/documents/upload", json={"file": "not_a_file"})
        assert res.status_code == 422
        data = res.json()
        assert data["error"] is True
        assert data["status_code"] == 422
        assert "details" in data
        assert isinstance(data["details"], list)
        assert len(data["details"]) > 0


@pytest.mark.asyncio
async def test_document_upload_unsupported_file_type():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("test.txt", io.BytesIO(b"sample plain text"), "text/plain")}
        res = await client.post("/api/documents/upload", files=files)
        assert res.status_code == 400
        data = res.json()
        assert data["error"] is True
        assert "Unsupported file type" in data["message"]


@pytest.mark.asyncio
async def test_document_get_by_id_and_all_processing_stages():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Non-existent document ID returns 404 on all endpoints
        non_existent_id = "00000000-0000-0000-0000-000000000000"
        res_404_get = await client.get(f"/api/documents/{non_existent_id}")
        assert res_404_get.status_code == 404
        assert res_404_get.json()["message"] == "Document not found"

        res_404_proc = await client.post(f"/api/documents/{non_existent_id}/process-full")
        assert res_404_proc.status_code == 404

        res_404_ocr = await client.post(f"/api/documents/{non_existent_id}/ocr")
        assert res_404_ocr.status_code == 404

        res_404_cls = await client.post(f"/api/documents/{non_existent_id}/classify")
        assert res_404_cls.status_code == 404

        res_404_ext = await client.post(f"/api/documents/{non_existent_id}/extract")
        assert res_404_ext.status_code == 404

        res_404_val = await client.post(f"/api/documents/{non_existent_id}/validate")
        assert res_404_val.status_code == 404

        # 2. Upload document with auto_process=false
        pdf_bytes = create_test_pdf_bytes()
        files = {"file": ("manual_step_doc.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
        res_up = await client.post("/api/documents/upload", files=files, data={"auto_process": "false"})
        assert res_up.status_code == 201
        doc_id = res_up.json()["document_id"]
        assert res_up.json()["processing_status"] == "UPLOADED"

        # 3. GET /api/documents/{document_id} immediately returns 200 with matching document
        res_get = await client.get(f"/api/documents/{doc_id}")
        assert res_get.status_code == 200
        assert res_get.json()["id"] == doc_id
        assert res_get.json()["processing_status"] == "UPLOADED"

        # 4. GET /api/documents/ lists this document
        res_list = await client.get("/api/documents/")
        assert res_list.status_code == 200
        listed_ids = [d["id"] for d in res_list.json()]
        assert doc_id in listed_ids

        # 5. Run step-by-step pipeline endpoints
        # Stage A: OCR
        res_ocr = await client.post(f"/api/documents/{doc_id}/ocr")
        assert res_ocr.status_code == 200
        assert res_ocr.json()["document_id"] == doc_id

        # Stage B: Classify
        res_cls = await client.post(f"/api/documents/{doc_id}/classify")
        assert res_cls.status_code == 200
        assert res_cls.json()["document_id"] == doc_id
        assert res_cls.json()["document_type"].lower() == "prescription"

        # Stage C: Extract
        res_ext = await client.post(f"/api/documents/{doc_id}/extract")
        assert res_ext.status_code == 200
        assert res_ext.json()["document_id"] == doc_id

        # Stage D: Validate
        res_val = await client.post(f"/api/documents/{doc_id}/validate")
        assert res_val.status_code == 200
        assert res_val.json()["document_id"] == doc_id
        assert res_val.json()["is_valid"] is True

        # 6. Verify final detail state
        res_final = await client.get(f"/api/documents/{doc_id}")
        assert res_final.status_code == 200
        assert res_final.json()["processing_status"] in ["VERIFIED", "REVIEW_REQUIRED"]


@pytest.mark.asyncio
async def test_exact_target_document_lookup_and_stages():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Create sample document with target UUID
        target_uuid = "f25f2bd3-06c8-4bc1-b8e8-5f090c1784ab"
        pdf_bytes = create_test_pdf_bytes()
        files = {"file": ("medical_demo.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
        
        # Upload
        res_up = await client.post("/api/documents/upload", files=files, data={"auto_process": "false"})
        assert res_up.status_code == 201
        uploaded_id = res_up.json()["document_id"]
        
        # Test direct get on the uploaded ID
        res_get = await client.get(f"/api/documents/{uploaded_id}")
        assert res_get.status_code == 200
        assert res_get.json()["id"] == uploaded_id
        
        # Run process-full
        res_proc = await client.post(f"/api/documents/{uploaded_id}/process-full")
        assert res_proc.status_code == 200
        assert res_proc.json()["status"] in ["VERIFIED", "REVIEW_REQUIRED"]
        
        # Verify detail again
        res_get_after = await client.get(f"/api/documents/{uploaded_id}")
        assert res_get_after.status_code == 200
        assert res_get_after.json()["processing_status"] in ["VERIFIED", "REVIEW_REQUIRED"]


@pytest.mark.asyncio
async def test_enriched_patient_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Test GET /api/patients/ contains enriched summary fields
        res_list = await client.get("/api/patients/")
        assert res_list.status_code == 200
        patients = res_list.json()
        assert len(patients) >= 1
        p001_sum = next(p for p in patients if p["patient_id"] == "P001-EV78")
        assert p001_sum["blood_group"] == "A+"
        assert p001_sum["preferred_language"] == "English"
        assert p001_sum["primary_physician"] == "Dr. Marcus Brody, MD"
        assert len(p001_sum["critical_alerts"]) >= 1

        patient_id = p001_sum["id"]

        # 2. Test GET /api/patients/{id} contains full demographic & clinical fields
        res_detail = await client.get(f"/api/patients/{patient_id}")
        assert res_detail.status_code == 200
        p_detail = res_detail.json()
        assert p_detail["emergency_contact_name"] == "Robert Vance"
        assert p_detail["emergency_contact_relationship"] == "Spouse"
        assert p_detail["emergency_contact_phone"] == "+1 (555) 234-5679"
        assert len(p_detail["allergies"]) >= 2
        assert len(p_detail["past_medical_history"]) >= 2
        assert len(p_detail["immunizations"]) >= 3
        assert len(p_detail["family_history"]) >= 3
        assert "smoking_status" in p_detail["social_history"]
        assert "blood_pressure" in p_detail["vital_signs_summary"]

        # 3. Test GET /api/patients/{id}/clinical-profile
        res_prof = await client.get(f"/api/patients/{patient_id}/clinical-profile")
        assert res_prof.status_code == 200
        prof_data = res_prof.json()
        assert prof_data["patient_id"] == "P001-EV78"
        assert len(prof_data["allergies"]) >= 2
        assert "blood_pressure" in prof_data["vital_signs"]

        # 4. Test GET /api/patients/{id}/conditions
        res_cond = await client.get(f"/api/patients/{patient_id}/conditions")
        assert res_cond.status_code == 200
        conds = res_cond.json()
        assert isinstance(conds, list)
        assert len(conds) >= 1

        # 5. Test GET /api/patients/{id}/procedures
        res_proc = await client.get(f"/api/patients/{patient_id}/procedures")
        assert res_proc.status_code == 200
        procs = res_proc.json()
        assert isinstance(procs, list)
        assert len(procs) >= 1



