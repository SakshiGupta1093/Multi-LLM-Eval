"""Pydantic models: API request/response contract and judge output validation."""

from pydantic import BaseModel, Field, field_validator

from .catalog import ALLOWED_SLUGS, MAX_MODELS, MIN_MODELS


# ---------- Request ----------


class CompareRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=20_000)
    models: list[str] = Field(..., min_length=MIN_MODELS, max_length=MAX_MODELS)

    @field_validator("models")
    @classmethod
    def _validate_models(cls, v: list[str]) -> list[str]:
        if len(set(v)) != len(v):
            raise ValueError("duplicate models in selection")
        unknown = sorted(set(v) - ALLOWED_SLUGS)
        if unknown:
            raise ValueError(f"unknown model slug(s): {', '.join(unknown)}")
        return v


# ---------- Judge output (structured JSON returned by the LLM-as-judge) ----------


class Scores(BaseModel):
    """Per-response scores on a 1-10 scale. This schema is what we force the
    judge to emit and validate against — bad/extra fields are rejected."""

    accuracy: int = Field(..., ge=1, le=10)
    conciseness: int = Field(..., ge=1, le=10)
    reasoning: int = Field(..., ge=1, le=10)
    rationale: str = Field("", max_length=2000)


class JudgeVerdict(BaseModel):
    """The full object the judge returns: one Scores entry keyed by label."""

    scores: dict[str, Scores]


# ---------- API response ----------


class ModelResult(BaseModel):
    label: str  # "Claude", "GPT-4", "Gemini"
    model: str  # the OpenRouter slug actually used
    content: str | None = None  # the model's answer, or None on error
    error: str | None = None  # populated if the call failed
    latency_ms: int | None = None
    scores: Scores | None = None  # filled in after judging


class CompareResponse(BaseModel):
    prompt: str
    results: list[ModelResult]
    judge_error: str | None = None  # populated if judging failed wholesale
