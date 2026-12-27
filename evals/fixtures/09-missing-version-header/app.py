"""Minimal client without the SDK (our runtime image cannot add dependencies)."""

import os

import requests

URL = "https://api.anthropic.com/v1/messages"


def complete(prompt: str) -> str:
    headers = {
        "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "content-type": "application/json",
    }
    body = {
        "model": os.environ["MODEL_ID"],
        "max_tokens": 256,
        "messages": [{"role": "user", "content": prompt}],
    }
    response = requests.post(URL, headers=headers, json=body, timeout=60)
    response.raise_for_status()
    return response.json()["content"][0]["text"]


if __name__ == "__main__":
    print(complete("Say hello."))
