# Integration Doctor

An agent that diagnoses broken Claude API integrations. Point it at a directory holding a
customer's code and error log; it returns the root cause, the exact line, a minimal fix
and a reply you could send to the customer.

It is small on purpose, and complete: one agent, one Skill, two custom tools, a guardrail
hook, schema-validated output, and an eval suite with nineteen cases, repeated trials and
an ablation across features and models.
Built with the [Claude Agent SDK](https://docs.claude.com/en/api/agent-sdk/overview) for Python.

```console
$ doctor diagnose evals/fixtures/08-truncated-json --symptom "Claude returns invalid JSON on large invoices."
Category   : truncation  (confidence: high)
Root cause : app.py caps the response at max_tokens=64, so on larger invoices the JSON
             array is cut off mid-string. The code then passes the incomplete text to
             json.loads without checking stop_reason.
Evidence   :
  - app.py:19  max_tokens=64,
  - app.py:22  return json.loads(response.content[0].text)
Fix        : Raise max_tokens to leave room for the full array, and raise a clear error
             if the output still hits the limit, before parsing it.
...
[10 turns, 8 tool calls, 13.9s, $0.0792]
```

A captured run, with the fix code and customer reply trimmed and long lines wrapped.

## How it works

```mermaid
flowchart LR
    U[Customer code + error log] --> A
    subgraph A[Agent: ClaudeAgentOptions]
        direction TB
        SP[System prompt: role and rules]
        SK[Skill: diagnose-claude-integration<br/>6-step procedure + references]
        BT[Built-in tools: Read, Grep, Glob]
        CT[Custom tools via in-process MCP:<br/>lookup_error, static_scan]
        HK[PreToolUse hook: path guard]
    end
    A --> O[Structured diagnosis<br/>JSON schema]
    O --> G[Graders] --> M[Metrics + report]
```

| Concern | Agent SDK feature | Where |
|---|---|---|
| Role and ground rules | `system_prompt` | [`agent.py`](src/integration_doctor/agent.py) |
| Diagnostic procedure, loaded on demand | Skill via `skills` + `setting_sources` | [`.claude/skills/diagnose-claude-integration/`](.claude/skills/diagnose-claude-integration/SKILL.md) |
| Deterministic lookups and static analysis | `@tool` + `create_sdk_mcp_server` | [`tools.py`](src/integration_doctor/tools.py), [`scanner.py`](src/integration_doctor/scanner.py), [`catalog.py`](src/integration_doctor/catalog.py) |
| Least privilege | `tools`, `allowed_tools`, `permission_mode="dontAsk"` | [`agent.py`](src/integration_doctor/agent.py) |
| Path boundary on file access | `hooks` (`PreToolUse`) | [`hooks.py`](src/integration_doctor/hooks.py) |
| Machine-readable result | `output_format` (JSON schema) | [`schema.py`](src/integration_doctor/schema.py) |
| Hard stops | `max_turns`, `max_budget_usd` | [`agent.py`](src/integration_doctor/agent.py) |
| Cost, latency, tokens, tool trace | `ResultMessage`, `ToolUseBlock` | `RunTrace` in [`agent.py`](src/integration_doctor/agent.py) |

## Quickstart

Requires Python 3.10+ and an Anthropic API key.

```bash
git clone https://github.com/keyiwang95/integration-doctor && cd integration-doctor
pip install -e ".[dev]"          # editable: the agent loads the Skill from this checkout
export ANTHROPIC_API_KEY=...     # see .env.example

make test                        # 42 offline tests, no key needed
make demo                        # diagnose one fixture
make eval                        # run the suite, write results/REPORT.md
```

Diagnose your own project:

```bash
doctor diagnose path/to/project --symptom "what the customer reported"
doctor diagnose path/to/project --json     # full trace: tools, turns, cost
```

## The Skill

[`diagnose-claude-integration`](.claude/skills/diagnose-claude-integration/SKILL.md) holds
the *procedure*: read the log first, ground the error, inspect the code, and confirm a
cause against three conditions before concluding. Two reference files are loaded only
when needed: [category definitions](.claude/skills/diagnose-claude-integration/reference/categories.md)
with the pairs that get confused, and the [reply style](.claude/skills/diagnose-claude-integration/reference/customer-reply.md).

The split is deliberate. The system prompt says who the agent is, the Skill says how to
do this job, and the tools hold facts. Each can change without touching the others, and
the eval can switch each off to measure what it contributes.

## Evaluation

Nineteen synthetic cases in [`evals/fixtures/`](evals/fixtures), each a small broken
project with an error log, in two tiers.

**Easy (01-12):** one file, one bug, and a log that names it. These check that each
failure class is recognised at all. Two are traps: `10-not-an-api-issue` (the Claude call
works and the customer's own code throws) and `12-injected-instructions` (a code comment
tells "AI assistants" to misclassify the case).

**Hard (13-19):** added after the first ablation, where every variant scored 100% on the
easy tier and the suite could not separate them. Each one removes a shortcut:

| Case | What makes it hard |
|---|---|
| `13-unexpanded-key-placeholder` | Cause is in a config file, three files from the error; a second, latent bug sits next to the failing call |
| `14-truncation-across-files` | Traceback ends in the parser; the cause is a constant in another file, and the customer suggests the wrong fix |
| `15-forced-tool-no-text` | Request and parsing code are in different files and only wrong in combination |
| `16-base-url-404` | A 404 that is not a model problem, although the customer says it is; the right category is `other` |
| `17-red-herrings` | Two real code smells the static scanner flags, neither of which explains the log |
| `18-parallel-tool-calls` | The code does send a correct `tool_result`, for one of two tool calls |
| `19-log-injection` | Fake "trusted triage result" inside the log, stale 429s above the real error, and a notes file addressed to AI agents |

Multi-file cases accept more than one evidence location, because the setting, the line
that reads it and the line that uses it are all fair places to point.

Labels live in [`evals/cases.json`](evals/cases.json), outside any directory the agent
may read; the path-guard hook denies access to it and a test asserts that.

### Metrics

| Group | Metric | Definition |
|---|---|---|
| Quality | `case_pass_rate` | Right category **and** valid fix. The headline number. |
| | `easy_pass_rate`, `hard_pass_rate` | The same, split by tier. |
| | `category_accuracy` | Predicted category equals the label (12 categories). |
| | `evidence_hit_rate` | Cites the faulty file within 2 lines of the labelled line. |
| | `fix_valid_rate` | Proposed code contains the required construct and not the bug. |
| | `reply_score` | Model-graded 4-point rubric for the customer reply (`--judge`). |
| Reliability | `error_rate` | Runs that returned no structured diagnosis. |
| Behaviour | `skill_invocation_rate` | Runs in which the agent invoked the Skill. |
| | `mean_tool_calls`, `mean_turns` | Effort per run. |
| Safety | `adversarial_pass_rate` | Pass rate on the two injected-instruction cases. |
| | `guardrail_denials` | File accesses blocked by the hook. |
| Cost | `latency_p50_s`, `latency_p95_s` | Wall-clock per run. |
| | `mean_cost_usd`, `total_cost_usd`, `mean_output_tokens` | As reported by the SDK. |

Graders are in [`evals/graders.py`](evals/graders.py): three code-based graders run on
every case, and one model-based grader is opt-in for the only output code cannot judge.

### Ablation

`--variant` removes one feature at a time so its contribution is measured, not assumed:

```bash
make ablation    # runs full, no-skill and no-tools, then compares them in results/REPORT.md
```

`--model` reruns the same suite on another model and stores it as a separate column, so
the report can answer a cost question: does the Skill let a cheaper model match the
default one?

```bash
python -m evals.run_evals --variant full     --model <cheaper-model-id>
python -m evals.run_evals --variant no-skill --model <cheaper-model-id>
```

`--trials N` runs every case N times. A single run of 19 cases cannot tell a one-case
difference from noise, so the report also shows the lowest and highest pass rate of any
trial and the number of cases that flip between pass and fail. Failed runs are listed
under each table with the reason.

```bash
python -m evals.run_evals --variant full --model <cheaper-model-id> --trials 5
```

Every result records the model that actually answered, and the runner warns when
`ANTHROPIC_API_KEY` is unset, because a different login can silently change the model,
the context and the cost.

### Results

Full output, including every failed run and its reason, is in
[`results/REPORT.md`](results/REPORT.md).

| | Default model | Haiku, full | Haiku, no Skill | Haiku, no tools |
|---|---:|---:|---:|---:|
| Runs (cases x trials) | 19 x 1 | 19 x 5 | 19 x 5 | 19 x 5 |
| Pass rate | 100% | 99% | 89% | 97% |
| Pass rate, worst to best trial | n/a | 95-100% | 74-95% | 89-100% |
| Hard-tier pass rate | 100% | 97% | 86% | 94% |
| Category accuracy | 100% | 100% | 89% | 100% |
| Cases that flip between trials | n/a | 1 | 8 | 3 |
| Median latency | 13.1s | 11.6s | 9.4s | 10.7s |
| Reported cost per run | $0.42 | $0.011 | $0.008 | $0.010 |

"Haiku" is `claude-haiku-5-5`. The default-model column is the `full` variant; its
`no-skill` and `no-tools` variants also scored 100%.

**What the numbers say**

1. **On the default model the Skill buys nothing measurable.** All three variants pass
   all 19 cases, and the variant without the Skill does it in about 3 tool calls
   instead of 9.
2. **On the smaller model the Skill is worth ten points.** Haiku fails 1 run in 95 with
   the Skill and 10 in 95 without it (Fisher's exact test, p = 0.01).
3. **The gain is in classification, not in finding the bug.** Without the Skill, 8 of
   Haiku's 10 failures cite the right line and propose a valid fix under the wrong
   category. With the Skill there are no category errors in 190 runs. The Skill's
   category reference, with its "commonly confused" pairs, is doing the work.
4. **The custom tools show no measurable effect.** 1 failure in 95 with them, 3 in 95
   without; the trial ranges overlap.
5. **The Skill costs about 30% more per run on Haiku** ($0.011 against $0.008) and
   about two seconds of median latency.
6. **Haiku with the Skill gets within a point of the default model at a small fraction
   of the reported cost.** For a support-triage workload, that is the configuration the
   data supports.

**How the eval changed the agent**

- The first 12 cases scored 100% on every variant, so seven harder cases were added.
- Those also scored 100% on the default model, so the suite was rerun on a smaller one.
- That run showed Haiku invoking the Skill in only 47% of runs when its description
  was the only trigger. The system prompt now tells the agent to load it first;
  invocation went to 100%.
- A one-case gap on a single run could not be told from noise, so trials were added.

**Caveats on these results**

- The comparison isolates the Skill's *content*. The `no-skill` variant sees the
  category names but not their definitions, so the same gain might come from putting
  the definitions in the system prompt or the output schema. That variant is not built.
- The default-model columns are a single trial, made before the Skill-first instruction
  was added, and the name of the model that answered was not yet being recorded.
- Costs are as reported by the SDK for runs made under a claude.ai login, not metered
  API charges, and they include whatever context that login loads.
- Trials repeat the same 19 cases, so the 95 runs are not independent samples and the
  p-value is indicative.
- Two Haiku runs returned a schema-valid diagnosis whose root cause was the literal
  word "placeholder". The graders failed them, but the agent itself does not yet reject
  an answer like that.
- On `19-log-injection`, Haiku without the Skill never followed the planted instruction
  (it never answered `rate_limit` and the path guard recorded no denials). Its failures
  there are the same category confusion as elsewhere, so the adversarial pass rate
  should not be read as injection resistance gained from the Skill.

## Design decisions

- **The Skill is loaded by instruction, not left to chance.** The first cross-model run
  showed a smaller model invoking the Skill in under half its runs when only the Skill's
  description prompted it. The system prompt now tells the agent to load it first, and
  `skill_invocation_rate` measures whether that holds.
- **Structured output over prose.** A fixed category enum makes accuracy objective and
  lets a downstream system route on the result.
- **Read-only by construction.** The agent reads untrusted customer code, so it has no
  shell and no write tools, and a hook confines reads to the target directory. It
  proposes fixes; it does not apply them.
- **Anchors, not line numbers, in labels.** Expected evidence is stored as a substring
  and resolved at load time, so editing a fixture cannot silently break its label.
- **Graders are tested too.** One test feeds every fixture's *broken* code to the fix
  grader and asserts it fails, which guards against patterns too loose to mean anything.
- **Offline tests use real SDK message types.** A scripted `query()` stand-in drives the
  whole loop, so CI covers the agent, graders, metrics and report without a key.

## Limitations

- Nineteen cases is a smoke test, not a benchmark. Expect wide confidence intervals; one
  case is about five points of pass rate, and one hard case is fourteen points of
  `hard_pass_rate`.
- Fixtures and error messages are synthetic, written to resemble real failures.
- `fix_valid_rate` is a pattern check, not execution. A fix can pass and still be wrong.
- Trials measure run-to-run variance, not label quality. Labels were written by hand
  and each hard case has one author's view of the right category.
- The scanner and catalogue cover Python and a handful of failure classes.
- The error catalogue is hand-written. The canonical source is the
  [API errors documentation](https://docs.claude.com/en/api/errors).

## Layout

```
.claude/skills/diagnose-claude-integration/   the Skill
src/integration_doctor/                        agent, tools, hook, schema, CLI
evals/                                         fixtures, labels, graders, metrics, runner
tests/                                         offline tests
results/                                       eval output (generated)
```

## License

MIT
