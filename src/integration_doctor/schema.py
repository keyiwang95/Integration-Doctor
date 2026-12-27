"""The structured diagnosis the agent must return.

The schema is passed to the SDK as ``output_format`` so the final answer arrives as
validated JSON on ``ResultMessage.structured_output`` instead of prose we have to parse.
A fixed category enum is what makes the eval's accuracy metric objective.
"""

from __future__ import annotations

CATEGORIES: list[str] = [
    "auth",  # 401/403: wrong, missing or mis-wired API key
    "invalid_model",  # 404: model id does not exist or is not available to the account
    "missing_required_param",  # a required request field (e.g. max_tokens) is absent
    "system_role_in_messages",  # system prompt sent as a message instead of the `system` param
    "missing_header",  # raw HTTP call without a required header (e.g. anthropic-version)
    "response_parsing",  # code reads the response with the wrong shape
    "tool_result_protocol",  # tool_use not answered by a matching tool_result block
    "rate_limit",  # 429/529 with no backoff or too much concurrency
    "truncation",  # output cut off at max_tokens and treated as complete
    "streaming_required",  # long request sent without streaming
    "not_api_issue",  # the failure is in the customer's own code, not the Claude call
    "other",
]

DIAGNOSIS_SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["category", "root_cause", "evidence", "fix", "confidence", "customer_reply"],
    "properties": {
        "category": {"type": "string", "enum": CATEGORIES},
        "root_cause": {
            "type": "string",
            "description": "One or two sentences naming the single underlying cause.",
        },
        "evidence": {
            "type": "array",
            "minItems": 1,
            "description": "Where in the customer's files the cause is visible.",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["file", "line", "quote"],
                "properties": {
                    "file": {"type": "string"},
                    "line": {"type": "integer", "minimum": 1},
                    "quote": {"type": "string", "description": "The exact line, verbatim."},
                },
            },
        },
        "fix": {
            "type": "object",
            "additionalProperties": False,
            "required": ["summary", "code"],
            "properties": {
                "summary": {"type": "string"},
                "code": {
                    "type": "string",
                    "description": "The corrected snippet as it should read after the fix "
                    "(not a diff, and without the broken lines).",
                },
            },
        },
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "customer_reply": {
            "type": "string",
            "description": "A short reply the support engineer can send to the customer.",
        },
    },
}
