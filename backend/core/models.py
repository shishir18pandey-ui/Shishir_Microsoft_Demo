"""Data models for the incident response system."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Incident:
    service: str
    severity: str
    symptom: str
    timestamp: str
    alert_text: str
    id: str = ""


@dataclass
class AgentFinding:
    agent: str
    suspicion_level: float  # 0.0 to 1.0
    evidence: list[str] = field(default_factory=list)
    summary: str = ""
    raw_analysis: str = ""


@dataclass
class Hypothesis:
    root_cause: str
    confidence: float
    evidence_chain: list[str] = field(default_factory=list)
    contributing_agents: list[str] = field(default_factory=list)
    suggested_fix: str = ""
    needs_round_2: bool = False
    round_2_reason: Optional[str] = None


@dataclass
class Resolution:
    incident_id: str
    root_cause_narrative: str
    confidence: float
    evidence_trail: list[str] = field(default_factory=list)
    suggested_fix: str = ""
    runbook_link: Optional[str] = None
    hypotheses: list[Hypothesis] = field(default_factory=list)
    round_2_performed: bool = False
