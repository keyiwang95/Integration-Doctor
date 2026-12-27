"""Render results/*.json into a Markdown report comparing every run side by side."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from statistics import mean

from .metrics import METRIC_DOCS

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
COUNTS = {"flaky_cases", "guardrail_denials"}


def _fmt(key: str, value) -> str:
    if value is None:
        return "n/a"
    if key in COUNTS:
        return str(value)
    if key.endswith("_rate") or key in {"category_accuracy", "reply_score"}:
        return f"{value:.0%}"
    if key.endswith("_usd"):
        return f"${value:.4f}"
    return str(value)


def _tally(flags: list[bool]) -> str:
    """'pass' / 'FAIL' for a single run, 'k/n' when a case was run several times."""
    if len(flags) == 1:
        return "pass" if flags[0] else "FAIL"
    return f"{sum(flags)}/{len(flags)}"


def _clean(text: str, limit: int = 160) -> str:
    flat = " ".join(str(text).split()).replace("|", "/")
    return flat if len(flat) <= limit else flat[: limit - 1] + "..."


def _by_case(rows: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(row["grade"]["case_id"], []).append(row)
    return dict(sorted(grouped.items()))


def _case_table(rows: list[dict]) -> list[str]:
    lines = [
        "| Case | Expected | Predicted | Passed | Category | Evidence | Fix | Tools | Secs | Cost |",
        "|---|---|---|:-:|:-:|:-:|:-:|--:|--:|--:|",
    ]
    for case_id, runs in _by_case(rows).items():
        grades, traces = [r["grade"] for r in runs], [r["trace"] for r in runs]
        predicted = Counter(str(g["predicted_category"]) for g in grades)
        shown = ", ".join(
            name if len(runs) == 1 else f"{name} x{count}" for name, count in predicted.items()
        )
        lines.append(
            f"| {case_id} | {grades[0]['expected_category']} | {shown} | "
            f"{_tally([g['passed'] for g in grades])} | "
            f"{_tally([g['category_correct'] for g in grades])} | "
            f"{_tally([g['evidence_hit'] for g in grades])} | "
            f"{_tally([g['fix_valid'] for g in grades])} | "
            f"{mean(len(t['tool_calls']) for t in traces):.1f} | "
            f"{mean(t['duration_ms'] for t in traces) / 1000:.1f} | "
            f"${mean(t['cost_usd'] for t in traces):.3f} |"
        )
    return lines


def _failures(rows: list[dict]) -> list[str]:
    """One line per failed run saying why, so a FAIL in the table explains itself."""
    lines = []
    for row in sorted(rows, key=lambda r: (r["grade"]["case_id"], r.get("trial", 0))):
        grade, trace = row["grade"], row["trace"]
        if grade["passed"]:
            continue
        where = f"{grade['case_id']} (trial {row.get('trial', 0) + 1})"
        if not trace.get("ok"):
            lines.append(f"- {where}: no diagnosis returned, reason `{trace.get('error')}`")
            continue
        problems = []
        if not grade["category_correct"]:
            problems.append(
                f"category `{grade['predicted_category']}` instead of "
                f"`{grade['expected_category']}`"
            )
        if not grade["fix_valid"]:
            problems.append("fix failed the pattern check")
        skill = "Skill invoked" if trace.get("skills_invoked") else "Skill not invoked"
        cause = _clean((trace.get("diagnosis") or {}).get("root_cause", ""))
        lines.append(f"- {where}: {'; '.join(problems)}. {skill}. Root cause given: \"{cause}\"")
    return lines


def build_report(results_dir: Path = RESULTS_DIR) -> str:
    runs = [json.loads(p.read_text()) for p in sorted(results_dir.glob("*.json"))]
    if not runs:
        return "No results yet. Run `python -m evals.run_evals` first.\n"
    for r in runs:
        r.setdefault("label", r["variant"])

    lines = ["# Eval report", ""]
    lines += ["| Metric | " + " | ".join(r["label"] for r in runs) + " |"]
    lines += ["|---|" + "---:|" * len(runs)]
    lines.append("| runs (cases x trials) | " + " | ".join(
        f"{len(_by_case(r['rows']))} x {r['metrics'].get('trials', 1)}" for r in runs) + " |")
    for key in METRIC_DOCS:
        cells = " | ".join(_fmt(key, r["metrics"].get(key)) for r in runs)
        lines.append(f"| `{key}` | {cells} |")
    lines.append("")
    for r in runs:
        lines.append(
            f"- **{r['label']}**: requested model `{r.get('model') or 'SDK default'}`, "
            f"answered by `{', '.join(r.get('models_used') or []) or 'not recorded'}`, "
            f"SDK {r.get('sdk_version')}, run {r.get('timestamp')}"
        )
    lines.append("")

    for r in runs:
        lines += [f"## Per-case results: {r['label']}", "", *_case_table(r["rows"]), ""]
        failures = _failures(r["rows"])
        if failures:
            lines += ["Failed runs:", "", *failures, ""]

    lines += ["## Metric definitions", ""]
    lines += [f"- `{k}`: {v}" for k, v in METRIC_DOCS.items()]
    return "\n".join(lines) + "\n"


def write_report(results_dir: Path = RESULTS_DIR) -> Path:
    out = results_dir / "REPORT.md"
    out.write_text(build_report(results_dir), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(write_report())
