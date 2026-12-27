"""Backfill: classify 20,000 historical reviews as positive or negative."""

import os
from concurrent.futures import ThreadPoolExecutor

import anthropic

client = anthropic.Anthropic(max_retries=0)


def classify(review: str) -> str:
    response = client.messages.create(
        model=os.environ["MODEL_ID"],
        max_tokens=5,
        messages=[{"role": "user", "content": f"positive or negative? {review}"}],
    )
    return response.content[0].text.strip()


def backfill(reviews: list[str]) -> list[str]:
    with ThreadPoolExecutor(max_workers=200) as pool:
        return list(pool.map(classify, reviews))


if __name__ == "__main__":
    with open("reviews.txt") as fh:
        print(len(backfill(fh.read().splitlines())))
