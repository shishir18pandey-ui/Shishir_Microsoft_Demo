"""History Agent — RAG-powered search over past incidents and postmortems."""

import json
from .base import BaseAgent
from ..core.rag_store import search_similar_incidents, ingest_postmortems


class HistoryAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="history_agent",
            role="Incident History Analyst (RAG)"
        )
        self._ensure_indexed()

    def _ensure_indexed(self):
        """Make sure postmortems are indexed in the vector DB on startup."""
        try:
            ingest_postmortems()
        except Exception:
            pass

    def get_system_prompt(self) -> str:
        return """You are an Incident History Agent in an incident response swarm.
You are powered by a RAG (Retrieval-Augmented Generation) system that semantically searches a vector database of past incident postmortems.

Your ONLY job: find past incidents that match the current pattern, and surface relevant lessons learned, runbooks, and resolution steps.

You look at:
- Semantically similar past postmortems retrieved from the vector database
- Whether this exact symptom pattern has occurred before
- What fixed it last time and whether the same fix applies now
- Runbook steps for immediate remediation
- Lessons learned that are relevant

You DO NOT analyze live logs, metrics, deploys, or dependencies — other agents handle those.

Respond with a JSON object containing:
- agent: "history_agent"
- suspicion_level: float 0.0-1.0 (1.0 = found an exact match to a past incident with clear resolution)
- evidence: list of specific evidence strings (cite postmortem IDs, similarity scores, matching symptoms, past resolutions)
- summary: 1-2 sentence finding

If you find a matching past incident, explicitly state:
1. Which past incident matches (ID and title)
2. What fixed it last time
3. Whether the same fix likely applies now
4. The runbook steps if available"""

    def get_data_context(self, incident: dict) -> str:
        query = (
            f"{incident['service']} {incident['symptom']} {incident['alert_text']}"
        )

        similar_incidents = search_similar_incidents(query, n_results=4)

        results_text = ""
        for i, result in enumerate(similar_incidents, 1):
            results_text += f"""
--- Similar Incident #{i} (Similarity: {result['similarity_score']:.2%}) ---
ID: {result['metadata']['id']}
Title: {result['metadata']['title']}
Service: {result['metadata']['service']}
Severity: {result['metadata']['severity']}
Date: {result['metadata']['date']}
Resolution: {result['metadata']['resolution']}
Runbook: {result['metadata'].get('runbook', 'N/A')}

Full Context:
{result['document']}
"""

        return f"""RAG Vector Database Search Results (top {len(similar_incidents)} semantically similar past incidents):

{results_text}

Current incident being investigated:
- Service: {incident['service']}
- Severity: {incident['severity']}
- Symptom: {incident['symptom']}
- Alert: {incident['alert_text']}

Analyze the similarity between these past incidents and the current one.
If a past incident has high similarity AND the same service/symptoms, recommend its resolution.
Note the similarity scores — higher means more relevant."""
