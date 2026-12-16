"""The one Decision Models call all three tools make: POST https://api.decisionmodels.io/v1/systemone.

Pure functions (build_request, parse_answer) are separate from the network call so they are unit-testable
without dify_plugin or network access.
"""

from typing import Any

BASE_URL = "https://api.decisionmodels.io"
CLIENT = "dify-plugin-decisionmodels/0.1.1"
QUESTION_KEY = "q"
REGIONS = {"eu": "eu", "global": "global"}
MODELS = ("s1-fast", "s1-pro")


class DecisionModelsError(Exception):
    pass


def split_lines(text: str) -> list[str]:
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def _label_and_description(line: str) -> tuple[str, str | None]:
    """'support: help with setup' -> ('support', 'help with setup'); 'support' -> ('support', None)."""
    label, sep, description = line.partition(":")
    return (label.strip(), description.strip() or None) if sep else (line, None)


def choice_question(instruction: str, options_text: str) -> dict[str, Any]:
    pairs = [_label_and_description(line) for line in split_lines(options_text)]
    labels = [label for label, _ in pairs]
    if len(set(labels)) < 2:
        raise DecisionModelsError("Options: give at least two different options, one per line.")
    return {"type": "choice", "instructions": instruction, "criteria": {label: desc for label, desc in pairs}}


def score_question(instruction: str, levels_text: str) -> dict[str, Any]:
    levels = split_lines(levels_text)
    if len(levels) < 2:
        raise DecisionModelsError("Levels: give at least two levels, lowest first, one per line.")
    return {"type": "score", "instructions": instruction, "criteria": levels}


def boolean_question(instruction: str, true_means: str | None = None, false_means: str | None = None) -> dict[str, Any]:
    question: dict[str, Any] = {"type": "noul", "instructions": instruction}
    criteria = {k: v for k, v in (("true", true_means), ("false", false_means)) if v}
    if criteria:
        question["criteria"] = criteria
    return question


def build_request(credentials: dict[str, Any], state: str, question: dict[str, Any], model: str) -> tuple[dict, dict]:
    """Return (headers, json_body) for POST /v1/systemone."""
    if not credentials.get("api_key"):
        raise DecisionModelsError("Decision Models API key is not configured.")
    headers = {"Authorization": f"Bearer {credentials['api_key']}", "User-Agent": CLIENT}
    # New connections omit region and use EU hosting. Preserve the routing of saved
    # connections during the transition, including key_default (no S1-Region header).
    region = REGIONS.get(credentials.get("region") or "eu")
    if region:
        headers["S1-Region"] = region
    return headers, {"model": model if model in MODELS else "s1-fast", "state": state, "questions": {QUESTION_KEY: question}}


def parse_answer(response: dict[str, Any]) -> dict[str, Any]:
    """Return the answer for QUESTION_KEY plus decision metadata."""
    answer = (response.get("answers") or {}).get(QUESTION_KEY)
    if not isinstance(answer, dict):
        raise DecisionModelsError("Decision Models returned no answer for the question.")
    return {**answer, "decision_id": response.get("id"), "model": response.get("model"), "tier": response.get("tier"),
            "input_tokens": (response.get("usage") or {}).get("input_tokens")}


def ask(credentials: dict[str, Any], state: str, question: dict[str, Any], model: str = "s1-fast") -> dict[str, Any]:
    import httpx  # lazy: keeps the pure functions importable without the plugin runtime

    headers, body = build_request(credentials, state, question, model)
    try:
        response = httpx.post(BASE_URL + "/v1/systemone", json=body, headers=headers, timeout=30)
    except httpx.HTTPError as error:
        raise DecisionModelsError(f"Decision Models connection failed: {type(error).__name__}") from None
    if response.status_code != 200:
        try:
            error_body = response.json().get("error", {})
            detail = f"{error_body.get('code', '')}: {error_body.get('message', '')}".strip(": ")
        except (ValueError, AttributeError):
            detail = response.reason_phrase
        raise DecisionModelsError(f"Decision Models HTTP {response.status_code} {detail}")
    return parse_answer(response.json())
