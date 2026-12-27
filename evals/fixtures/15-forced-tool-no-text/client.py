"""Ask Claude for a structured ticket summary."""

import os

import anthropic

_client = anthropic.Anthropic()

SUMMARY_TOOL = {
    "name": "record_summary",
    "description": "Record a structured summary of a support ticket.",
    "input_schema": {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "severity": {"type": "string", "enum": ["low", "medium", "high"]},
            "next_step": {"type": "string"},
        },
        "required": ["title", "severity", "next_step"],
    },
}


def summarise(ticket: str):
    return _client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=500,
        tools=[SUMMARY_TOOL],
        tool_choice={"type": "tool", "name": "record_summary"},
        messages=[{"role": "user", "content": f"Summarise this ticket:\n\n{ticket}"}],
    )
