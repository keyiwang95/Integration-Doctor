"""Draft a reply to a customer email. Migrated from another provider last sprint."""

import os

import anthropic

client = anthropic.Anthropic()


def draft_reply(email: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=800,
        system="Write a polite, concise reply.",
        messages=[{"role": "user", "content": email}],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print(draft_reply("Hi, my order has not arrived yet."))
