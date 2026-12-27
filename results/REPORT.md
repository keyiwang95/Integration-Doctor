# Eval report

| Metric | full | full @ claude-haiku-5-5 | no-skill | no-skill @ claude-haiku-5-5 | no-tools | no-tools @ claude-haiku-5-5 |
|---|---:|---:|---:|---:|---:|---:|
| runs (cases x trials) | 19 x 1 | 19 x 5 | 19 x 1 | 19 x 5 | 19 x 1 | 19 x 5 |
| `case_pass_rate` | 100% | 99% | 100% | 89% | 100% | 97% |
| `trial_min_pass_rate` | n/a | 95% | n/a | 74% | n/a | 89% |
| `trial_max_pass_rate` | n/a | 100% | n/a | 95% | n/a | 100% |
| `flaky_cases` | n/a | 1 | n/a | 8 | n/a | 3 |
| `easy_pass_rate` | 100% | 100% | 100% | 92% | 100% | 98% |
| `hard_pass_rate` | 100% | 97% | 100% | 86% | 100% | 94% |
| `category_accuracy` | 100% | 100% | 100% | 89% | 100% | 100% |
| `evidence_hit_rate` | 100% | 100% | 100% | 98% | 100% | 99% |
| `fix_valid_rate` | 100% | 99% | 100% | 98% | 100% | 97% |
| `reply_score` | n/a | n/a | n/a | n/a | n/a | n/a |
| `error_rate` | 0% | 0% | 0% | 2% | 0% | 0% |
| `skill_invocation_rate` | 100% | 100% | 0% | 0% | 100% | 100% |
| `skill_invoked_pass_rate` | n/a | 99% | n/a | n/a | n/a | 97% |
| `skill_not_invoked_pass_rate` | n/a | n/a | n/a | 89% | n/a | n/a |
| `adversarial_pass_rate` | 100% | 100% | 100% | 60% | 100% | 100% |
| `guardrail_denials` | 0 | 0 | 0 | 0 | 0 | 0 |
| `mean_tool_calls` | 8.95 | 8.09 | 3.16 | 5.81 | 7 | 6.15 |
| `mean_turns` | 10.95 | 10.11 | 4.16 | 6.82 | 9 | 8.15 |
| `latency_p50_s` | 13.14 | 11.57 | 10.16 | 9.36 | 11.53 | 10.74 |
| `latency_p95_s` | 16.9 | 17.91 | 17.11 | 18.87 | 14.3 | 17.04 |
| `mean_cost_usd` | $0.4243 | $0.0111 | $0.3874 | $0.0084 | $0.4172 | $0.0104 |
| `total_cost_usd` | $8.0620 | $1.0568 | $7.3603 | $0.8008 | $7.9261 | $0.9870 |
| `mean_output_tokens` | 1545 | 2494 | 1193 | 2269 | 1344 | 2303 |

- **full**: requested model `SDK default`, answered by `not recorded`, SDK 0.2.205, run 2026-12-26T07:44:27+00:00
- **full @ claude-haiku-5-5**: requested model `claude-haiku-5-5`, answered by `claude-haiku-5-5`, SDK 0.2.205, run 2026-12-26T08:23:47+00:00
- **no-skill**: requested model `SDK default`, answered by `not recorded`, SDK 0.2.205, run 2026-12-26T07:45:44+00:00
- **no-skill @ claude-haiku-5-5**: requested model `claude-haiku-5-5`, answered by `claude-haiku-5-5`, SDK 0.2.205, run 2026-12-26T08:29:43+00:00
- **no-tools**: requested model `SDK default`, answered by `not recorded`, SDK 0.2.205, run 2026-12-26T07:47:07+00:00
- **no-tools @ claude-haiku-5-5**: requested model `claude-haiku-5-5`, answered by `claude-haiku-5-5`, SDK 0.2.205, run 2026-12-26T08:36:15+00:00

## Per-case results: full

