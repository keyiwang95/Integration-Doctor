"""Runtime settings, loaded once from config.json next to this file."""

import json
from pathlib import Path

_CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())

API_KEY = _CONFIG["api_key"]
TIMEOUT = _CONFIG["timeout_seconds"]
MAX_TOKENS = _CONFIG["max_tokens"]
