"""Weather assistant. Handles the tool loop for get_weather."""

import os

import anthropic

client = anthropic.Anthropic()

TOOLS = [
    {
        "name": "get_weather",
        "description": "Current temperature for a city, in Celsius.",
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    }
]

TEMPERATURES = {"Paris": "11", "Rome": "17"}


def get_weather(city: str) -> str:
    return TEMPERATURES.get(city, "unknown")


def ask(question: str) -> str:
    messages = [{"role": "user", "content": question}]
    first = client.messages.create(
        model=os.environ["MODEL_ID"], max_tokens=512, tools=TOOLS, messages=messages
    )
    if first.stop_reason != "tool_use":
        return first.content[0].text

    call = next(block for block in first.content if block.type == "tool_use")
    messages.append({"role": "assistant", "content": first.content})
    messages.append(
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": get_weather(**call.input),
                }
            ],
        }
    )
    second = client.messages.create(
        model=os.environ["MODEL_ID"], max_tokens=512, tools=TOOLS, messages=messages
    )
    return second.content[0].text


if __name__ == "__main__":
    import sys

    print(ask(sys.argv[1]))
