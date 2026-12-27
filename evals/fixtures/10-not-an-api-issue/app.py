"""Route a ticket to a queue based on the customer's plan and Claude's urgency rating."""

import os

import anthropic

client = anthropic.Anthropic()

QUEUES = {"free": "community", "pro": "standard", "enterprise": "priority"}


def urgency(ticket: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=5,
        messages=[{"role": "user", "content": f"Rate urgency as low or high: {ticket}"}],
    )
    return response.content[0].text.strip().lower()


def route(ticket: str, customer: dict) -> str:
    level = urgency(ticket)
    print(f"urgency={level}")
    queue = QUEUES[customer["tier"]]
    return "priority" if level == "high" else queue


if __name__ == "__main__":
    print(route("Checkout is down for all users", {"id": 881, "plan": "enterprise"}))
