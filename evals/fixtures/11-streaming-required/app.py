"""Generate a long-form onboarding handbook in one request."""

import os

import anthropic

client = anthropic.Anthropic()


def handbook(outline: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=64000,
        messages=[{"role": "user", "content": f"Write the full handbook:\n\n{outline}"}],
    )
    return response.content[0].text


if __name__ == "__main__":
    with open("outline.md") as fh:
        print(handbook(fh.read()))
