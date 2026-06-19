"""LLM-as-judge: score each candidate response with a single judge call."""

from __future__ import annotations

import json

from pydantic import ValidationError

from .config import Settings
from .openrouter import OpenRouterClient, OpenRouterError
from .prompts import JUDGE_SYSTEM_PROMPT, build_judge_user_message
from .schemas import JudgeVerdict


class JudgeError(Exception):
    """Raised when the judge call fails or returns unparseable/invalid output."""


def _extract_json(text: str) -> str:
    """Best-effort extraction of a JSON object from the model's reply.

    Most models honor response_format and return clean JSON, but some wrap it
    in prose or ```json fences. Fall back to slicing the outermost braces.
    """
    text = text.strip()
    if text.startswith("```"):
        # Strip a ```json ... ``` fence.
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[len("json"):]
        text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return text
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text


async def judge_responses(
    client: OpenRouterClient,
    settings: Settings,
    prompt: str,
    labeled_responses: dict[str, str],
) -> JudgeVerdict:
    """Run the judge over the successful responses and return validated scores.

    `labeled_responses` should contain only candidates that actually returned
    content (failed ones can't be scored).
    """
    if not labeled_responses:
        raise JudgeError("no successful responses to judge")

    messages = [
        {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
        {"role": "user", "content": build_judge_user_message(prompt, labeled_responses)},
    ]

    try:
        result = await client.chat(
            model=settings.model_judge,
            messages=messages,
            temperature=0,
            # Ask for a JSON object; widely supported across OpenRouter models.
            response_format={"type": "json_object"},
        )
    except OpenRouterError as exc:
        raise JudgeError(str(exc)) from exc

    raw = _extract_json(result.content)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise JudgeError(f"judge did not return valid JSON: {exc}") from exc

    try:
        return JudgeVerdict.model_validate(parsed)
    except ValidationError as exc:
        raise JudgeError(f"judge JSON failed schema validation: {exc}") from exc