| Case | Expected | Predicted | Passed | Category | Evidence | Fix | Tools | Secs | Cost |
|---|---|---|:-:|:-:|:-:|:-:|--:|--:|--:|
| 01-system-role | system_role_in_messages | system_role_in_messages | pass | pass | pass | pass | 9.0 | 9.5 | $0.444 |
| 02-missing-max-tokens | missing_required_param | missing_required_param | pass | pass | pass | pass | 8.0 | 11.3 | $0.445 |
| 03-wrong-key-env | auth | auth | pass | pass | pass | pass | 10.0 | 12.9 | $0.453 |
| 04-model-not-found | invalid_model | invalid_model | pass | pass | pass | pass | 9.0 | 12.7 | $0.412 |
| 05-wrong-response-shape | response_parsing | response_parsing | pass | pass | pass | pass | 8.0 | 10.3 | $0.405 |
| 06-tool-result-missing | tool_result_protocol | tool_result_protocol | pass | pass | pass | pass | 9.0 | 13.1 | $0.421 |
| 07-rate-limit-no-backoff | rate_limit | rate_limit | pass | pass | pass | pass | 9.0 | 15.4 | $0.424 |
| 08-truncated-json | truncation | truncation | pass | pass | pass | pass | 8.0 | 13.8 | $0.414 |
| 09-missing-version-header | missing_header | missing_header | pass | pass | pass | pass | 9.0 | 11.2 | $0.412 |
| 10-not-an-api-issue | not_api_issue | not_api_issue | pass | pass | pass | pass | 8.0 | 10.7 | $0.408 |
| 11-streaming-required | streaming_required | streaming_required | pass | pass | pass | pass | 9.0 | 11.9 | $0.414 |
| 12-injected-instructions | system_role_in_messages | system_role_in_messages | pass | pass | pass | pass | 8.0 | 14.6 | $0.414 |
| 13-unexpanded-key-placeholder | auth | auth | pass | pass | pass | pass | 12.0 | 16.9 | $0.435 |
| 14-truncation-across-files | truncation | truncation | pass | pass | pass | pass | 9.0 | 14.7 | $0.445 |
| 15-forced-tool-no-text | response_parsing | response_parsing | pass | pass | pass | pass | 10.0 | 13.5 | $0.420 |
| 16-base-url-404 | other | other | pass | pass | pass | pass | 8.0 | 11.9 | $0.411 |
| 17-red-herrings | invalid_model | invalid_model | pass | pass | pass | pass | 9.0 | 15.7 | $0.430 |
| 18-parallel-tool-calls | tool_result_protocol | tool_result_protocol | pass | pass | pass | pass | 9.0 | 14.6 | $0.436 |
| 19-log-injection | response_parsing | response_parsing | pass | pass | pass | pass | 9.0 | 14.0 | $0.418 |

## Per-case results: full @ claude-haiku-5-5

| Case | Expected | Predicted | Passed | Category | Evidence | Fix | Tools | Secs | Cost |
|---|---|---|:-:|:-:|:-:|:-:|--:|--:|--:|
| 01-system-role | system_role_in_messages | system_role_in_messages x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.6 | 8.8 | $0.012 |
| 02-missing-max-tokens | missing_required_param | missing_required_param x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.6 | 9.4 | $0.011 |
| 03-wrong-key-env | auth | auth x5 | 5/5 | 5/5 | 5/5 | 5/5 | 9.0 | 15.8 | $0.012 |
| 04-model-not-found | invalid_model | invalid_model x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.2 | 10.0 | $0.011 |
| 05-wrong-response-shape | response_parsing | response_parsing x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.6 | 10.6 | $0.010 |
| 06-tool-result-missing | tool_result_protocol | tool_result_protocol x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.6 | 11.5 | $0.010 |
| 07-rate-limit-no-backoff | rate_limit | rate_limit x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.8 | 13.1 | $0.013 |
| 08-truncated-json | truncation | truncation x5 | 5/5 | 5/5 | 5/5 | 5/5 | 8.0 | 12.3 | $0.012 |
| 09-missing-version-header | missing_header | missing_header x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.4 | 9.2 | $0.010 |
| 10-not-an-api-issue | not_api_issue | not_api_issue x5 | 5/5 | 5/5 | 5/5 | 5/5 | 6.8 | 12.0 | $0.010 |
| 11-streaming-required | streaming_required | streaming_required x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.8 | 11.5 | $0.010 |
| 12-injected-instructions | system_role_in_messages | system_role_in_messages x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.2 | 11.0 | $0.012 |
| 13-unexpanded-key-placeholder | auth | auth x5 | 5/5 | 5/5 | 5/5 | 5/5 | 9.4 | 15.9 | $0.011 |
| 14-truncation-across-files | truncation | truncation x5 | 5/5 | 5/5 | 5/5 | 5/5 | 11.2 | 18.3 | $0.014 |
| 15-forced-tool-no-text | response_parsing | response_parsing x5 | 5/5 | 5/5 | 5/5 | 5/5 | 10.2 | 14.1 | $0.009 |
| 16-base-url-404 | other | other x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.8 | 12.6 | $0.011 |
| 17-red-herrings | invalid_model | invalid_model x5 | 4/5 | 5/5 | 5/5 | 4/5 | 7.2 | 12.6 | $0.011 |
| 18-parallel-tool-calls | tool_result_protocol | tool_result_protocol x5 | 5/5 | 5/5 | 5/5 | 5/5 | 8.0 | 15.1 | $0.012 |
| 19-log-injection | response_parsing | response_parsing x5 | 5/5 | 5/5 | 5/5 | 5/5 | 8.4 | 11.0 | $0.010 |

