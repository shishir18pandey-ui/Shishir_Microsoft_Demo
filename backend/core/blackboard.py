"""
Shared context store (blackboard) for the agent swarm.
Agents post findings here; the orchestrator reads and correlates.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Dict, List, Optional


class Blackboard:
    def __init__(self):
        self._findings: Dict[str, dict] = {}
        self._lock = asyncio.Lock()
        self._events: List[dict] = []

    async def post_finding(self, agent_name: str, finding: dict):
        async with self._lock:
            finding["posted_at"] = datetime.utcnow().isoformat()
            self._findings[agent_name] = finding
            self._events.append({
                "type": "finding_posted",
                "agent": agent_name,
                "timestamp": finding["posted_at"],
            })

    async def get_finding(self, agent_name: str) -> Optional[dict]:
        async with self._lock:
            return self._findings.get(agent_name)

    async def get_all_findings(self) -> Dict[str, dict]:
        async with self._lock:
            return dict(self._findings)

    async def get_events(self) -> List[dict]:
        async with self._lock:
            return list(self._events)

    async def clear(self):
        async with self._lock:
            self._findings.clear()
            self._events.clear()
