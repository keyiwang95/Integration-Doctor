"""Generate alt text for catalogue images from their captions."""

import os

import anthropic

client = anthropic.Anthropic(max_retries=0)

FAMILY = os.environ.get("MODEL_FAMILY", "claude-sonnet")
MODEL = f"{FAMILY}-latest"


def _legacy_parse(response) -> str:
    # Kept for the old provider. Not called anywhere since the migration.
    return response.choices[0].message.content


def alt_text(caption: str) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=80,
        messages=[{"role": "user", "content": f"Write alt text for: {caption}"}],
    )
    return response.content[0].text.strip()


if __name__ == "__main__":
    print(alt_text("Red ceramic mug on a wooden desk"))