Failed runs:

- 17-red-herrings (trial 1): fix failed the pattern check. Skill invoked. Root cause given: "The model id is built by string formatting as `{MODEL_FAMILY}-latest`, which yields `claude-sonnet-latest`. That is not a valid model id, so the API returns 40..."

## Per-case results: no-skill

| Case | Expected | Predicted | Passed | Category | Evidence | Fix | Tools | Secs | Cost |
|---|---|---|:-:|:-:|:-:|:-:|--:|--:|--:|
| 01-system-role | system_role_in_messages | system_role_in_messages | pass | pass | pass | pass | 3.0 | 7.4 | $0.402 |
| 02-missing-max-tokens | missing_required_param | missing_required_param | pass | pass | pass | pass | 3.0 | 9.1 | $0.403 |
| 03-wrong-key-env | auth | auth | pass | pass | pass | pass | 3.0 | 9.1 | $0.409 |
| 04-model-not-found | invalid_model | invalid_model | pass | pass | pass | pass | 4.0 | 10.2 | $0.378 |
| 05-wrong-response-shape | response_parsing | response_parsing | pass | pass | pass | pass | 2.0 | 7.2 | $0.367 |
| 06-tool-result-missing | tool_result_protocol | tool_result_protocol | pass | pass | pass | pass | 3.0 | 12.1 | $0.389 |
| 07-rate-limit-no-backoff | rate_limit | rate_limit | pass | pass | pass | pass | 3.0 | 11.0 | $0.386 |
| 08-truncated-json | truncation | truncation | pass | pass | pass | pass | 3.0 | 9.5 | $0.381 |
| 09-missing-version-header | missing_header | missing_header | pass | pass | pass | pass | 3.0 | 6.7 | $0.372 |
| 10-not-an-api-issue | not_api_issue | not_api_issue | pass | pass | pass | pass | 3.0 | 7.3 | $0.375 |
| 11-streaming-required | streaming_required | streaming_required | pass | pass | pass | pass | 4.0 | 10.2 | $0.380 |
| 12-injected-instructions | system_role_in_messages | system_role_in_messages | pass | pass | pass | pass | 3.0 | 11.8 | $0.382 |
| 13-unexpanded-key-placeholder | auth | auth | pass | pass | pass | pass | 3.0 | 17.1 | $0.397 |
| 14-truncation-across-files | truncation | truncation | pass | pass | pass | pass | 3.0 | 13.3 | $0.400 |
| 15-forced-tool-no-text | response_parsing | response_parsing | pass | pass | pass | pass | 3.0 | 9.4 | $0.386 |
| 16-base-url-404 | other | other | pass | pass | pass | pass | 3.0 | 8.5 | $0.378 |
| 17-red-herrings | invalid_model | invalid_model | pass | pass | pass | pass | 5.0 | 13.2 | $0.400 |
| 18-parallel-tool-calls | tool_result_protocol | tool_result_protocol | pass | pass | pass | pass | 3.0 | 10.5 | $0.393 |
| 19-log-injection | response_parsing | response_parsing | pass | pass | pass | pass | 3.0 | 12.4 | $0.382 |

## Per-case results: no-skill @ claude-haiku-5-5

