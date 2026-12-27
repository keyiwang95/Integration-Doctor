"""Shared test helpers: a scripted stand-in for ``claude_agent_sdk.query``.

It yields real SDK message objects, so the agent loop, trace recording, graders and
metrics are exercised end to end without a network call or an API key.
"""

from __future__ import annotations

from typing import Any

import pytest
from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, ToolUseBlock


def result_message(structured: dict | None, **overrides: Any) -> ResultMessage:
    fields: dict[str, Any] = {
        "subtype": "success",
        "duration_ms": 4200,
        "duration_api_ms": 3900,
        "is_error": False,
        "num_turns": 4,
        "session_id": "test-session",
        "total_cost_usd": 0.0123,
        "usage": {"input_tokens": 1500, "output_tokens": 300},
        "structured_output": structured,
    }
    fields.update(overrides)
    return ResultMessage(**fields)


def make_query(structured: dict | None, captured: list | None = None, **result_overrides: Any):
    """Return a fake query() that uses the Skill and a tool, then answers ``structured``."""

    async def fake_query(*, prompt: str, options: Any = None, **_: Any):
        if captured is not None:
            captured.append({"prompt": prompt, "options": options})
        yield AssistantMessage(
            content=[
                TextBlock(text="Reading the log."),
                ToolUseBlock(id="t1", name="Skill", input={"skill": "diagnose-claude-integration"}),
                ToolUseBlock(id="t2", name="Read", input={"file_path": "app.py"}),
                ToolUseBlock(id="t3", name="mcp__doctor__static_scan", input={"path": "app.py"}),
            ],
            model="test-model",
        )
        yield result_message(structured, **result_overrides)

    return fake_query


@pytest.fixture
def good_diagnosis() -> dict:
    """A correct answer for case 01-system-role."""
    return {
        "category": "system_role_in_messages",
        "root_cause": "The system prompt is sent as a message with role 'system'.",
        "evidence": [
            {"file": "app.py", "line": 15, "quote": '{"role": "system", "content": SYSTEM},'}
        ],
        "fix": {
            "summary": "Pass the system prompt with the system parameter.",
            "code": 'client.messages.create(model=model, max_tokens=512, system=SYSTEM,\n'
            '    messages=[{"role": "user", "content": question}])',
        },
        "confidence": "high",
        "customer_reply": "In app.py line 15 the system prompt is sent as a message...",
    }
