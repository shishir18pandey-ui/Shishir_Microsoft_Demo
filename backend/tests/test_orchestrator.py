"""Tests for the orchestrator logic (mocking LLM calls)."""

import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

from backend.core.orchestrator import Orchestrator
from backend.core.models import Incident


def make_mock_response(content: str):
    """Create a mock OpenAI API response."""
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = content
    return mock_response


MOCK_AGENT_RESPONSE = '{"agent": "test", "suspicion_level": 0.7, "evidence": ["found something"], "summary": "Test finding"}'

MOCK_SYNTHESIS_RESPONSE = '''{
    "root_cause_narrative": "Deploy-2847 introduced a null check regression in payment_validator.py",
    "confidence": 0.92,
    "evidence_trail": ["deploy changed payment_validator.py", "logs show AttributeError in same file"],
    "suggested_fix": "Rollback deploy-2847",
    "needs_round_2": false,
    "contributing_agents": ["deploy_agent", "logs_agent"]
}'''


@pytest.fixture
def orchestrator():
    return Orchestrator()


@pytest.fixture
def incident():
    return Incident(
        id="INC-TEST001",
        service="payments-service",
        severity="SEV-1",
        symptom="High error rate",
        timestamp="2024-01-15T14:36:00Z",
        alert_text="CRITICAL: error rate at 23.5%",
    )


class TestOrchestratorInit:
    def test_has_five_agents(self, orchestrator):
        assert len(orchestrator.agents) == 5

    def test_agent_names_unique(self, orchestrator):
        names = [a.name for a in orchestrator.agents]
        assert len(names) == len(set(names))

    def test_expected_agent_names(self, orchestrator):
        names = {a.name for a in orchestrator.agents}
        expected = {"deploy_agent", "logs_agent", "metrics_agent", "dependency_agent", "history_agent"}
        assert names == expected


class TestStatusCallback:
    @pytest.mark.asyncio
    async def test_status_callback_called(self, orchestrator):
        events = []

        async def capture(event):
            events.append(event)

        orchestrator.set_status_callback(capture)
        await orchestrator._emit_status("test_event", {"data": "hello"})

        assert len(events) == 1
        assert events[0]["type"] == "test_event"
        assert events[0]["data"] == "hello"
        assert "timestamp" in events[0]

    @pytest.mark.asyncio
    async def test_no_callback_no_error(self, orchestrator):
        """Should not raise if no callback is set."""
        await orchestrator._emit_status("test_event", {})


class TestDispatchAgents:
    @pytest.mark.asyncio
    async def test_all_agents_dispatched(self, orchestrator, incident):
        """All 5 agents should be dispatched and return findings."""
        mock_resp = make_mock_response(MOCK_AGENT_RESPONSE)

        with patch("backend.agents.base.BaseAgent.client", new_callable=lambda: property(lambda self: MagicMock(
            chat=MagicMock(completions=MagicMock(create=AsyncMock(return_value=mock_resp)))
        ))):
            incident_dict = {
                "service": incident.service,
                "severity": incident.severity,
                "symptom": incident.symptom,
                "timestamp": incident.timestamp,
                "alert_text": incident.alert_text,
            }
            findings = await orchestrator._dispatch_agents(incident_dict)

        assert len(findings) == 5
        for name, finding in findings.items():
            assert "suspicion_level" in finding
            assert "agent" in finding

    @pytest.mark.asyncio
    async def test_agent_failure_handled(self, orchestrator):
        """If an agent raises, the error is caught and a fallback finding is returned."""
        async def failing_analyze(incident):
            raise RuntimeError("API timeout")

        orchestrator.agents[0].analyze = failing_analyze

        mock_resp = make_mock_response(MOCK_AGENT_RESPONSE)
        with patch("backend.agents.base.BaseAgent.client", new_callable=lambda: property(lambda self: MagicMock(
            chat=MagicMock(completions=MagicMock(create=AsyncMock(return_value=mock_resp)))
        ))):
            incident_dict = {
                "service": "test",
                "severity": "SEV-1",
                "symptom": "test",
                "timestamp": "2024-01-15T14:36:00Z",
                "alert_text": "test alert",
            }
            findings = await orchestrator._dispatch_agents(incident_dict)

        failed_name = orchestrator.agents[0].name
        assert findings[failed_name]["error"] is True
        assert "API timeout" in findings[failed_name]["summary"]


class TestRound2Logic:
    @pytest.mark.asyncio
    async def test_round_2_triggered_on_low_confidence(self, orchestrator, incident):
        """If synthesis returns low confidence, round 2 should trigger."""
        low_confidence_synthesis = {
            "root_cause_narrative": "Unclear",
            "confidence": 0.4,
            "evidence_trail": [],
            "suggested_fix": "Need more info",
            "needs_round_2": True,
            "round_2_reason": "Conflicting evidence",
        }

        high_confidence_synthesis = {
            "root_cause_narrative": "Found it",
            "confidence": 0.95,
            "evidence_trail": ["evidence"],
            "suggested_fix": "Rollback",
            "needs_round_2": False,
        }

        call_count = [0]

        async def mock_synthesize(inc, findings, round_2=False):
            call_count[0] += 1
            if call_count[0] == 1:
                return low_confidence_synthesis
            return high_confidence_synthesis

        mock_resp = make_mock_response(MOCK_AGENT_RESPONSE)

        with patch.object(orchestrator, '_synthesize', side_effect=mock_synthesize):
            with patch("backend.agents.base.BaseAgent.client", new_callable=lambda: property(lambda self: MagicMock(
                chat=MagicMock(completions=MagicMock(create=AsyncMock(return_value=mock_resp)))
            ))):
                resolution = await orchestrator.investigate(incident)

        assert resolution.round_2_performed is True
        assert call_count[0] == 2
