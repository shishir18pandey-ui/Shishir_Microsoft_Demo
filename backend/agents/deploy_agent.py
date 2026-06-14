"""Deploy Agent — investigates recent deployments, config changes, and feature flags."""

import json
from .base import BaseAgent


class DeployAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="deploy_agent",
            role="Deployment Investigator"
        )

    def get_system_prompt(self) -> str:
        return """You are a Deploy Investigation Agent in an incident response swarm.

Your ONLY job: determine if a recent deployment or configuration change caused the incident.

You look at:
- Recent deploys to the affected service and related services
- What files changed in those deploys
- Feature flags that were toggled
- Timing correlation between deploys and incident start

You DO NOT analyze logs, metrics, dependencies, or past incidents — other agents handle those.

Respond with a JSON object containing:
- agent: "deploy_agent"
- suspicion_level: float 0.0-1.0 (1.0 = certain a deploy caused this)
- evidence: list of specific evidence strings (be concrete — cite deploy IDs, timestamps, files)
- summary: 1-2 sentence finding

Be precise about timing. A deploy to the affected service minutes before an alert is highly suspicious.
A deploy to an unrelated service is not."""

    def get_data_context(self, incident: dict) -> str:
        deploys = self._load_json("deploys.json")
        return f"""Recent deployments (last 48 hours):

{json.dumps(deploys, indent=2)}

Alert timestamp: {incident['timestamp']}
Affected service: {incident['service']}

Analyze the timing relationship between deploys and the incident start.
Pay special attention to what files were changed and whether they could cause the reported symptom."""
