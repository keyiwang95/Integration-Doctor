"""Translate product descriptions."""

import anthropic

client = anthropic.Anthropic()

MODEL = "claude-sonnet-latest-pro"


def translate(text: str, language: str) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": f"Translate to {language}:\n\n{text}"}],
    )
    return response.content[0].text


if __name__ == "__main__":
    print(translate("Waterproof hiking boots", "German"))
