"""Custom tools, served to the agent from an in-process SDK MCP server.

Two tools, both read-only and deterministic:

* ``lookup_error``  - ground an error message in the catalogue instead of recalling it.
* ``static_scan``   - AST checks on one of the customer's Python files.

They are registered under the server name ``doctor``, so the agent sees them as
``mcp__doctor__lookup_error`` and ``mcp__doctor__static_scan``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Any

from claude_agent_sdk import create_sdk_mcp_server, tool

from .catalog import lookup
from .scanner import scan_source

SERVER_NAME = "doctor"
TOOL_NAMES = [f"mcp__{SERVER_NAME}__lookup_error", f"mcp__{SERVER_NAME}__static_scan"]


def _ok(payload: Any) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": json.dumps(payload, indent=2)}]}


def _err(message: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": message}], "is_error": True}


def is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def build_tools(target: Path) -> list:
    """Create the tool objects, bound to the directory the agent is allowed to inspect."""

    @tool(
        "lookup_error",
        "Look up a Claude API error in the troubleshooting catalogue. Pass the HTTP status, "
        "error type and message text together; returns the most likely causes and fixes.",
        {"query": Annotated[str, "Status code, error type and message, e.g. '401 invalid x-api-key'"]},
    )
    async def lookup_error(args: dict[str, Any]) -> dict[str, Any]:
        matches = lookup(args["query"])
        if not matches:
            return _ok({"matches": [], "note": "No catalogue entry; reason from the files."})
        return _ok({"matches": matches})

    @tool(
        "static_scan",
        "Run static checks for common Claude API mistakes on one Python file from the "
        "customer's project. Findings are leads to verify, not conclusions.",
        {"path": Annotated[str, "Path to a .py file inside the project being diagnosed"]},
    )
    async def static_scan(args: dict[str, Any]) -> dict[str, Any]:
        path = Path(args["path"])
        if not path.is_absolute():
            path = target / path
        if not is_within(path, target):
            return _err(f"Refused: {path} is outside the project being diagnosed.")
        if not path.is_file():
            return _err(f"No such file: {path}")
        try:
            findings = scan_source(path.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            return _err(f"Could not parse {path.name}: {exc}")
        return _ok({"file": path.name, "findings": [f.to_dict() for f in findings]})

    return [lookup_error, static_scan]


def build_server(target: Path):
    return create_sdk_mcp_server(name=SERVER_NAME, version="0.1.0", tools=build_tools(target))
