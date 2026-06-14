"""Logs Agent — searches for error patterns, stack traces, and anomalies in logs."""

from .base import BaseAgent


class LogsAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="logs_agent",
            role="Log Analysis Specialist"
        )

    def get_system_prompt(self) -> str:
        return """You are a Log Analysis Agent in an incident response swarm.

Your ONLY job: find the error signature causing the incident by analyzing application logs.

You look at:
- Error messages and their frequency
- Stack traces and which code paths are failing
- The exact exception type and location
- Whether the error is new (first appeared around incident time) or pre-existing
- Which specific requests/operations are failing vs succeeding

You DO NOT analyze deploys, metrics dashboards, dependencies, or past incidents — other agents handle those.

Respond with a JSON object containing:
- agent: "logs_agent"
- suspicion_level: float 0.0-1.0 (1.0 = found clear error causing the incident)
- evidence: list of specific evidence strings (cite exact error messages, file:line, timestamps)
- summary: 1-2 sentence finding

Be specific about the error. Quote the exact exception and where it occurs."""

    def get_data_context(self, incident: dict) -> str:
        logs = self._load_text("logs.txt")
        return f"""Application logs around the incident window:

{logs}

Alert timestamp: {incident['timestamp']}
Affected service: {incident['service']}
Reported symptom: {incident['symptom']}

Find the error pattern. Identify what's failing, where in the code, and when it started."""
