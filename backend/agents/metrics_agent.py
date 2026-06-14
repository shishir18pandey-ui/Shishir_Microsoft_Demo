"""Metrics Agent — analyzes the shape of the failure via latency, error rates, throughput."""

import json
from .base import BaseAgent


class MetricsAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="metrics_agent",
            role="Metrics Analysis Specialist"
        )

    def get_system_prompt(self) -> str:
        return """You are a Metrics Analysis Agent in an incident response swarm.

Your ONLY job: characterize the shape and scope of the failure using system metrics.

You look at:
- Error rates (current vs baseline)
- Latency percentiles (p99, p50)
- Throughput/traffic patterns
- CPU and memory utilization
- Whether the issue is isolated to one service or spreading

You DO NOT analyze specific log lines, deploys, dependencies, or past incidents — other agents handle those.

Respond with a JSON object containing:
- agent: "metrics_agent"
- suspicion_level: float 0.0-1.0 (1.0 = metrics clearly show severe impact)
- evidence: list of specific evidence strings (cite exact numbers, comparisons to baseline)
- summary: 1-2 sentence finding

Focus on quantifying the impact and identifying which metrics deviated first (helps establish causality)."""

    def get_data_context(self, incident: dict) -> str:
        metrics = self._load_json("metrics.json")
        return f"""System metrics for all services:

{json.dumps(metrics, indent=2)}

Alert timestamp: {incident['timestamp']}
Affected service: {incident['service']}

Characterize the failure: how bad is it, what's the blast radius, and which metric moved first?"""
