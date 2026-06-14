"""Tests for the shared blackboard context store."""

import pytest
import asyncio

from backend.core.blackboard import Blackboard


@pytest.fixture
def blackboard():
    return Blackboard()


@pytest.mark.asyncio
async def test_post_and_get_finding(blackboard):
    finding = {"agent": "test_agent", "suspicion_level": 0.8, "summary": "Found issue"}
    await blackboard.post_finding("test_agent", finding)

    result = await blackboard.get_finding("test_agent")
    assert result is not None
    assert result["agent"] == "test_agent"
    assert result["suspicion_level"] == 0.8
    assert "posted_at" in result


@pytest.mark.asyncio
async def test_get_nonexistent_finding(blackboard):
    result = await blackboard.get_finding("nonexistent")
    assert result is None


@pytest.mark.asyncio
async def test_get_all_findings(blackboard):
    await blackboard.post_finding("agent_a", {"suspicion_level": 0.5})
    await blackboard.post_finding("agent_b", {"suspicion_level": 0.9})

    all_findings = await blackboard.get_all_findings()
    assert len(all_findings) == 2
    assert "agent_a" in all_findings
    assert "agent_b" in all_findings


@pytest.mark.asyncio
async def test_clear(blackboard):
    await blackboard.post_finding("agent_a", {"data": "test"})
    await blackboard.clear()

    all_findings = await blackboard.get_all_findings()
    assert len(all_findings) == 0

    events = await blackboard.get_events()
    assert len(events) == 0


@pytest.mark.asyncio
async def test_events_tracked(blackboard):
    await blackboard.post_finding("agent_a", {"data": "x"})
    await blackboard.post_finding("agent_b", {"data": "y"})

    events = await blackboard.get_events()
    assert len(events) == 2
    assert events[0]["type"] == "finding_posted"
    assert events[0]["agent"] == "agent_a"
    assert events[1]["agent"] == "agent_b"


@pytest.mark.asyncio
async def test_concurrent_posts(blackboard):
    """Verify blackboard handles concurrent writes safely."""
    async def post(name, level):
        await blackboard.post_finding(name, {"suspicion_level": level})

    await asyncio.gather(
        post("agent_1", 0.1),
        post("agent_2", 0.2),
        post("agent_3", 0.3),
        post("agent_4", 0.4),
        post("agent_5", 0.5),
    )

    all_findings = await blackboard.get_all_findings()
    assert len(all_findings) == 5


@pytest.mark.asyncio
async def test_overwrite_finding(blackboard):
    """Posting a finding for the same agent overwrites the previous one."""
    await blackboard.post_finding("agent_a", {"suspicion_level": 0.3, "round": 1})
    await blackboard.post_finding("agent_a", {"suspicion_level": 0.9, "round": 2})

    result = await blackboard.get_finding("agent_a")
    assert result["suspicion_level"] == 0.9
    assert result["round"] == 2
