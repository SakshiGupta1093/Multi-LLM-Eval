"""The catalog of models a user may choose to compare.

This is the backend's source of truth for which model slugs are selectable and
how many may be picked at once. The frontend mirrors it in src/models.ts.
"""

from pydantic import BaseModel

MIN_MODELS = 2
MAX_MODELS = 4


class ModelInfo(BaseModel):
    slug: str  # OpenRouter model slug, e.g. "openai/gpt-4o"
    name: str  # human-friendly model name shown in the UI
    company: str  # provider, shown alongside the name


AVAILABLE_MODELS: list[ModelInfo] = [
    ModelInfo(slug="anthropic/claude-sonnet-4-5", name="Claude Sonnet 4.5", company="Anthropic"),
    ModelInfo(slug="anthropic/claude-opus-4-5", name="Claude Opus 4.5", company="Anthropic"),
    ModelInfo(slug="openai/gpt-4o", name="GPT-4o", company="OpenAI"),
    ModelInfo(slug="openai/gpt-4o-mini", name="GPT-4o mini", company="OpenAI"),
    ModelInfo(slug="google/gemini-2.5-pro", name="Gemini 2.5 Pro", company="Google"),
    ModelInfo(slug="google/gemini-flash-1.5", name="Gemini Flash 1.5", company="Google"),
    ModelInfo(slug="meta-llama/llama-3.1-8b-instruct", name="Llama 3.1 8B Instruct", company="Meta"),
]

MODELS_BY_SLUG: dict[str, ModelInfo] = {m.slug: m for m in AVAILABLE_MODELS}
ALLOWED_SLUGS: frozenset[str] = frozenset(MODELS_BY_SLUG)
