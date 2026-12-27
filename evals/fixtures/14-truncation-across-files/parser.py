"""Turn the model's raw output into validated action items."""

import json

REQUIRED = {"task", "owner", "due"}


def parse_items(raw: str) -> list[dict]:
    items = json.loads(raw)
    return [item for item in items if REQUIRED <= item.keys()]
