"""Command line: ``doctor diagnose <dir>``. The eval suite is ``python -m evals.run_evals``."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from .agent import VARIANTS, RunTrace, diagnose


def render(trace: RunTrace) -> str:
    if not trace.ok:
        return f"Diagnosis failed: {trace.error}"
    d = trace.diagnosis or {}
    evidence = "\n".join(
        f"  - {e.get('file')}:{e.get('line')}  {e.get('quote', '').strip()}"
        for e in d.get("evidence", [])
    )
    fix = d.get("fix", {})
    return "\n".join(
        [
            f"Category   : {d.get('category')}  (confidence: {d.get('confidence')})",
            f"Root cause : {d.get('root_cause')}",
            "Evidence   :",
            evidence,
            f"Fix        : {fix.get('summary')}",
            "",
            fix.get("code", ""),
            "",
            "Reply to customer:",
            d.get("customer_reply", ""),
            "",
            (
                f"[{trace.num_turns} turns, {len(trace.tool_calls)} tool calls, "
                f"{trace.duration_ms / 1000:.1f}s, ${trace.cost_usd:.4f}]"
            ),
        ]
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="doctor", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    d = sub.add_parser("diagnose", help="diagnose one project directory")
    d.add_argument("target", type=Path)
    d.add_argument("--symptom", help="what the customer says is going wrong")
    d.add_argument("--variant", choices=VARIANTS, default="full")
    d.add_argument("--model")
    d.add_argument("--json", action="store_true", help="print the raw trace as JSON")

    args = parser.parse_args(argv)

    if not args.target.is_dir():
        parser.error(f"{args.target} is not a directory")
    trace = asyncio.run(diagnose(args.target, args.symptom, args.variant, args.model))
    print(json.dumps(trace.to_dict(), indent=2) if args.json else render(trace))
    return 0 if trace.ok else 1


if __name__ == "__main__":
    sys.exit(main())
