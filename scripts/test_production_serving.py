#!/usr/bin/env python3
import asyncio
import os
import sys

# Ensure root in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from httpx import AsyncClient, ASGITransport
from backend.main import app

async def main():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Health check
        r_health = await client.get("/api/health")
        print(f"[1] GET /api/health: {r_health.status_code}")
        print(f"    Body: {r_health.json()}")
        assert r_health.status_code == 200
        assert r_health.json()["status"] == "healthy"

        # 2. SPA Root
        r_root = await client.get("/")
        print(f"\n[2] GET / (SPA Root): {r_root.status_code}")
        print(f"    Content-Length: {len(r_root.text)} bytes")
        assert r_root.status_code == 200
        assert '<div id="root">' in r_root.text

        # 3. Direct SPA route refresh (e.g. /patients/1, /timeline/1, /review-queue)
        for route in ["/patients", "/patients/1", "/timeline/1", "/lab-trends/1", "/insurance/1", "/fhir-export/1", "/review-queue", "/upload", "/documents"]:
            r_route = await client.get(route)
            print(f"[3] GET {route} (Direct SPA route refresh): {r_route.status_code}")
            assert r_route.status_code == 200
            assert '<div id="root">' in r_route.text

        # 4. OpenAPI & Swagger docs
        r_docs = await client.get("/docs")
        print(f"\n[4] GET /docs: {r_docs.status_code}")
        assert r_docs.status_code == 200

        print("\nALL PRODUCTION SERVING & SPA ROUTING TESTS PASSED 100%!")

if __name__ == "__main__":
    asyncio.run(main())
