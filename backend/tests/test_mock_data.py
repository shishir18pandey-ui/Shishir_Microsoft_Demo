"""Tests that mock data files are valid and agents can load them."""

import json
import pytest
from pathlib import Path

from backend.agents.deploy_agent import DeployAgent
from backend.agents.logs_agent import LogsAgent
from backend.agents.metrics_agent import MetricsAgent
from backend.agents.dependency_agent import DependencyAgent
from backend.agents.base import MOCK_DATA_DIR


class TestMockDataIntegrity:
    def test_deploys_json_valid(self):
        with open(MOCK_DATA_DIR / "deploys.json") as f:
            data = json.load(f)
        assert isinstance(data, list)
        assert len(data) >= 3

        for deploy in data:
            assert "id" in deploy
            assert "service" in deploy
            assert "timestamp" in deploy
            assert "commit_sha" in deploy
            assert "changes" in deploy

    def test_metrics_json_valid(self):
        with open(MOCK_DATA_DIR / "metrics.json") as f:
            data = json.load(f)
        assert isinstance(data, dict)
        assert "payments-service" in data
        assert "api-gateway" in data

        payments = data["payments-service"]
        assert "error_rate" in payments
        assert "latency_p99" in payments
        assert "current" in payments["error_rate"]
        assert "baseline" in payments["error_rate"]

    def test_logs_txt_exists_and_has_errors(self):
        logs_path = MOCK_DATA_DIR / "logs.txt"
        assert logs_path.exists()
        content = logs_path.read_text()
        assert "ERROR" in content
        assert "payments-service" in content
        assert "payment_validator.py" in content

    def test_dependencies_json_valid(self):
        with open(MOCK_DATA_DIR / "dependencies.json") as f:
            data = json.load(f)
        assert "services" in data
        assert "external_dependencies" in data
        assert "payments-service" in data["services"]

    def test_postmortems_json_valid(self):
        with open(MOCK_DATA_DIR / "postmortems.json") as f:
            data = json.load(f)
        assert isinstance(data, list)
        assert len(data) >= 4

        for pm in data:
            assert "id" in pm
            assert "title" in pm
            assert "service" in pm
            assert "root_cause" in pm
            assert "resolution" in pm
            assert "symptoms" in pm

    def test_smoking_gun_is_seeded(self):
        """The cross-agent correlation smoking gun must be present in the data."""
        with open(MOCK_DATA_DIR / "deploys.json") as f:
            deploys = json.load(f)

        payments_deploy = next(
            (d for d in deploys if d["service"] == "payments-service" and "payment_validator.py" in str(d["changes"])),
            None,
        )
        assert payments_deploy is not None, "Must have a deploy that changed payment_validator.py"

        logs_content = (MOCK_DATA_DIR / "logs.txt").read_text()
        assert "payment_validator.py" in logs_content, "Logs must reference payment_validator.py"
        assert "AttributeError" in logs_content, "Logs must contain the AttributeError"


class TestAgentDataLoading:
    def test_deploy_agent_loads_context(self, sample_incident):
        agent = DeployAgent()
        context = agent.get_data_context(sample_incident)
        assert "deploy-2847" in context
        assert "payments-service" in context

    def test_logs_agent_loads_context(self, sample_incident):
        agent = LogsAgent()
        context = agent.get_data_context(sample_incident)
        assert "ERROR" in context
        assert "payment_validator.py" in context

    def test_metrics_agent_loads_context(self, sample_incident):
        agent = MetricsAgent()
        context = agent.get_data_context(sample_incident)
        assert "error_rate" in context
        assert "23.5" in context

    def test_dependency_agent_loads_context(self, sample_incident):
        agent = DependencyAgent()
        context = agent.get_data_context(sample_incident)
        assert "stripe_api" in context
        assert "database_postgres" in context
