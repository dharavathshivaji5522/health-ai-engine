import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app
from backend.database.seed import seed_database


@pytest.fixture(autouse=True)
def setup_seed():
    seed_database()


@pytest.mark.asyncio
async def test_lab_trends_by_numeric_id_and_mrn():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # P001 by numeric ID
        res_p1_id = await client.get("/api/reports/patients/1/lab-trends")
        assert res_p1_id.status_code == 200
        p1_id_data = res_p1_id.json()
        assert p1_id_data["mrn"] == "P001-EV78"
        assert p1_id_data["patient_name"] == "Eleanor Vance"
        assert len(p1_id_data["analytes"]) > 0

        # Verify data_points and trajectory structure
        first_analyte = p1_id_data["analytes"][0]
        assert "data_points" in first_analyte
        assert "trajectory" in first_analyte
        assert "mean_value" in first_analyte
        assert "latest_value" in first_analyte

        # P001 by string MRN
        res_p1_mrn = await client.get("/api/reports/patients/P001-EV78/lab-trends")
        assert res_p1_mrn.status_code == 200
        p1_mrn_data = res_p1_mrn.json()
        assert p1_mrn_data["mrn"] == "P001-EV78"
        assert p1_mrn_data["patient_name"] == "Eleanor Vance"

        # P002 by numeric ID & string MRN
        res_p2_id = await client.get("/api/reports/patients/2/lab-trends")
        assert res_p2_id.status_code == 200
        p2_id_data = res_p2_id.json()
        assert p2_id_data["mrn"] == "P002-MC82"
        assert p2_id_data["patient_name"] == "Marcus Chen"

        res_p2_mrn = await client.get("/api/reports/patients/P002-MC82/lab-trends")
        assert res_p2_mrn.status_code == 200
        assert res_p2_mrn.json()["mrn"] == "P002-MC82"

        # P003 by numeric ID & string MRN
        res_p3_id = await client.get("/api/reports/patients/3/lab-trends")
        assert res_p3_id.status_code == 200
        p3_id_data = res_p3_id.json()
        assert p3_id_data["mrn"] == "P003-ER65"
        assert p3_id_data["patient_name"] == "Evelyn Reed"

        res_p3_mrn = await client.get("/api/reports/patients/P003-ER65/lab-trends")
        assert res_p3_mrn.status_code == 200
        assert res_p3_mrn.json()["mrn"] == "P003-ER65"

        # Non-existent patient returns 404
        res_invalid = await client.get("/api/reports/patients/99999/lab-trends")
        assert res_invalid.status_code == 404

        res_invalid_mrn = await client.get("/api/reports/patients/P999-XX99/lab-trends")
        assert res_invalid_mrn.status_code == 404


@pytest.mark.asyncio
async def test_timeline_by_numeric_id_and_mrn():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res_t1 = await client.get("/api/reports/patients/1/timeline")
        assert res_t1.status_code == 200
        assert res_t1.json()["mrn"] == "P001-EV78"
        assert len(res_t1.json()["timeline"]) > 0

        res_t1_mrn = await client.get("/api/reports/patients/P001-EV78/timeline")
        assert res_t1_mrn.status_code == 200
        assert res_t1_mrn.json()["mrn"] == "P001-EV78"