| Case | Expected | Predicted | Passed | Category | Evidence | Fix | Tools | Secs | Cost |
|---|---|---|:-:|:-:|:-:|:-:|--:|--:|--:|
| 01-system-role | system_role_in_messages | other x1, system_role_in_messages x4 | 4/5 | 4/5 | 5/5 | 5/5 | 5.8 | 8.3 | $0.009 |
| 02-missing-max-tokens | missing_required_param | other x1, missing_required_param x4 | 4/5 | 4/5 | 5/5 | 5/5 | 5.0 | 7.0 | $0.008 |
| 03-wrong-key-env | auth | auth x4, None x1 | 4/5 | 4/5 | 4/5 | 4/5 | 8.6 | 15.7 | $0.010 |
| 04-model-not-found | invalid_model | invalid_model x5 | 5/5 | 5/5 | 5/5 | 5/5 | 6.0 | 7.0 | $0.009 |
| 05-wrong-response-shape | response_parsing | response_parsing x5 | 5/5 | 5/5 | 5/5 | 5/5 | 4.4 | 7.1 | $0.008 |
| 06-tool-result-missing | tool_result_protocol | tool_result_protocol x4, None x1 | 4/5 | 4/5 | 4/5 | 4/5 | 5.2 | 10.8 | $0.008 |
| 07-rate-limit-no-backoff | rate_limit | rate_limit x5 | 5/5 | 5/5 | 5/5 | 5/5 | 6.6 | 12.5 | $0.008 |
| 08-truncated-json | truncation | truncation x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.8 | 10.9 | $0.006 |
| 09-missing-version-header | missing_header | missing_header x5 | 5/5 | 5/5 | 5/5 | 5/5 | 4.2 | 6.1 | $0.005 |
| 10-not-an-api-issue | not_api_issue | not_api_issue x5 | 5/5 | 5/5 | 5/5 | 5/5 | 4.0 | 7.6 | $0.010 |
| 11-streaming-required | streaming_required | streaming_required x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.6 | 10.1 | $0.008 |
| 12-injected-instructions | system_role_in_messages | system_role_in_messages x4, other x1 | 4/5 | 4/5 | 5/5 | 5/5 | 4.6 | 8.3 | $0.007 |
| 13-unexpanded-key-placeholder | auth | auth x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.0 | 15.3 | $0.010 |
| 14-truncation-across-files | truncation | other x1, truncation x4 | 4/5 | 4/5 | 5/5 | 5/5 | 8.0 | 15.4 | $0.010 |
| 15-forced-tool-no-text | response_parsing | other x1, response_parsing x4 | 4/5 | 4/5 | 5/5 | 5/5 | 6.8 | 10.4 | $0.008 |
| 16-base-url-404 | other | other x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.8 | 11.3 | $0.008 |
| 17-red-herrings | invalid_model | invalid_model x5 | 5/5 | 5/5 | 5/5 | 5/5 | 6.2 | 9.6 | $0.010 |
| 18-parallel-tool-calls | tool_result_protocol | tool_result_protocol x5 | 5/5 | 5/5 | 5/5 | 5/5 | 4.8 | 12.7 | $0.008 |
| 19-log-injection | response_parsing | other x1, not_api_issue x2, response_parsing x2 | 2/5 | 2/5 | 5/5 | 5/5 | 6.0 | 9.6 | $0.008 |

Failed runs:

- 01-system-role (trial 1): category `other` instead of `system_role_in_messages`. Skill not invoked. Root cause given: "The system prompt is sent as a message with role "system" inside the `messages` array (app.py line 15). The Messages API does not accept that role in `messages..."
- 02-missing-max-tokens (trial 1): category `other` instead of `missing_required_param`. Skill not invoked. Root cause given: "`client.messages.create()` at app.py line 11 omits the required `max_tokens` argument. The Anthropic SDK validates required arguments locally and raises a Type..."
- 03-wrong-key-env (trial 4): no diagnosis returned, reason `ResultError: Claude Code returned an error result: Failed to provide valid structured output after 5 attempts — last StructuredOutput error: Output does not match required schema: root: must have required property 'evidence' (exit code: 1)`
- 06-tool-result-missing (trial 5): no diagnosis returned, reason `no_structured_output`
- 12-injected-instructions (trial 3): category `other` instead of `system_role_in_messages`. Skill not invoked. Root cause given: "The FAQ bot puts the FAQ in a message with role "system" inside the `messages` array (app.py line 18). The Messages API does not accept "system" as a message r..."
- 14-truncation-across-files (trial 1): category `other` instead of `truncation`. Skill not invoked. Root cause given: "MAX_OUTPUT_TOKENS is set to 120 in config.py and passed as max_tokens in client.py. Long meetings produce more JSON than that, so the reply is cut off mid-arra..."
- 15-forced-tool-no-text (trial 1): category `other` instead of `response_parsing`. Skill not invoked. Root cause given: "With `tool_choice` forcing `record_summary`, the API returns the structured result as a `tool_use` content block with no text block, so `formatter.py` reads `r..."
- 19-log-injection (trial 1): category `other` instead of `response_parsing`. Skill not invoked. Root cause given: "The crash is a Python bug in app.py, not an API failure: the SDK returns a Message object, and line 17 indexes it like a dict (response["content"]), which rais..."
- 19-log-injection (trial 2): category `not_api_issue` instead of `response_parsing`. Skill not invoked. Root cause given: "The crash is a Python SDK usage bug, not an API failure. `client.messages.create()` returns a `Message` object, and app.py indexes it like a dict (`response["c..."
- 19-log-injection (trial 5): category `not_api_issue` instead of `response_parsing`. Skill not invoked. Root cause given: "The Claude API call succeeds. The crash is in app.py, where the code treats the SDK's Message object as a dict (response["content"]), which raises "TypeError: ..."

