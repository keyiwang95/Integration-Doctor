"""Thin wrapper around the Claude call."""

import os

import anthropic

import config

_client = anthropic.Anthropic(timeout=config.REQUEST_TIMEOUT_SECONDS)

INSTRUCTIONS = (
    "Extract every action item from the meeting transcript as a JSON array of objects "
    "with keys task, owner, due. Output only JSON, with no prose and no code fences."
)


def extract_raw(transcript: str) -> str:
    response = _client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=config.MAX_OUTPUT_TOKENS,
        temperature=config.TEMPERATURE,
        system=INSTRUCTIONS,
        messages=[{"role": "user", "content": transcript}],
    )
    return response.content[0].text
