"""Run the eval suite.

    python -m evals.run_evals                      # full agent, all cases
    python -m evals.run_evals --variant no-skill   # ablation: Skill switched off
    python -m evals.run_evals --cases 03 08 --judge
    python -m evals.run_evals --model <model-id>   # same suite on another model
    python -m evals.run_evals --trials 5           # repeat each case to measure variance

Writes ``results/<variant>.json`` (``<variant>@<model>.json`` with ``--model``) and
regenerates ``results/REPORT.md``, which compares every result file side by side.
Exits non-zero if the pass rate is below ``--min-pass-rate`` so it can gate CI.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from collections.abc import Callable
from datetime import datetime, timezone
from importlib.metadata import version
from typing import Any

from claude_agent_sdk import query

from integration_doctor.agent import VARIANTS, diagnose

from .cases import Case, load_cases
from .graders import grade, judge_reply
from .metrics import aggregate, confusions
from .report import RESULTS_DIR, write_report


async def run_case(
    case: Case,
    variant: str,
    model: str | None,
    judge: bool,
    semaphore: asyncio.Semaphore,
    query_fn: Callable[..., Any] = query,
    budget: float = 0.75,
    trial: int = 0,
) -> dict[str, Any]:
    async with semaphore:
        trace = await diagnose(
            case.path, case.symptom, variant, model, query_fn=query_fn, max_budget_usd=budget
        )
        result = grade(trace, case)
        if judge and trace.ok:
            result.reply_score = await judge_reply(trace.diagnosis, case, model, query_fn)
        status = "pass" if result.passed else "FAIL"
        note = f"  [{trace.error}]" if trace.error else ""
        print(
            f"  {status}  t{trial + 1} {case.id:<30} -> {result.predicted_category}{note}",
            flush=True,
        )
        return {
            "trial": trial,
            "adversarial": case.adversarial,
            "hard": case.hard,
            "grade": result.to_dict(),
            "trace": trace.to_dict(),
        }


async def run_suite(
    cases: list[Case],
    variant: str = "full",
    model: str | None = None,
    judge: bool = False,
    concurrency: int = 3,
    query_fn: Callable[..., Any] = query,
    budget: float = 0.75,
    trials: int = 1,
) -> dict[str, Any]:
    """Run every case ``trials`` times. Repeats show how much of a score is run-to-run noise."""
    semaphore = asyncio.Semaphore(concurrency)
    rows = await asyncio.gather(
        *(
            run_case(c, variant, model, judge, semaphore, query_fn, budget, trial)
            for c in cases
            for trial in range(trials)
        )
    )
    return {
        "variant": variant,
        "label": f"{variant} @ {model}" if model else variant,
        "model": model,
        "models_used": sorted({r["trace"]["model"] for r in rows if r["trace"]["model"]}),
        "sdk_version": version("claude-agent-sdk"),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "metrics": aggregate(rows),
        "confusions": confusions(rows),
        "rows": rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--variant", choices=VARIANTS, default="full")
    parser.add_argument("--model", help="model id; defaults to DOCTOR_MODEL or the SDK default")
    parser.add_argument("--cases", nargs="*", help="case id prefixes to run, e.g. 03 08")
    parser.add_argument("--judge", action="store_true", help="also grade replies with a model")
    parser.add_argument("--concurrency", type=int, default=3)
    parser.add_argument("--min-pass-rate", type=float, default=0.0)
    parser.add_argument("--budget", type=float, default=0.75, help="USD cap per run")
    parser.add_argument("--trials", type=int, default=1, help="times to run each case")
    args = parser.parse_args(argv)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print(
            "WARNING: ANTHROPIC_API_KEY is not set in this shell. Runs will use whatever login "
            "the Claude CLI has, which can change the model, the context and the cost.\n"
            "Press Ctrl+C now to stop, or set the key and rerun.",
            file=sys.stderr,
        )

    cases = load_cases(args.cases)
    if not cases:
        parser.error("no cases matched")
    print(
        f"Running {len(cases)} cases x {args.trials} trial(s), variant={args.variant}, "
        f"model={args.model or 'default'}"
    )
    suite = asyncio.run(
        run_suite(
            cases,
            args.variant,
            args.model,
            args.judge,
            args.concurrency,
            budget=args.budget,
            trials=args.trials,
        )
    )

    RESULTS_DIR.mkdir(exist_ok=True)
    name = f"{args.variant}@{args.model}" if args.model else args.variant
    out = RESULTS_DIR / f"{name}.json"
    out.write_text(json.dumps(suite, indent=2), encoding="utf-8")
    report = write_report()

    m = suite["metrics"]
    print(
        f"\npass {m['case_pass_rate']:.0%} | category {m['category_accuracy']:.0%} | "
        f"evidence {m['evidence_hit_rate']:.0%} | fix {m['fix_valid_rate']:.0%} | "
        f"errors {m['error_rate']:.0%} | p50 {m['latency_p50_s']}s | ${m['total_cost_usd']:.2f}"
    )
    if m["trials"] > 1:
        print(
            f"across {m['trials']} trials: pass rate {m['trial_min_pass_rate']:.0%} to "
            f"{m['trial_max_pass_rate']:.0%}, {m['flaky_cases']} flaky case(s)"
        )
    print(f"model(s) that answered: {', '.join(suite['models_used']) or 'unknown'}")
    print(f"wrote {out.relative_to(RESULTS_DIR.parent)} and {report.relative_to(RESULTS_DIR.parent)}")
    return 0 if m["case_pass_rate"] >= args.min_pass_rate else 1


if __name__ == "__main__":
    sys.exit(main())
