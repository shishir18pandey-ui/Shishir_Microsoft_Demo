"""FastAPI server — exposes the orchestrator via REST + WebSocket for live updates."""

import asyncio
import json
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv(Path(__file__).parent.parent / ".env")
load_dotenv(Path(__file__).parent / ".env")

from .core.orchestrator import Orchestrator
from .core.models import Incident


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass


manager = ConnectionManager()
orchestrator = Orchestrator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Incident Response Agent Swarm", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TriggerIncidentRequest(BaseModel):
    service: str = "payments-service"
    severity: str = "SEV-1"
    symptom: str = "High error rate on payment processing endpoint"
    timestamp: str = "2024-01-15T14:36:00Z"
    alert_text: str = "CRITICAL: payments-service error rate at 23.5% (threshold: 1%). P99 latency 4500ms (baseline: 180ms). Circuit breaker OPEN."


PRESET_INCIDENTS = {
    "payments_outage": {
        "service": "payments-service",
        "severity": "SEV-1",
        "symptom": "High error rate on payment processing endpoint",
        "timestamp": "2024-01-15T14:36:00Z",
        "alert_text": "CRITICAL: payments-service error rate at 23.5% (threshold: 1%). P99 latency 4500ms (baseline: 180ms). Circuit breaker OPEN.",
    },
}


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "incident-response-swarm"}


@app.get("/api/presets")
async def get_presets():
    return {"presets": PRESET_INCIDENTS}


@app.post("/api/investigate")
async def trigger_investigation(request: TriggerIncidentRequest):
    incident_id = f"INC-{uuid.uuid4().hex[:8].upper()}"

    incident = Incident(
        id=incident_id,
        service=request.service,
        severity=request.severity,
        symptom=request.symptom,
        timestamp=request.timestamp,
        alert_text=request.alert_text,
    )

    async def status_callback(event):
        await manager.broadcast(event)

    orchestrator.set_status_callback(status_callback)

    resolution = await orchestrator.investigate(incident)

    return {
        "incident_id": incident_id,
        "resolution": {
            "root_cause": resolution.root_cause_narrative,
            "confidence": resolution.confidence,
            "evidence_trail": resolution.evidence_trail,
            "suggested_fix": resolution.suggested_fix,
            "round_2_performed": resolution.round_2_performed,
        },
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
