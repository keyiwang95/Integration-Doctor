"""A small, hand-written catalogue of common Claude API integration failures.

This is the data behind the ``lookup_error`` tool. It is deliberately short: the point is
to show the pattern (deterministic lookup the agent can ground itself in), not to mirror
the official documentation. Check https://docs.claude.com/en/api/errors for the canonical
list before relying on any entry.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class CatalogEntry:
    id: str
    keywords: tuple[str, ...]
    category: str
    meaning: str
    usual_causes: tuple[str, ...]
    fix: str


CATALOG: tuple[CatalogEntry, ...] = (
    CatalogEntry(
        id="http-401",
        keywords=("401", "authentication_error", "invalid x-api-key", "unauthorized"),
        category="auth",
        meaning="The API key is missing, malformed, revoked, or not the one the code thinks it is.",
        usual_causes=(
            "Reading a differently named environment variable than the one that is set",
            "A hard-coded placeholder key used as a fallback",
            "Whitespace or quotes around the key in a .env file",
        ),
        fix="Read the key from ANTHROPIC_API_KEY (the SDK default) and fail fast if it is absent.",
    ),
    CatalogEntry(
        id="http-404-model",
        keywords=("404", "not_found_error", "model:", "model not found"),
        category="invalid_model",
        meaning="The model id in the request does not exist or is not available to this account.",
        usual_causes=(
            "A typo or an invented alias",
            "A model id that has since been retired",
        ),
        fix="Use an id returned by the Models API (client.models.list()) and keep it in config.",
    ),
    CatalogEntry(
        id="missing-max-tokens",
        keywords=("max_tokens", "missing required arguments", "field required"),
        category="missing_required_param",
        meaning="The Messages API requires max_tokens on every request.",
        usual_causes=("Porting code from an API where the output limit is optional",),
        fix="Pass max_tokens explicitly, sized for the longest answer you expect.",
    ),
    CatalogEntry(
        id="system-role",
        keywords=("unexpected role", "system", "messages.0.role", "role"),
        category="system_role_in_messages",
        meaning="The Messages API takes the system prompt as a top-level `system` parameter; "
        "`messages` only accepts user and assistant turns.",
        usual_causes=("Reusing a chat-completions style message list",),
        fix='Move the system text to system="..." and remove the system entry from messages.',
    ),
    CatalogEntry(
        id="missing-version-header",
        keywords=("anthropic-version", "header is required", "requests.post", "httpx"),
        category="missing_header",
        meaning="Raw HTTP calls must send the anthropic-version header.",
        usual_causes=("Hand-rolled HTTP client instead of the SDK",),
        fix="Add the anthropic-version header, or switch to the official SDK which sets it.",
    ),
    CatalogEntry(
        id="response-shape",
        keywords=("attributeerror", "choices", "completion", "has no attribute", "message object"),
        category="response_parsing",
        meaning="A Messages response carries a list of content blocks; text is on blocks of "
        "type 'text', not on .choices or .completion.",
        usual_causes=("Parsing code written for a different provider or the legacy API",),
        fix="Read text from response.content, e.g. the .text of each block whose type is 'text'.",
    ),
    CatalogEntry(
        id="tool-result-missing",
        keywords=("tool_use", "tool_result", "tool_use_id", "without", "immediately after"),
        category="tool_result_protocol",
        meaning="Every tool_use block from the assistant must be answered in the next user "
        "message by a tool_result block carrying the same tool_use_id.",
        usual_causes=(
            "Sending the tool output back as plain text",
            "Dropping the assistant turn that contained the tool_use block",
        ),
        fix="Append the assistant content unchanged, then a user message whose content is a "
        "list of tool_result blocks with matching tool_use_id values.",
    ),
    CatalogEntry(
        id="http-429",
        keywords=("429", "rate_limit_error", "rate limit", "retry-after", "529", "overloaded"),
        category="rate_limit",
        meaning="Requests are arriving faster than the account's limits allow (429) or the "
        "API is temporarily overloaded (529). Both are retryable.",
        usual_causes=(
            "Unbounded concurrency",
            "Retries switched off (max_retries=0)",
            "No backoff, or ignoring the retry-after header",
        ),
        fix="Bound concurrency, leave SDK retries on, and back off using retry-after.",
    ),
    CatalogEntry(
        id="truncated-output",
        keywords=("jsondecodeerror", "unterminated", "stop_reason", "max_tokens", "truncated"),
        category="truncation",
        meaning="The response stopped because it hit max_tokens, so the text is incomplete.",
        usual_causes=("max_tokens set too low for the requested output", "stop_reason not checked"),
        fix="Raise max_tokens and check stop_reason == 'max_tokens' before parsing the output.",
    ),
    CatalogEntry(
        id="streaming-required",
        keywords=("streaming", "10 minutes", "long", "timeout", "stream"),
        category="streaming_required",
        meaning="Very long non-streaming requests are refused by the SDK or time out in transit.",
        usual_causes=("A very large max_tokens on a non-streaming call",),
        fix="Use client.messages.stream(...) (or stream=True) for long generations.",
    ),
)


def lookup(query: str, limit: int = 3) -> list[dict]:
    """Rank catalogue entries by how many of their keywords appear in ``query``."""
    q = query.lower()
    scored = [(sum(1 for k in e.keywords if k in q), e) for e in CATALOG]
    hits = sorted((s for s in scored if s[0] > 0), key=lambda s: -s[0])
    return [asdict(e) | {"score": score} for score, e in hits[:limit]]