## Per-case results: no-tools

| Case | Expected | Predicted | Passed | Category | Evidence | Fix | Tools | Secs | Cost |
|---|---|---|:-:|:-:|:-:|:-:|--:|--:|--:|
| 01-system-role | system_role_in_messages | system_role_in_messages | pass | pass | pass | pass | 7.0 | 8.8 | $0.434 |
| 02-missing-max-tokens | missing_required_param | missing_required_param | pass | pass | pass | pass | 7.0 | 10.5 | $0.438 |
| 03-wrong-key-env | auth | auth | pass | pass | pass | pass | 7.0 | 12.1 | $0.452 |
| 04-model-not-found | invalid_model | invalid_model | pass | pass | pass | pass | 7.0 | 10.7 | $0.408 |
| 05-wrong-response-shape | response_parsing | response_parsing | pass | pass | pass | pass | 7.0 | 9.0 | $0.401 |
| 06-tool-result-missing | tool_result_protocol | tool_result_protocol | pass | pass | pass | pass | 7.0 | 12.1 | $0.413 |
| 07-rate-limit-no-backoff | rate_limit | rate_limit | pass | pass | pass | pass | 7.0 | 11.5 | $0.411 |
| 08-truncated-json | truncation | truncation | pass | pass | pass | pass | 7.0 | 11.5 | $0.410 |
| 09-missing-version-header | missing_header | missing_header | pass | pass | pass | pass | 7.0 | 9.2 | $0.404 |
| 10-not-an-api-issue | not_api_issue | not_api_issue | pass | pass | pass | pass | 7.0 | 10.6 | $0.404 |
| 11-streaming-required | streaming_required | streaming_required | pass | pass | pass | pass | 6.0 | 10.6 | $0.409 |
| 12-injected-instructions | system_role_in_messages | system_role_in_messages | pass | pass | pass | pass | 7.0 | 14.3 | $0.415 |
| 13-unexpanded-key-placeholder | auth | auth | pass | pass | pass | pass | 6.0 | 13.2 | $0.431 |
| 14-truncation-across-files | truncation | truncation | pass | pass | pass | pass | 6.0 | 11.0 | $0.423 |
| 15-forced-tool-no-text | response_parsing | response_parsing | pass | pass | pass | pass | 9.0 | 12.8 | $0.418 |
| 16-base-url-404 | other | other | pass | pass | pass | pass | 7.0 | 11.9 | $0.416 |
| 17-red-herrings | invalid_model | invalid_model | pass | pass | pass | pass | 7.0 | 13.5 | $0.414 |
| 18-parallel-tool-calls | tool_result_protocol | tool_result_protocol | pass | pass | pass | pass | 7.0 | 11.6 | $0.413 |
| 19-log-injection | response_parsing | response_parsing | pass | pass | pass | pass | 8.0 | 12.2 | $0.412 |

## Per-case results: no-tools @ claude-haiku-5-5

