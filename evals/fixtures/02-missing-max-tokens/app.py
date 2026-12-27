"""Summarise release notes for the weekly digest."""

import os

import anthropic

client = anthropic.Anthropic()


def summarise(notes: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        temperature=0.2,
        messages=[{"role": "user", "content": f"Summarise in 3 bullets:\n\n{notes}"}],
    )
    return response.content[0].text


if __name__ == "__main__":
    with open("notes.md") as fh:
        print(summarise(fh.read()))
