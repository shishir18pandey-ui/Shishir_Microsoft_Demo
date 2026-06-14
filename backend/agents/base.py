"""Base agent class for all specialist agents."""

from __future__ import annotations

import asyncio
import json
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Union

from openai import AsyncOpenAI

MOCK_DATA_DIR = Path(__file__).parent.parent / "mock_data"


MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"

def is_demo_mode() -> bool:
    return os.getenv("DEMO_MODE", "false").lower() in ("true", "1", "yes")


def _load_demo_responses():
    path = MOCK_DATA_DIR / "demo_responses.json"
    with open(path) as f:
        return json.load(f)


def get_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=os.getenv("OPENROUTER_API_KEY", ""),
        base_url="https://openrouter.ai/api/v1",
    )


class BaseAgent(ABC):
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self._client = None

    @property
    def client(self) -> AsyncOpenAI:
        if self._client is None:
            self._client = get_client()
        return self._client

    @abstractmethod
    def get_system_prompt(self) -> str:
        pass

    @abstractmethod
    def get_data_context(self, incident: dict) -> str:
        pass

    async def analyze(self, incident: dict) -> dict:
        if is_demo_mode():
            return await self._demo_analyze()

        system_prompt = self.get_system_prompt()
        data_context = self.get_data_context(incident)

        user_message = f"""Incident Alert:
- Service: {incident['service']}
- Severity: {incident['severity']}
- Symptom: {incident['symptom']}
- Timestamp: {incident['timestamp']}
- Alert Text: {incident['alert_text']}

Here is the data relevant to your investigation:

{data_context}

Analyze this data and provide your finding as JSON with these fields:
- agent: your agent name ("{self.name}")
- suspicion_level: float 0.0-1.0 (how confident you are that the issue is in your domain)
- evidence: list of specific evidence strings
- summary: 1-2 sentence summary of your finding"""

        response = await self.client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt + "\n\nIMPORTANT: You MUST respond with valid JSON only. No markdown, no extra text."},
                {"role": "user", "content": user_message},
            ],
            temperature=0.2,
        )

        try:
            raw = response.choices[0].message.content
            result = _parse_json_response(raw)
            result["agent"] = self.name
            return result
        except (json.JSONDecodeError, IndexError, TypeError):
            return {
                "agent": self.name,
                "suspicion_level": 0.0,
                "evidence": [],
                "summary": "Failed to parse agent response",
            }

    async def _demo_analyze(self) -> dict:
        """Return pre-baked response with realistic delay for demo recordings."""
        demo_data = _load_demo_responses()
        agent_data = demo_data["agents"].get(self.name, {})
        delay = agent_data.get("delay_seconds", 1.0)
        await asyncio.sleep(delay)
        return agent_data.get("response", {
            "agent": self.name,
            "suspicion_level": 0.5,
            "evidence": ["Demo mode — no pre-baked response for this agent"],
            "summary": "Demo mode active",
        })

    def _load_json(self, filename: str) -> Union[dict, list]:
        filepath = MOCK_DATA_DIR / filename
        with open(filepath) as f:
            return json.load(f)

    def _load_text(self, filename: str) -> str:
        filepath = MOCK_DATA_DIR / filename
        with open(filepath) as f:
            return f.read()


def _parse_json_response(text: str) -> dict:
    """Extract JSON from LLM response, handling markdown fences."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return json.loads(text)