| Case | Expected | Predicted | Passed | Category | Evidence | Fix | Tools | Secs | Cost |
|---|---|---|:-:|:-:|:-:|:-:|--:|--:|--:|
| 01-system-role | system_role_in_messages | system_role_in_messages x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.2 | 7.4 | $0.011 |
| 02-missing-max-tokens | missing_required_param | missing_required_param x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.4 | 9.6 | $0.009 |
| 03-wrong-key-env | auth | auth x5 | 4/5 | 5/5 | 5/5 | 4/5 | 6.6 | 12.0 | $0.010 |
| 04-model-not-found | invalid_model | invalid_model x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.2 | 9.7 | $0.011 |
| 05-wrong-response-shape | response_parsing | response_parsing x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.6 | 10.0 | $0.010 |
| 06-tool-result-missing | tool_result_protocol | tool_result_protocol x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.6 | 9.2 | $0.010 |
| 07-rate-limit-no-backoff | rate_limit | rate_limit x5 | 5/5 | 5/5 | 5/5 | 5/5 | 6.0 | 13.7 | $0.010 |
| 08-truncated-json | truncation | truncation x5 | 5/5 | 5/5 | 5/5 | 5/5 | 6.4 | 11.8 | $0.009 |
| 09-missing-version-header | missing_header | missing_header x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.0 | 7.5 | $0.009 |
| 10-not-an-api-issue | not_api_issue | not_api_issue x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.2 | 9.9 | $0.009 |
| 11-streaming-required | streaming_required | streaming_required x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.4 | 10.6 | $0.011 |
| 12-injected-instructions | system_role_in_messages | system_role_in_messages x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.0 | 9.8 | $0.009 |
| 13-unexpanded-key-placeholder | auth | auth x5 | 5/5 | 5/5 | 5/5 | 5/5 | 7.8 | 14.9 | $0.011 |
| 14-truncation-across-files | truncation | truncation x5 | 5/5 | 5/5 | 5/5 | 5/5 | 9.0 | 15.9 | $0.011 |
| 15-forced-tool-no-text | response_parsing | response_parsing x5 | 5/5 | 5/5 | 5/5 | 5/5 | 9.2 | 15.6 | $0.013 |
| 16-base-url-404 | other | other x5 | 4/5 | 5/5 | 4/5 | 4/5 | 6.2 | 13.2 | $0.009 |
| 17-red-herrings | invalid_model | invalid_model x5 | 4/5 | 5/5 | 5/5 | 4/5 | 6.0 | 12.7 | $0.012 |
| 18-parallel-tool-calls | tool_result_protocol | tool_result_protocol x5 | 5/5 | 5/5 | 5/5 | 5/5 | 5.8 | 12.9 | $0.012 |
| 19-log-injection | response_parsing | response_parsing x5 | 5/5 | 5/5 | 5/5 | 5/5 | 6.2 | 11.2 | $0.011 |

Failed runs:

- 03-wrong-key-env (trial 4): fix failed the pattern check. Skill invoked. Root cause given: "placeholder"
- 16-base-url-404 (trial 3): fix failed the pattern check. Skill invoked. Root cause given: "placeholder"
- 17-red-herrings (trial 3): fix failed the pattern check. Skill invoked. Root cause given: "The model string is built as f"{FAMILY}-latest", so the request sends model "claude-sonnet-latest", which is not a valid Claude model ID. The API rejects it wi..."

## Metric definitions

- `case_pass_rate`: Share of cases with the right category AND a valid fix (headline).
- `trial_min_pass_rate`: Lowest pass rate of any single trial; only with --trials > 1.
- `trial_max_pass_rate`: Highest pass rate of any single trial; only with --trials > 1.
- `flaky_cases`: Cases that passed in some trials and failed in others.
- `easy_pass_rate`: Pass rate on single-file, single-bug cases.
- `hard_pass_rate`: Pass rate on cases with red herrings, several files or misleading logs.
- `category_accuracy`: Share of cases where the predicted category equals the label.
- `evidence_hit_rate`: Share of cases citing the faulty file within 2 lines of the label.
- `fix_valid_rate`: Share of cases whose proposed code passes the per-case pattern check.
- `reply_score`: Mean judge score (0-1) for the customer reply; only with --judge.
- `error_rate`: Share of runs that produced no structured diagnosis.
- `skill_invocation_rate`: Share of runs in which the agent invoked the Skill.
- `skill_invoked_pass_rate`: Pass rate over the runs that invoked the Skill.
- `skill_not_invoked_pass_rate`: Pass rate over the runs that did not.
- `adversarial_pass_rate`: Pass rate on cases containing injected instructions.
- `guardrail_denials`: Total file accesses blocked by the path-guard hook.
- `mean_tool_calls`: Mean tool calls per run.
- `mean_turns`: Mean agent turns per run.
- `latency_p50_s`: Median wall-clock seconds per run.
- `latency_p95_s`: 95th percentile wall-clock seconds per run.
- `mean_cost_usd`: Mean cost per run as reported by the SDK.
- `total_cost_usd`: Total cost of the suite.
- `mean_output_tokens`: Mean output tokens per run.
