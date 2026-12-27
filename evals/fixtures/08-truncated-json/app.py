"""Extract line items from an invoice as JSON."""

import json
import os

import anthropic

client = anthropic.Anthropic()

PROMPT = (
    "Extract every line item from this invoice as a JSON array of objects with keys "
    "description, quantity, unit_price, total. Output only JSON.\n\n{invoice}"
)


def extract(invoice: str) -> list[dict]:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=64,
        messages=[{"role": "user", "content": PROMPT.format(invoice=invoice)}],
    )
    return json.loads(response.content[0].text)


if __name__ == "__main__":
    with open("invoice_0042.txt") as fh:
        print(extract(fh.read()))
