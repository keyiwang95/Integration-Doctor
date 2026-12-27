"""Static checks for common Claude API mistakes in Python source.

Pure functions with no SDK dependency, so they are unit-tested directly and exposed to
the agent through the ``static_scan`` tool. The agent treats findings as leads to verify
against the error log, not as the diagnosis.
"""

from __future__ import annotations

import ast
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Finding:
    rule: str
    line: int
    message: str

    def to_dict(self) -> dict:
        return asdict(self)


def _dotted(node: ast.AST) -> str:
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def _const_keys(d: ast.Dict) -> dict[str, ast.AST]:
    return {
        k.value.lower(): v
        for k, v in zip(d.keys, d.values)
        if isinstance(k, ast.Constant) and isinstance(k.value, str)
    }


def scan_source(source: str) -> list[Finding]:
    """Return findings for one Python file's source. Raises SyntaxError on bad input."""
    tree = ast.parse(source)
    findings: list[Finding] = []
    dict_assignments: dict[str, ast.Dict] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    dict_assignments[target.id] = node.value

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = _dotted(node.func)
            kwargs = {k.arg: k.value for k in node.keywords if k.arg}

            has_splat = any(k.arg is None for k in node.keywords)  # **kwargs may carry it
            if name.endswith("messages.create") and "max_tokens" not in kwargs and not has_splat:
                findings.append(
                    Finding("R001", node.lineno, "messages.create() without max_tokens")
                )

            retries = kwargs.get("max_retries")
            if isinstance(retries, ast.Constant) and retries.value == 0:
                findings.append(
                    Finding("R004", node.lineno, "max_retries=0 disables the SDK's retries")
                )

            if name in {"requests.post", "httpx.post"} and "api.anthropic.com" in source:
                headers = kwargs.get("headers")
                if isinstance(headers, ast.Name):
                    headers = dict_assignments.get(headers.id)
                if isinstance(headers, ast.Dict) and "anthropic-version" not in _const_keys(
                    headers
                ):
                    findings.append(
                        Finding("R005", node.lineno, "raw HTTP call without anthropic-version")
                    )

        elif isinstance(node, ast.Dict):
            role = _const_keys(node).get("role")
            if isinstance(role, ast.Constant) and role.value == "system":
                findings.append(
                    Finding("R002", node.lineno, 'message with role "system" (use system=...)')
                )

        elif isinstance(node, ast.Attribute) and node.attr in {"choices", "completion"}:
            findings.append(
                Finding(
                    "R003",
                    node.lineno,
                    f".{node.attr} is not a field of a Messages response (use .content)",
                )
            )

    # Only where the file also handles a model response; json.loads of a config file is fine.
    handles_response = "messages.create" in source or ".content" in source
    if handles_response and "json.loads" in source and "stop_reason" not in source:
        line = next(i for i, text in enumerate(source.splitlines(), 1) if "json.loads" in text)
        findings.append(
            Finding("R006", line, "model output parsed as JSON without checking stop_reason")
        )

    return sorted(findings, key=lambda f: (f.line, f.rule))
