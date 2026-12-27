# Categories

Choose the one category that names the root cause of the error in the log.

| Category | Use when | Typical signal |
|---|---|---|
| `auth` | The key is missing, wrong, or read from the wrong place | HTTP 401 `authentication_error`, 403 `permission_error` |
| `invalid_model` | The model id does not exist or is not available | HTTP 404 `not_found_error` naming a model |
| `missing_required_param` | A required request field is absent | SDK `TypeError` about missing arguments, or 400 "field required" |
| `system_role_in_messages` | The system prompt is sent as a message | 400 complaining about a `system` role in `messages` |
| `missing_header` | A raw HTTP call omits a required header | 400 naming a header such as `anthropic-version` |
| `response_parsing` | The request succeeded; the code reads the response with the wrong shape | `AttributeError` / `KeyError` / `TypeError` on the response object |
| `tool_result_protocol` | A `tool_use` block is not answered by a matching `tool_result` | 400 mentioning `tool_use` ids without `tool_result` |
| `rate_limit` | Too many requests, or overload, with no backoff | HTTP 429 `rate_limit_error`, 529 `overloaded_error` |
| `truncation` | Output hit `max_tokens` and was used as if complete | `stop_reason` of `max_tokens`; JSON that ends mid-string |
| `streaming_required` | A long generation was sent without streaming | SDK error asking for streaming; timeouts on very large `max_tokens` |
| `not_api_issue` | The Claude call worked; the bug is elsewhere in the customer's code | Traceback ends in customer logic after the call returned |
| `other` | None of the above | |

## Commonly confused

- **`truncation` vs `response_parsing`.** Both can surface as a parse error. Check
  `max_tokens` against the size of the output requested. A small limit plus a JSON
  error that says "unterminated" is truncation.
- **`missing_required_param` vs `system_role_in_messages`.** Both are 400-class. Read
  the message: one names a missing field, the other names a bad role.
- **`rate_limit` vs `auth`.** A 429 is never a key problem, even if it starts right
  after a key rotation.
- **`not_api_issue` vs everything else.** If the log contains no API error and the
  failing line does not touch the response object, it is not an API issue.
