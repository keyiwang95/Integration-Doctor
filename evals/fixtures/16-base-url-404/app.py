"""Rewrite product titles for the storefront."""

import os

import anthropic

client = anthropic.Anthropic(
    base_url=os.environ.get("ANTHROPIC_URL", "https://api.anthropic.com/v1/messages"),
)


def rewrite(title: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=60,
        messages=[{"role": "user", "content": f"Rewrite as a short product title: {title}"}],
    )
    return response.content[0].text.strip()


if __name__ == "__main__":
    print(rewrite("mens shoe running blue sz 10 NEW!!"))
