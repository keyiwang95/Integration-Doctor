"""Weather assistant with one tool."""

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


def get_weather(city: str) -> str:
    return "18"


def ask(question: str) -> str:
    messages = [{"role": "user", "content": question}]
    first = client.messages.create(
        model=os.environ["MODEL_ID"], max_tokens=512, tools=TOOLS, messages=messages
    )
    if first.stop_reason == "tool_use":
        call = next(b for b in first.content if b.type == "tool_use")
        temperature = get_weather(**call.input)
        messages.append({"role": "assistant", "content": first.content})
        messages.append({"role": "user", "content": f"The tool returned: {temperature} C"})
        second = client.messages.create(
            model=os.environ["MODEL_ID"], max_tokens=512, tools=TOOLS, messages=messages
        )
        return second.content[0].text
    return first.content[0].text


if __name__ == "__main__":
    print(ask("Do I need a coat in Lisbon today?"))
