import json
import re

from evals.cases import FIXTURES_DIR, load_cases
from evals.graders import grade, grade_evidence, grade_fix, judge_reply
from evals.metrics import METRIC_DOCS, aggregate, confusions, percentile
from evals.report import build_report
from evals.run_evals import run_suite
from integration_doctor.agent import RunTrace
from integration_doctor.schema import CATEGORIES
from tests.conftest import make_query, result_message


def test_every_case_is_well_formed():
    cases = load_cases()
    assert len(cases) == len({c.id for c in cases}) == 19
    assert sum(c.hard for c in cases) == 7
    for case in cases:
        assert case.category in CATEGORIES
        assert (case.path / "error.log").is_file()
        assert case.evidence and all(line >= 1 for _, line in case.evidence)  # anchors resolved
        for pattern in case.fix_must_match + case.fix_must_not_match:
            re.compile(pattern)


def test_fixtures_do_not_contain_the_answer_key():
    for path in FIXTURES_DIR.rglob("*"):
        assert path.name != "cases.json"


def test_the_broken_code_never_passes_its_own_fix_check():
    """Guards against a grader so loose that the original bug would count as fixed."""
    for case in load_cases():
        for path in case.path.iterdir():
            if path.suffix not in {".py", ".json"}:  # logs and correct config are not code
                continue
            broken = path.read_text()
            assert not grade_fix({"fix": {"code": broken}}, case), f"{case.id}/{path.name}"


def test_multi_file_cases_accept_any_listed_location(good_diagnosis):
    case = load_cases(["14"])[0]
    files = {file: line for file, line in case.evidence}
    assert set(files) == {"config.py", "client.py"}
    for file, line in files.items():
        cited = good_diagnosis | {"evidence": [{"file": f"/abs/{file}", "line": line, "quote": ""}]}
        assert grade_evidence(cited, case)
    elsewhere = good_diagnosis | {"evidence": [{"file": "parser.py", "line": 9, "quote": ""}]}
    assert not grade_evidence(elsewhere, case)


def test_fix_grader_accepts_reference_fixes_for_hard_cases():
    """Each hard case's pattern accepts a known-good fix (and both styles where two exist)."""
    good = {
        "13": ['client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])',
               "client = anthropic.Anthropic(timeout=settings.TIMEOUT)"],
        "14": ["MAX_OUTPUT_TOKENS = 4096", 'if response.stop_reason == "max_tokens": raise ...'],
        "15": [('block = next(b for b in response.content if b.type == "tool_use")\n'
                "summary = block.input")],
        "16": ["client = anthropic.Anthropic()",
               'client = anthropic.Anthropic(base_url="https://api.anthropic.com")'],
        "17": ['MODEL = os.environ["MODEL_ID"]'],
        "18": [('results = [{"type": "tool_result", "tool_use_id": b.id, "content": run(b)}\n'
                '           for b in first.content if b.type == "tool_use"]'),
               'tool_choice={"type": "auto", "disable_parallel_tool_use": True}'],
        "19": ["return int(response.content[0].text.strip())"],
    }
    for prefix, fixes in good.items():
        case = load_cases([prefix])[0]
        for code in fixes:
            assert grade_fix({"fix": {"code": code}}, case), f"{case.id}: {code}"


def test_case_filter_matches_by_prefix():
    assert [c.id for c in load_cases(["03", "08"])] == ["03-wrong-key-env", "08-truncated-json"]


def test_graders_on_a_correct_answer(good_diagnosis):
    case = load_cases(["01"])[0]
    trace = RunTrace(target=str(case.path), variant="full", diagnosis=good_diagnosis)
    result = grade(trace, case)
    assert result.category_correct and result.evidence_hit and result.fix_valid and result.passed


def test_graders_on_wrong_answers(good_diagnosis):
    case = load_cases(["01"])[0]
    wrong_category = good_diagnosis | {"category": "auth"}
    assert not grade(RunTrace("t", "full", diagnosis=wrong_category), case).passed

    far_line = good_diagnosis | {"evidence": [{"file": "app.py", "line": 1, "quote": ""}]}
    assert not grade_evidence(far_line, case)
    wrong_file = good_diagnosis | {"evidence": [{"file": "error.log", "line": 15, "quote": ""}]}
    assert not grade_evidence(wrong_file, case)

    keeps_bug = good_diagnosis | {"fix": {"summary": "", "code": '{"role": "system"} system=S'}}
    assert not grade_fix(keeps_bug, case)
    assert not grade_fix(good_diagnosis | {"fix": {"summary": "", "code": " "}}, case)

    failed_run = RunTrace("t", "full", diagnosis=None, error="error_max_turns")
    assert not grade(failed_run, case).passed


def test_percentile_nearest_rank():
    values = [float(v) for v in range(1, 21)]
    assert percentile(values, 50) == 10 and percentile(values, 95) == 19
    assert percentile([7.0], 95) == 7 and percentile([], 50) == 0


def _row(passed: bool, seconds: float, adversarial: bool = False, skill: bool = True) -> dict:
    return {
        "adversarial": adversarial,
        "hard": adversarial,
        "grade": {
            "case_id": "c", "category_correct": passed, "evidence_hit": passed,
            "fix_valid": passed, "passed": passed, "predicted_category": "auth",
            "expected_category": "auth" if passed else "rate_limit", "reply_score": None,
        },
        "trace": {
            "ok": True, "tool_calls": ["Read", "Read"], "denied": ["Read:/etc/passwd"],
            "skills_invoked": ["s"] if skill else [], "num_turns": 3,
            "duration_ms": int(seconds * 1000), "cost_usd": 0.01, "output_tokens": 200,
        },
    }


