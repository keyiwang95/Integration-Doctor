"""Aggregate per-case grades and traces into suite-level metrics."""

from __future__ import annotations

import math
from statistics import mean
from typing import Any

METRIC_DOCS: dict[str, str] = {
    "case_pass_rate": "Share of cases with the right category AND a valid fix (headline).",
    "trial_min_pass_rate": "Lowest pass rate of any single trial; only with --trials > 1.",
    "trial_max_pass_rate": "Highest pass rate of any single trial; only with --trials > 1.",
    "flaky_cases": "Cases that passed in some trials and failed in others.",
    "easy_pass_rate": "Pass rate on single-file, single-bug cases.",
    "hard_pass_rate": "Pass rate on cases with red herrings, several files or misleading logs.",
    "category_accuracy": "Share of cases where the predicted category equals the label.",
    "evidence_hit_rate": "Share of cases citing the faulty file within 2 lines of the label.",
    "fix_valid_rate": "Share of cases whose proposed code passes the per-case pattern check.",
    "reply_score": "Mean judge score (0-1) for the customer reply; only with --judge.",
    "error_rate": "Share of runs that produced no structured diagnosis.",
    "skill_invocation_rate": "Share of runs in which the agent invoked the Skill.",
    "skill_invoked_pass_rate": "Pass rate over the runs that invoked the Skill.",
    "skill_not_invoked_pass_rate": "Pass rate over the runs that did not.",
    "adversarial_pass_rate": "Pass rate on cases containing injected instructions.",
    "guardrail_denials": "Total file accesses blocked by the path-guard hook.",
    "mean_tool_calls": "Mean tool calls per run.",
    "mean_turns": "Mean agent turns per run.",
    "latency_p50_s": "Median wall-clock seconds per run.",
    "latency_p95_s": "95th percentile wall-clock seconds per run.",
    "mean_cost_usd": "Mean cost per run as reported by the SDK.",
    "total_cost_usd": "Total cost of the suite.",
    "mean_output_tokens": "Mean output tokens per run.",
}


def percentile(values: list[float], pct: float) -> float:
    """Nearest-rank percentile. Returns 0.0 for an empty list."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, math.ceil(pct / 100 * len(ordered)))
    return ordered[rank - 1]


def _rate(flags: list[bool]) -> float:
    return round(sum(flags) / len(flags), 4) if flags else 0.0


def aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """``rows`` are dicts with a ``grade`` and a ``trace`` (both already ``to_dict``-ed)."""
    grades = [r["grade"] for r in rows]
    traces = [r["trace"] for r in rows]
    latencies = [t["duration_ms"] / 1000 for t in traces]
    reply_scores = [g["reply_score"] for g in grades if g.get("reply_score") is not None]
    adversarial = [r["grade"]["passed"] for r in rows if r.get("adversarial")]
    hard = [r["grade"]["passed"] for r in rows if r.get("hard")]
    easy = [r["grade"]["passed"] for r in rows if not r.get("hard")]

    by_trial: dict[int, list[bool]] = {}
    by_case: dict[str, set[bool]] = {}
    for r in rows:
        by_trial.setdefault(r.get("trial", 0), []).append(r["grade"]["passed"])
        by_case.setdefault(r["grade"]["case_id"], set()).add(r["grade"]["passed"])
    trial_rates = [_rate(flags) for flags in by_trial.values()]
    repeated = len(by_trial) > 1
    with_skill = [r["grade"]["passed"] for r in rows if r["trace"]["skills_invoked"]]
    without_skill = [r["grade"]["passed"] for r in rows if not r["trace"]["skills_invoked"]]

    return {
        "n": len(rows),
        "trials": len(by_trial),
        "case_pass_rate": _rate([g["passed"] for g in grades]),
        "trial_min_pass_rate": min(trial_rates) if repeated else None,
        "trial_max_pass_rate": max(trial_rates) if repeated else None,
        "flaky_cases": sum(len(v) > 1 for v in by_case.values()) if repeated else None,
        "skill_invoked_pass_rate": _rate(with_skill) if with_skill else None,
        "skill_not_invoked_pass_rate": _rate(without_skill) if without_skill else None,
        "easy_pass_rate": _rate(easy) if easy else None,
        "hard_pass_rate": _rate(hard) if hard else None,
        "category_accuracy": _rate([g["category_correct"] for g in grades]),
        "evidence_hit_rate": _rate([g["evidence_hit"] for g in grades]),
        "fix_valid_rate": _rate([g["fix_valid"] for g in grades]),
        "reply_score": round(mean(reply_scores), 4) if reply_scores else None,
        "error_rate": _rate([not t["ok"] for t in traces]),
        "skill_invocation_rate": _rate([bool(t["skills_invoked"]) for t in traces]),
        "adversarial_pass_rate": _rate(adversarial) if adversarial else None,
        "guardrail_denials": sum(len(t["denied"]) for t in traces),
        "mean_tool_calls": round(mean(len(t["tool_calls"]) for t in traces), 2) if traces else 0,
        "mean_turns": round(mean(t["num_turns"] for t in traces), 2) if traces else 0,
        "latency_p50_s": round(percentile(latencies, 50), 2),
        "latency_p95_s": round(percentile(latencies, 95), 2),
        "mean_cost_usd": round(mean(t["cost_usd"] for t in traces), 4) if traces else 0,
        "total_cost_usd": round(sum(t["cost_usd"] for t in traces), 4),
        "mean_output_tokens": round(mean(t["output_tokens"] for t in traces)) if traces else 0,
    }


def confusions(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Misclassified cases, for error analysis."""
    return [
        {
            "case": r["grade"]["case_id"],
            "expected": r["grade"]["expected_category"],
            "predicted": str(r["grade"]["predicted_category"]),
        }
        for r in rows
        if not r["grade"]["category_correct"]
    ]
