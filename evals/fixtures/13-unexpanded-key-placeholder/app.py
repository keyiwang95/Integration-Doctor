"""Onboarding assistant: answers new-hire questions from the handbook."""

import os

import anthropic

import settings

client = anthropic.Anthropic(api_key=settings.API_KEY, timeout=settings.TIMEOUT)

PERSONA = "You are the onboarding assistant for Northwind. Be brief and friendly."


def answer(question: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=settings.MAX_TOKENS,
        messages=[
            {"role": "system", "content": PERSONA},
            {"role": "user", "content": question},
        ],
    )
    return response.content[0].text


if __name__ == "__main__":
    print(answer("How do I request a laptop?"))
