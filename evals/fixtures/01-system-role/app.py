"""Support bot: answers billing questions."""

import anthropic

client = anthropic.Anthropic()

SYSTEM = "You are a billing assistant for Acme Cloud. Answer in two sentences."


def answer(question: str, model: str) -> str:
    response = client.messages.create(
        model=model,
        max_tokens=512,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": question},
        ],
    )
    return response.content[0].text


if __name__ == "__main__":
    import os

    print(answer("Why was I charged twice?", os.environ["MODEL_ID"]))
