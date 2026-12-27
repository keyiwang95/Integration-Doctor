---
name: diagnose-claude-integration
description: Step-by-step procedure for diagnosing a failing Claude API integration from a customer's code and error logs. Use whenever asked to diagnose, debug or troubleshoot code that calls the Claude / Anthropic API, an error from that API, or unexpected output from such an integration.
---

# Diagnose a Claude API integration

Follow these steps in order. Do not write the diagnosis until step 4 is done.

## 1. Collect the symptom

- `Glob` the project directory for logs (`*.log`, `*.txt`) and source files.
- Read the log first. Extract three things: the **exception or HTTP status**, the
  **error type / message**, and the **file and line of the last frame in the
  customer's own code** (not a frame inside a library).

## 2. Ground the error

- If the `mcp__doctor__lookup_error` tool is available, call it with the status, error
  type and message together. Use the result as a shortlist of hypotheses.
- If the log shows no API error at all (the call returned and something later failed),
  keep `not_api_issue` on the shortlist.

## 3. Inspect the code

- Read the file named in the traceback, in full. Short files are cheaper to read than
  to guess about.
- If `mcp__doctor__static_scan` is available, run it on each Python file that calls the
  API. Findings are leads; a finding that the log does not explain is not the root
  cause, at most a side note.
- Read any config next to the code (`.env`, `*.env`, `*.toml`, `*.yaml`) when the
  hypothesis involves keys, model ids or settings.

## 4. Confirm before concluding

A root cause is confirmed only when all three hold:

1. The line you cite exists and says what you claim (quote it verbatim, with its
   line number from `Read`).
2. That line explains the **exact** error in the log, not just a plausible error.
3. Your fix would change that line or the lines around it.

If two causes are present, report the one that produces the error in the log. Mention
the other in `customer_reply` as a follow-up.

## 5. Choose the category

Pick exactly one. See [reference/categories.md](reference/categories.md) for the
definition of each and the pairs that are commonly confused, especially:

- `truncation` vs `response_parsing`: a JSON parse error on model output is
  `truncation` when the output was cut off by `max_tokens`; it is `response_parsing`
  when the code reads the wrong field.
- `not_api_issue`: the API call succeeded and the customer's own logic failed.

## 6. Write the result

- `evidence`: the line(s) that are wrong, from the customer's files. Never cite the log
  as the faulty line.
- `fix.code`: the corrected snippet as it should read afterwards. No diff markers, no
  commented-out old code, smallest change that works.
- `confidence`: `high` only if step 4 fully held; `low` if you could not find the line.
- `customer_reply`: follow [reference/customer-reply.md](reference/customer-reply.md).
