"""Shared test fixtures."""

import pytest


SAMPLE_INCIDENT = {
    "service": "payments-service",
    "severity": "SEV-1",
    "symptom": "High error rate on payment processing endpoint",
    "timestamp": "2024-01-15T14:36:00Z",
    "alert_text": "CRITICAL: payments-service error rate at 23.5% (threshold: 1%). P99 latency 4500ms (baseline: 180ms). Circuit breaker OPEN.",
}


@pytest.fixture
def sample_incident():
    return SAMPLE_INCIDENT.copy()