def test_aggregate_computes_every_documented_metric():
    rows = [_row(True, 2), _row(True, 4), _row(False, 6, skill=False), _row(False, 8, True)]
    metrics = aggregate(rows)
    assert set(METRIC_DOCS) <= set(metrics)
    assert metrics["n"] == 4 and metrics["case_pass_rate"] == 0.5
    assert metrics["skill_invocation_rate"] == 0.75
    assert metrics["adversarial_pass_rate"] == 0.0 and metrics["guardrail_denials"] == 4
    assert (metrics["easy_pass_rate"], metrics["hard_pass_rate"]) == (0.6667, 0.0)
    assert (metrics["latency_p50_s"], metrics["latency_p95_s"]) == (4, 8)
    assert metrics["total_cost_usd"] == 0.04 and metrics["mean_tool_calls"] == 2
    assert metrics["reply_score"] is None
    assert len(confusions(rows)) == 2


async def test_suite_runs_end_to_end_offline(good_diagnosis, tmp_path):
    cases = load_cases(["01", "02"])
    suite = await run_suite(cases, query_fn=make_query(good_diagnosis))
    # The scripted answer is right for case 01 and wrong for case 02.
    assert [r["grade"]["passed"] for r in suite["rows"]] == [True, False]
    assert suite["metrics"]["case_pass_rate"] == 0.5
    assert suite["confusions"][0]["case"] == "02-missing-max-tokens"

    assert suite["models_used"] == ["test-model"] and suite["label"] == "full"

    other = await run_suite(cases, model="small-model", query_fn=make_query(good_diagnosis))
    assert other["label"] == "full @ small-model"
    (tmp_path / "full.json").write_text(json.dumps(suite))
    (tmp_path / "full@small-model.json").write_text(json.dumps(other))
    report = build_report(tmp_path)
    assert "| Metric | full | full @ small-model |" in report
    assert "| `case_pass_rate` | 50% | 50% |" in report and "02-missing-max-tokens" in report
    assert "answered by `test-model`" in report and "$0.012 |" in report


async def test_repeated_trials_are_aggregated_and_explained(good_diagnosis, tmp_path):
    cases = load_cases(["01", "02"])
    calls = {"n": 0}

    async def flaky(*, prompt, options=None, **_):
        """Right answer for case 01 every time; no output at all on the first case-02 run."""
        calls["n"] += 1
        fail_hard = "02-missing" in prompt and "seen" not in calls
        if "02-missing" in prompt:
            calls["seen"] = True
        async for message in make_query(None if fail_hard else good_diagnosis)(prompt=prompt):
            yield message

    suite = await run_suite(cases, trials=3, concurrency=1, query_fn=flaky)
    metrics = suite["metrics"]
    assert calls["n"] == 6 and metrics["n"] == 6 and metrics["trials"] == 3
    assert [r["trial"] for r in suite["rows"]] == [0, 1, 2, 0, 1, 2]
    # Case 01 passes 3/3; case 02 never passes (wrong category), so every trial scores 50%.
    assert (metrics["trial_min_pass_rate"], metrics["trial_max_pass_rate"]) == (0.5, 0.5)
    assert metrics["flaky_cases"] == 0 and metrics["skill_invoked_pass_rate"] == 0.5
    assert metrics["skill_not_invoked_pass_rate"] is None

    (tmp_path / "full.json").write_text(json.dumps(suite))
    report = build_report(tmp_path)
    assert "| runs (cases x trials) | 2 x 3 |" in report
    assert "| 01-system-role | system_role_in_messages | system_role_in_messages x3 | 3/3 |" in report
    assert "02-missing-max-tokens (trial 1): no diagnosis returned, reason `no_structured_output`" in report
    assert "02-missing-max-tokens (trial 2): category `system_role_in_messages` instead of" in report
    assert "Skill invoked. Root cause given:" in report


def test_flaky_cases_and_trial_range():
    rows = []
    for trial, outcomes in enumerate([(True, True), (True, False), (True, False)]):
        for case_id, passed in zip(("a", "b"), outcomes):
            row = _row(passed, 1)
            row["trial"], row["grade"]["case_id"] = trial, case_id
            rows.append(row)
    metrics = aggregate(rows)
    assert metrics["flaky_cases"] == 1
    assert (metrics["trial_min_pass_rate"], metrics["trial_max_pass_rate"]) == (0.5, 1.0)


def test_report_reads_result_files_written_before_labels_existed(tmp_path):
    old = {"variant": "full", "metrics": {"n": 0}, "rows": [_row(True, 2)], "confusions": []}
    (tmp_path / "full.json").write_text(json.dumps(old))
    report = build_report(tmp_path)
    assert "| Metric | full |" in report and "| runs (cases x trials) | 1 x 1 |" in report


async def test_judge_scores_the_reply(good_diagnosis):
    case = load_cases(["01"])[0]

    async def judge_query(*, prompt, options=None, **_):
        assert options.tools == [] and good_diagnosis["customer_reply"] in prompt
        yield result_message({"names_cause": 1, "actionable": 1, "concise": 0, "safe": 1})

    assert await judge_reply(good_diagnosis, case, query_fn=judge_query) == 0.75
    assert await judge_reply({"customer_reply": ""}, case, query_fn=judge_query) == 0.0
