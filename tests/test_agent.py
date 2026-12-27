from pathlib import Path

import pytest

from evals.cases import FIXTURES_DIR, MANIFEST
from integration_doctor.agent import SKILL_DIR, SKILL_NAME, build_options, diagnose
from integration_doctor.hooks import make_path_guard
from integration_doctor.tools import TOOL_NAMES
from tests.conftest import make_query

TARGET = FIXTURES_DIR / "01-system-role"


def test_skill_file_exists_with_matching_name():
    text = (SKILL_DIR / "SKILL.md").read_text()
    assert text.startswith("---") and f"name: {SKILL_NAME}" in text


def test_full_variant_wires_skill_tools_and_schema():
    opts = build_options(TARGET)
    assert opts.skills == [SKILL_NAME] and opts.setting_sources == ["project"]
    assert set(TOOL_NAMES) <= set(opts.allowed_tools)
    assert opts.output_format["type"] == "json_schema"
    assert "PreToolUse" in opts.hooks


def test_skill_variants_are_told_to_load_the_skill_first():
    for variant in ("full", "no-tools"):
        prompt = build_options(TARGET, variant).system_prompt
        assert SKILL_NAME in prompt and "Skill tool" in prompt
    assert SKILL_NAME not in build_options(TARGET, "no-skill").system_prompt


def test_agent_is_read_only():
    opts = build_options(TARGET)
    dangerous = {"Bash", "Write", "Edit", "WebFetch"}
    assert not dangerous & (set(opts.tools) | set(opts.allowed_tools))
    assert opts.permission_mode == "dontAsk"


def test_ablation_variants_remove_one_feature_each():
    no_skill = build_options(TARGET, "no-skill")
    assert no_skill.skills == [] and "Skill" not in no_skill.tools and no_skill.mcp_servers
    no_tools = build_options(TARGET, "no-tools")
    assert no_tools.mcp_servers == {} and not set(TOOL_NAMES) & set(no_tools.allowed_tools)
    with pytest.raises(ValueError):
        build_options(TARGET, "nope")


async def test_diagnose_records_a_trace(good_diagnosis):
    captured: list = []
    trace = await diagnose(TARGET, "400 on every call", query_fn=make_query(good_diagnosis, captured))
    assert trace.ok and trace.diagnosis == good_diagnosis
    assert trace.tool_calls == ["Skill", "Read", "mcp__doctor__static_scan"]
    assert trace.skills_invoked == [SKILL_NAME] and trace.model == "test-model"
    assert (trace.num_turns, trace.cost_usd, trace.output_tokens) == (4, 0.0123, 300)
    assert str(TARGET) in captured[0]["prompt"] and "400 on every call" in captured[0]["prompt"]


async def test_diagnose_reports_failures_instead_of_raising():
    no_output = await diagnose(TARGET, query_fn=make_query(None))
    assert not no_output.ok and no_output.error == "no_structured_output"

    max_turns = await diagnose(
        TARGET, query_fn=make_query(None, subtype="error_max_turns", is_error=True)
    )
    assert max_turns.error == "error_max_turns"

    async def boom(**_):
        raise RuntimeError("CLI not found")
        yield  # pragma: no cover

    crashed = await diagnose(TARGET, query_fn=boom)
    assert crashed.error == "RuntimeError: CLI not found"


async def test_diagnose_falls_back_to_json_in_text_result(good_diagnosis):
    import json

    trace = await diagnose(TARGET, query_fn=make_query(None, result=json.dumps(good_diagnosis)))
    assert trace.ok and trace.diagnosis["category"] == "system_role_in_messages"


async def _guard(tool: str, tool_input: dict, denied: list) -> dict:
    guard = make_path_guard([TARGET, SKILL_DIR], Path("/repo"), denied)
    return await guard({"tool_name": tool, "tool_input": tool_input}, "id", None)


async def test_path_guard_allows_the_target_and_the_skill():
    denied: list = []
    assert await _guard("Read", {"file_path": str(TARGET / "app.py")}, denied) == {}
    assert await _guard("Read", {"file_path": str(SKILL_DIR / "SKILL.md")}, denied) == {}
    assert denied == []


@pytest.mark.parametrize(
    ("tool", "tool_input"),
    [
        ("Read", {"file_path": "/etc/passwd"}),
        ("Read", {"file_path": str(MANIFEST)}),  # the eval answer key
        ("Read", {"file_path": str(TARGET / ".." / ".." / "cases.json")}),  # traversal
        ("Grep", {"pattern": "category"}),  # no path would search the repo
        ("Glob", {"pattern": "**/*.json"}),
    ],
)
async def test_path_guard_denies_everything_else(tool, tool_input):
    denied: list = []
    out = await _guard(tool, tool_input, denied)
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert len(denied) == 1
