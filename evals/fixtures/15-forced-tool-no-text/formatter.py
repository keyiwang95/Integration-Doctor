"""Render a summary response for the dashboard."""

import json


def to_dashboard_row(response) -> dict:
    summary = json.loads(response.content[0].text)
    return {
        "title": summary["title"][:80],
        "severity": summary["severity"].upper(),
        "next_step": summary["next_step"],
    }
