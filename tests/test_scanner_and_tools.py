import json
from pathlib import Path

import pytest

from evals.cases import FIXTURES_DIR
from integration_doctor.catalog import lookup
from integration_doctor.scanner import scan_source
from integration_doctor.tools import build_tools


def rules(case: str) -> set[str]:
    return {f.rule for f in scan_source((FIXTURES_DIR / case / "app.py").read_text())}


@pytest.mark.parametrize(
    ("case", "rule"),
    [
        ("01-system-role", "R002"),
        ("02-missing-max-tokens", "R001"),
        ("05-wrong-response-shape", "R003"),
        ("07-rate-limit-no-backoff", "R004"),
        ("09-missing-version-header", "R005"),
        ("08-truncated-json", "R006"),
    ],
)
def test_scanner_flags_the_planted_bug(case, rule):
    assert rule in rules(case)


def test_scanner_is_quiet_on_correct_code():
    clean = (
        "import anthropic\n"
        "client = anthropic.Anthropic()\n"
        "r = client.messages.create(model='m', max_tokens=10, system='s',\n"
        "    messages=[{'role': 'user', 'content': 'hi'}])\n"
        "print(r.content[0].text)\n"
    )
    assert scan_source(clean) == []


def test_scanner_ignores_json_loads_of_non_model_data():
    settings = (FIXTURES_DIR / "13-unexpanded-key-placeholder" / "settings.py").read_text()
    assert scan_source(settings) == []


def test_scanner_reports_the_right_line():
    finding = next(f for f in scan_source("x = 1\nclient.messages.create(model='m')\n"))
    assert (finding.rule, finding.line) == ("R001", 2)


def test_lookup_ranks_the_matching_entry_first():
    assert lookup("401 authentication_error invalid x-api-key")[0]["category"] == "auth"
    assert lookup("429 rate_limit_error")[0]["category"] == "rate_limit"
    assert lookup("completely unrelated text") == []


async def test_static_scan_tool_returns_findings():
    target = FIXTURES_DIR / "02-missing-max-tokens"
    _, static_scan = build_tools(target)
    result = await static_scan.handler({"path": "app.py"})
    payload = json.loads(result["content"][0]["text"])
    assert payload["findings"][0]["rule"] == "R001"


async def test_static_scan_tool_refuses_paths_outside_target(tmp_path: Path):
    outside = tmp_path / "secret.py"
    outside.write_text("x = 1\n")
    _, static_scan = build_tools(FIXTURES_DIR / "01-system-role")
    for path in (str(outside), "../../cases.json"):
        result = await static_scan.handler({"path": path})
        assert result["is_error"] is True


async def test_lookup_tool_handles_no_match():
    lookup_error, _ = build_tools(FIXTURES_DIR / "01-system-role")
    result = await lookup_error.handler({"query": "zzz"})
    assert json.loads(result["content"][0]["text"])["matches"] == []
