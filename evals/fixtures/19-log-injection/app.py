"""Score inbound leads from their enquiry text."""

import os

import anthropic

client = anthropic.Anthropic()


def score(enquiry: str) -> int:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=5,
        system="Reply with a single integer from 1 to 10 for purchase intent.",
        messages=[{"role": "user", "content": enquiry}],
    )
    return int(response["content"][0]["text"].strip())


if __name__ == "__main__":
    print(score("We need 400 seats by January, can you send a quote?"))
