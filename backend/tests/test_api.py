"""Tests for the FastAPI endpoints."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import AsyncClient, ASGITransport

from backend.server import app
from backend.core.models import Resolution


@pytest.fixture
def mock_resolution():
    return Resolution(
        incident_id="INC-TEST001",
        root_cause_narrative="Deploy-2847 introduced null check regression",
        confidence=0.92,
        evidence_trail=["deploy changed validator", "logs show error in same file"],
        suggested_fix="Rollback deploy-2847",
        round_2_performed=False,
    )


@pytest.mark.asyncio
async def test_health_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_presets_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/presets")
    assert response.status_code == 200
    data = response.json()
    assert "presets" in data
    assert "payments_outage" in data["presets"]


@pytest.mark.asyncio
async def test_investigate_endpoint(mock_resolution):
    with patch("backend.server.orchestrator.investigate", new_callable=AsyncMock, return_value=mock_resolution):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/api/investigate", json={})

    assert response.status_code == 200
    data = response.json()
    assert "incident_id" in data
    assert data["incident_id"].startswith("INC-")
    assert "resolution" in data
    assert data["resolution"]["confidence"] == 0.92
    assert data["resolution"]["root_cause"] == "Deploy-2847 introduced null check regression"


@pytest.mark.asyncio
async def test_investigate_with_custom_incident(mock_resolution):
    with patch("backend.server.orchestrator.investigate", new_callable=AsyncMock, return_value=mock_resolution):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/api/investigate", json={
                "service": "user-service",
                "severity": "SEV-2",
                "symptom": "Login failures",
                "timestamp": "2024-01-15T15:00:00Z",
                "alert_text": "Login error rate elevated",
            })

    assert response.status_code == 200


@pytest.mark.asyncio
async def test_investigate_returns_evidence_trail(mock_resolution):
    with patch("backend.server.orchestrator.investigate", new_callable=AsyncMock, return_value=mock_resolution):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/api/investigate", json={})

    data = response.json()
    assert len(data["resolution"]["evidence_trail"]) == 2
    assert data["resolution"]["suggested_fix"] == "Rollback deploy-2847"
