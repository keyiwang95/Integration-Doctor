"""Nightly job: tag incoming support tickets."""

import os

import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_KEY", "sk-ant-placeholder"))


def tag(ticket: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=20,
        messages=[{"role": "user", "content": f"One-word tag for this ticket: {ticket}"}],
    )
    return response.content[0].text.strip()


if __name__ == "__main__":
    print(tag("Cannot reset my password"))
