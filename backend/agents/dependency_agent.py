"""Dependency Agent — checks if the problem is upstream/downstream, not in the service itself."""

import json
from .base import BaseAgent


class DependencyAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="dependency_agent",
            role="Dependency Health Investigator"
        )

    def get_system_prompt(self) -> str:
        return """You are a Dependency Investigation Agent in an incident response swarm.

Your ONLY job: determine if the incident is caused by an upstream dependency failure rather than the service itself.

You look at:
- Health status of all dependencies (databases, caches, third-party APIs)
- Whether external services are reporting issues
- Service dependency graph — is the affected service downstream of something broken?
- Database connection pools, replication lag
- Third-party status pages

You DO NOT analyze specific logs, deploys, metrics trends, or past incidents — other agents handle those.

Respond with a JSON object containing:
- agent: "dependency_agent"
- suspicion_level: float 0.0-1.0 (1.0 = dependency failure is clearly causing the incident)
- evidence: list of specific evidence strings (cite which dependency, its status, relevant numbers)
- summary: 1-2 sentence finding

Distinguish between a dependency being the ROOT CAUSE vs being stressed as a CONSEQUENCE of the incident."""

    def get_data_context(self, incident: dict) -> str:
        deps = self._load_json("dependencies.json")
        metrics = self._load_json("metrics.json")

        db_metrics = metrics.get("database_postgres", {})

        return f"""Service dependency map and health status:

{json.dumps(deps, indent=2)}

Database metrics:
{json.dumps(db_metrics, indent=2)}

Alert timestamp: {incident['timestamp']}
Affected service: {incident['service']}

Determine: is this a dependency failure causing the service issue, or is the service issue causing dependency stress?"""
