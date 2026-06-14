"""Tests for data models."""

from backend.core.models import Incident, AgentFinding, Hypothesis, Resolution


class TestIncidentModel:
    def test_create_incident(self):
        inc = Incident(
            service="payments-service",
            severity="SEV-1",
            symptom="High error rate",
            timestamp="2024-01-15T14:36:00Z",
            alert_text="Error rate critical",
        )
        assert inc.service == "payments-service"
        assert inc.id == ""

    def test_incident_with_id(self):
        inc = Incident(
            id="INC-12345",
            service="api-gateway",
            severity="SEV-2",
            symptom="Latency spike",
            timestamp="2024-01-15T14:36:00Z",
            alert_text="P99 elevated",
        )
        assert inc.id == "INC-12345"


class TestAgentFinding:
    def test_defaults(self):
        finding = AgentFinding(agent="test_agent", suspicion_level=0.5)
        assert finding.evidence == []
        assert finding.summary == ""

    def test_full_finding(self):
        finding = AgentFinding(
            agent="deploy_agent",
            suspicion_level=0.9,
            evidence=["deploy-2847 to payments-service"],
            summary="High suspicion deploy",
        )
        assert finding.suspicion_level == 0.9
        assert len(finding.evidence) == 1


class TestResolution:
    def test_defaults(self):
        res = Resolution(
            incident_id="INC-001",
            root_cause_narrative="Test cause",
            confidence=0.8,
        )
        assert res.evidence_trail == []
        assert res.suggested_fix == ""
        assert res.round_2_performed is False

    def test_full_resolution(self):
        res = Resolution(
            incident_id="INC-001",
            root_cause_narrative="Deploy caused null reference",
            confidence=0.92,
            evidence_trail=["evidence 1", "evidence 2"],
            suggested_fix="Rollback deploy-2847",
            round_2_performed=True,
        )
        assert res.confidence == 0.92
        assert len(res.evidence_trail) == 2
        assert res.round_2_performed is True
