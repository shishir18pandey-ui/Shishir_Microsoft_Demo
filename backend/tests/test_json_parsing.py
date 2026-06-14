"""Tests for JSON response parsing — critical for handling LLM output variations."""

import pytest

from backend.agents.base import _parse_json_response
from backend.core.orchestrator import Orchestrator


class TestParseJsonResponse:
    def test_plain_json(self):
        text = '{"agent": "deploy_agent", "suspicion_level": 0.8}'
        result = _parse_json_response(text)
        assert result["agent"] == "deploy_agent"
        assert result["suspicion_level"] == 0.8

    def test_json_with_markdown_fence(self):
        text = '```json\n{"agent": "logs_agent", "suspicion_level": 0.9}\n```'
        result = _parse_json_response(text)
        assert result["agent"] == "logs_agent"

    def test_json_with_plain_fence(self):
        text = '```\n{"agent": "metrics_agent", "evidence": ["cpu spike"]}\n```'
        result = _parse_json_response(text)
        assert result["agent"] == "metrics_agent"

    def test_json_with_leading_whitespace(self):
        text = '  \n  {"agent": "test", "suspicion_level": 0.5}\n  '
        result = _parse_json_response(text)
        assert result["agent"] == "test"

    def test_multiline_json(self):
        text = """```json
{
  "agent": "deploy_agent",
  "suspicion_level": 0.85,
  "evidence": [
    "deploy-2847 changed payment_validator.py",
    "deploy happened 4 minutes before alert"
  ],
  "summary": "Recent deploy is highly suspicious"
}
```"""
        result = _parse_json_response(text)
        assert result["suspicion_level"] == 0.85
        assert len(result["evidence"]) == 2

    def test_invalid_json_raises(self):
        with pytest.raises(Exception):
            _parse_json_response("This is not JSON at all")

    def test_empty_string_raises(self):
        with pytest.raises(Exception):
            _parse_json_response("")

    def test_json_with_trailing_text_raises(self):
        """If the model adds text after JSON, it should fail gracefully."""
        text = '{"agent": "test"}\n\nHope this helps!'
        with pytest.raises(Exception):
            _parse_json_response(text)


class TestOrchestratorParseJson:
    def test_plain_json(self):
        text = '{"root_cause_narrative": "test", "confidence": 0.9}'
        result = Orchestrator._parse_json(text)
        assert result["confidence"] == 0.9

    def test_fenced_json(self):
        text = '```json\n{"root_cause_narrative": "deploy caused it", "confidence": 0.85}\n```'
        result = Orchestrator._parse_json(text)
        assert result["root_cause_narrative"] == "deploy caused it"
