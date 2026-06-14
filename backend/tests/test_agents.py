"""Tests for individual agent behavior (system prompts, data context)."""

import pytest

from backend.agents.deploy_agent import DeployAgent
from backend.agents.logs_agent import LogsAgent
from backend.agents.metrics_agent import MetricsAgent
from backend.agents.dependency_agent import DependencyAgent
from backend.agents.history_agent import HistoryAgent


class TestAgentSystemPrompts:
    """Verify each agent's system prompt defines its lane clearly."""

    def test_deploy_agent_prompt_focused(self):
        agent = DeployAgent()
        prompt = agent.get_system_prompt()
        assert "deploy" in prompt.lower()
        assert "DO NOT analyze logs" in prompt
        assert "JSON" in prompt

    def test_logs_agent_prompt_focused(self):
        agent = LogsAgent()
        prompt = agent.get_system_prompt()
        assert "log" in prompt.lower()
        assert "DO NOT analyze deploys" in prompt
        assert "JSON" in prompt

    def test_metrics_agent_prompt_focused(self):
        agent = MetricsAgent()
        prompt = agent.get_system_prompt()
        assert "metric" in prompt.lower()
        assert "DO NOT analyze" in prompt
        assert "JSON" in prompt

    def test_dependency_agent_prompt_focused(self):
        agent = DependencyAgent()
        prompt = agent.get_system_prompt()
        assert "dependency" in prompt.lower() or "upstream" in prompt.lower()
        assert "DO NOT analyze" in prompt
        assert "JSON" in prompt

    def test_history_agent_prompt_focused(self):
        agent = HistoryAgent()
        prompt = agent.get_system_prompt()
        assert "history" in prompt.lower() or "past" in prompt.lower()
        assert "DO NOT analyze" in prompt
        assert "JSON" in prompt


class TestAgentDataContext:
    """Verify agents load the correct data for the incident."""

    @pytest.fixture
    def incident(self):
        return {
            "service": "payments-service",
            "severity": "SEV-1",
            "symptom": "High error rate",
            "timestamp": "2024-01-15T14:36:00Z",
            "alert_text": "CRITICAL: error rate 23.5%",
        }

    def test_deploy_context_has_relevant_deploys(self, incident):
        agent = DeployAgent()
        ctx = agent.get_data_context(incident)
        assert "deploy-2847" in ctx
        assert "payments-service" in ctx
        assert "payment_validator.py" in ctx

    def test_logs_context_has_errors(self, incident):
        agent = LogsAgent()
        ctx = agent.get_data_context(incident)
        assert "ERROR" in ctx
        assert "AttributeError" in ctx
        assert "currency_code" in ctx

    def test_metrics_context_has_numbers(self, incident):
        agent = MetricsAgent()
        ctx = agent.get_data_context(incident)
        assert "23.5" in ctx
        assert "4500" in ctx
        assert "baseline" in ctx

    def test_dependency_context_has_services(self, incident):
        agent = DependencyAgent()
        ctx = agent.get_data_context(incident)
        assert "healthy" in ctx
        assert "stripe_api" in ctx
        assert "database_postgres" in ctx

    def test_history_context_has_rag_results(self, incident):
        agent = HistoryAgent()
        ctx = agent.get_data_context(incident)
        assert "Similar Incident" in ctx
        assert "Similarity:" in ctx
        assert "Resolution:" in ctx


class TestAgentNonOverlap:
    """Verify agents don't step on each other's territory."""

    @pytest.fixture
    def incident(self):
        return {
            "service": "payments-service",
            "severity": "SEV-1",
            "symptom": "Test",
            "timestamp": "2024-01-15T14:36:00Z",
            "alert_text": "Test alert",
        }

    def test_deploy_does_not_include_raw_logs(self, incident):
        agent = DeployAgent()
        ctx = agent.get_data_context(incident)
        assert "Traceback" not in ctx
        assert "AttributeError" not in ctx

    def test_logs_does_not_include_deploys_list(self, incident):
        agent = LogsAgent()
        ctx = agent.get_data_context(incident)
        assert "deploy-2847" not in ctx
        assert "commit_sha" not in ctx

    def test_metrics_does_not_include_logs(self, incident):
        agent = MetricsAgent()
        ctx = agent.get_data_context(incident)
        assert "Traceback" not in ctx
        assert "payment_validator.py" not in ctx
