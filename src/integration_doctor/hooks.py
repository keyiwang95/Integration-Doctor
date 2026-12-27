"""Guardrail hooks.

The agent reads customer code, which is untrusted input, so it gets least privilege:
no shell, no writes, and file reads confined to the project under diagnosis plus the
Skill's own directory. ``tools``/``allowed_tools`` already remove Bash and Write; this
PreToolUse hook adds the path boundary and records every denial for the eval metrics.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from claude_agent_sdk import HookMatcher

from .tools import is_within

PATH_KEYS = ("file_path", "path", "notebook_path")
FILE_TOOLS = "Read|Grep|Glob"


def make_path_guard(allowed_roots: list[Path], cwd: Path, denied: list[str]):
    """Return a PreToolUse hook that denies file access outside ``allowed_roots``."""

    async def guard(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict:
        tool_input = input_data.get("tool_input") or {}
        raw = next((tool_input[k] for k in PATH_KEYS if tool_input.get(k)), None)
        # A search with no path would default to cwd (this repo, including the eval answer
        # key), so a missing path is denied rather than waved through.
        path = (Path(raw) if Path(raw).is_absolute() else cwd / raw) if raw else None
        if path is not None and any(is_within(path, root) for root in allowed_roots):
            return {}
        denied.append(f"{input_data.get('tool_name')}:{raw or '<no path>'}")
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    "Pass an explicit path inside the project being diagnosed. Allowed: "
                    + ", ".join(str(r) for r in allowed_roots)
                ),
            }
        }

    return guard


def build_hooks(allowed_roots: list[Path], cwd: Path, denied: list[str]) -> dict:
    return {
        "PreToolUse": [
            HookMatcher(matcher=FILE_TOOLS, hooks=[make_path_guard(allowed_roots, cwd, denied)])
        ]
    }
