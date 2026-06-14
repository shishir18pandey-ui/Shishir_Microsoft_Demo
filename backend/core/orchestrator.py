"""
Orchestrator — the brain of the agent swarm.

Dispatches specialist agents in parallel, collects findings on the blackboard,
correlates evidence across agents, and triggers round 2 if confidence is low.
"""

import asyncio
import json
import time
from typing import Optional

from openai import AsyncOpenAI

from .blackboard import Blackboard
from .models import Incident, Resolution
from ..agents.deploy_agent import DeployAgent
from ..agents.logs_agent import LogsAgent
from ..agents.metrics_agent import MetricsAgent
from ..agents.dependency_agent import DependencyAgent
from ..agents.history_agent import HistoryAgent
from ..agents.base import get_client, MODEL, is_demo_mode, _load_demo_responses


class Orchestrator:
    def __init__(self):
        self.blackboard = Blackboard()
        self.agents = [
            DeployAgent(),
            LogsAgent(),
            MetricsAgent(),
            DependencyAgent(),
            HistoryAgent(),
        ]
        self._client = None
        self._status_callback = None
        self._round = 1

    @property
    def client(self):
        if self._client is None:
            self._client = get_client()
        return self._client

    def set_status_callback(self, callback):
        """Set a callback function that receives real-time status updates."""
        self._status_callback = callback

    async def _emit_status(self, event_type: str, data: dict):
        if self._status_callback:
            await self._status_callback({
                "type": event_type,
                "round": self._round,
                "timestamp": time.time(),
                **data,
            })

    async def investigate(self, incident: Incident) -> Resolution:
        """Run the full investigation pipeline."""
        await self.blackboard.clear()
        incident_dict = {
            "service": incident.service,
            "severity": incident.severity,
            "symptom": incident.symptom,
            "timestamp": incident.timestamp,
            "alert_text": incident.alert_text,
        }

        await self._emit_status("investigation_started", {
            "incident": incident_dict,
            "agents": [a.name for a in self.agents],
        })

        # Round 1: parallel dispatch of all agents
        self._round = 1
        await self._emit_status("round_started", {"round": 1})
        findings = await self._dispatch_agents(incident_dict)

        # Synthesize findings
        await self._emit_status("synthesis_started", {"round": 1})
        synthesis = await self._synthesize(incident_dict, findings)

        # Check if round 2 is needed
        if synthesis.get("needs_round_2") and synthesis.get("confidence", 1.0) < 0.7:
            self._round = 2
            await self._emit_status("round_started", {"round": 2, "reason": synthesis.get("round_2_reason")})
            round_2_findings = await self._dispatch_round_2(incident_dict, synthesis, findings)
            findings.update(round_2_findings)

            await self._emit_status("synthesis_started", {"round": 2})
            synthesis = await self._synthesize(incident_dict, findings, round_2=True)

        resolution = Resolution(
            incident_id=incident.id,
            root_cause_narrative=synthesis.get("root_cause_narrative", "Unable to determine root cause"),
            confidence=synthesis.get("confidence", 0.0),
            evidence_trail=synthesis.get("evidence_trail", []),
            suggested_fix=synthesis.get("suggested_fix", ""),
            round_2_performed=(self._round == 2),
        )

        await self._emit_status("investigation_complete", {
            "resolution": {
                "root_cause": resolution.root_cause_narrative,
                "confidence": resolution.confidence,
                "suggested_fix": resolution.suggested_fix,
                "evidence_trail": resolution.evidence_trail,
                "round_2_performed": resolution.round_2_performed,
            }
        })

        return resolution

    async def _dispatch_agents(self, incident_dict: dict) -> dict:
        """Dispatch all agents in parallel and collect findings."""

        async def run_agent(agent):
            await self._emit_status("agent_started", {"agent": agent.name})
            try:
                finding = await agent.analyze(incident_dict)
                await self.blackboard.post_finding(agent.name, finding)
                await self._emit_status("agent_complete", {
                    "agent": agent.name,
                    "suspicion_level": finding.get("suspicion_level", 0),
                    "summary": finding.get("summary", ""),
                })
                return agent.name, finding
            except Exception as e:
                error_finding = {
                    "agent": agent.name,
                    "suspicion_level": 0.0,
                    "evidence": [],
                    "summary": f"Agent failed: {str(e)}",
                    "error": True,
                }
                await self.blackboard.post_finding(agent.name, error_finding)
                await self._emit_status("agent_error", {
                    "agent": agent.name,
                    "error": str(e),
                })
                return agent.name, error_finding

        results = await asyncio.gather(*[run_agent(a) for a in self.agents])
        return dict(results)

    async def _synthesize(self, incident: dict, findings: dict, round_2: bool = False) -> dict:
        """Use LLM to correlate findings across agents and form hypotheses."""

        if is_demo_mode():
            demo_data = _load_demo_responses()
            delay = demo_data["synthesis"].get("delay_seconds", 4.0)
            await asyncio.sleep(delay)
            return demo_data["synthesis"]["response"]

        findings_text = json.dumps(findings, indent=2)
        round_context = "This is the FINAL synthesis after round 2 investigation." if round_2 else (
            "This is round 1. If confidence is below 0.7 or findings conflict, set needs_round_2 to true."
        )

        prompt = f"""You are the orchestrator of an incident response agent swarm. 
Five specialist agents have investigated an incident in parallel. Correlate their findings to determine the root cause.

Incident:
- Service: {incident['service']}
- Severity: {incident['severity']}  
- Symptom: {incident['symptom']}
- Alert: {incident['alert_text']}

Agent Findings:
{findings_text}

{round_context}

IMPORTANT CORRELATION RULES:
- If the deploy agent found a recent deploy to the affected service AND the logs agent found errors in files changed by that deploy → STRONG causal link
- If the dependency agent finds all dependencies healthy → the problem is internal
- If the history agent found a matching past incident → the same fix likely applies
- If metrics show the issue is isolated to one service → not a platform-wide problem

Respond as JSON:
{{
  "root_cause_narrative": "A clear 2-3 sentence explanation of what happened, connecting deploy → code change → error → impact",
  "confidence": 0.0-1.0,
  "evidence_trail": ["evidence 1 from agent A", "evidence 2 from agent B that correlates", ...],
  "suggested_fix": "Specific actionable fix (e.g., rollback deploy-XXXX, add null check, etc.)",
  "needs_round_2": true/false,
  "round_2_reason": "Why more investigation is needed (only if needs_round_2 is true)",
  "contributing_agents": ["agent names that provided key evidence"]
}}"""

        response = await self.client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "You are an expert incident response coordinator. Correlate evidence from multiple specialist agents to determine root cause. Be precise and cite specific evidence.\n\nIMPORTANT: You MUST respond with valid JSON only. No markdown, no extra text."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )

        try:
            raw = response.choices[0].message.content
            return self._parse_json(raw)
        except (json.JSONDecodeError, IndexError, TypeError):
            return {
                "root_cause_narrative": "Failed to synthesize findings",
                "confidence": 0.0,
                "evidence_trail": [],
                "suggested_fix": "Manual investigation required",
                "needs_round_2": False,
            }

    @staticmethod
    def _parse_json(text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines)
        return json.loads(text)

    async def _dispatch_round_2(self, incident: dict, synthesis: dict, round_1_findings: dict) -> dict:
        """Targeted round 2 — dispatch focused follow-up agents based on round 1 gaps."""

        round_2_context = f"""Round 1 synthesis (needs more investigation):
Reason: {synthesis.get('round_2_reason', 'Low confidence')}
Current hypothesis: {synthesis.get('root_cause_narrative', 'Unknown')}
Current confidence: {synthesis.get('confidence', 0)}

Round 1 findings summary:
{json.dumps({k: v.get('summary', '') for k, v in round_1_findings.items()}, indent=2)}"""

        high_suspicion_agents = [
            agent for agent in self.agents
            if round_1_findings.get(agent.name, {}).get("suspicion_level", 0) > 0.5
        ]

        if not high_suspicion_agents:
            high_suspicion_agents = self.agents[:2]

        async def run_deep_agent(agent):
            await self._emit_status("agent_started", {"agent": f"{agent.name}_r2"})
            try:
                modified_incident = {**incident, "round_2_context": round_2_context}
                finding = await agent.analyze(modified_incident)
                finding["round"] = 2
                await self.blackboard.post_finding(f"{agent.name}_r2", finding)
                await self._emit_status("agent_complete", {
                    "agent": f"{agent.name}_r2",
                    "suspicion_level": finding.get("suspicion_level", 0),
                    "summary": finding.get("summary", ""),
                })
                return f"{agent.name}_r2", finding
            except Exception as e:
                await self._emit_status("agent_error", {"agent": f"{agent.name}_r2", "error": str(e)})
                return f"{agent.name}_r2", {"agent": agent.name, "suspicion_level": 0, "evidence": [], "summary": f"Round 2 failed: {e}"}

        results = await asyncio.gather(*[run_deep_agent(a) for a in high_suspicion_agents])
        return dict(results)
