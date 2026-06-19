"""Application configuration, loaded from environment / .env file."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openrouter_api_key: str = Field(..., alias="OPENROUTER_API_KEY")
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_app_url: str = Field("http://localhost:5173", alias="OPENROUTER_APP_URL")
    openrouter_app_title: str = Field("Multi-LLM Eval", alias="OPENROUTER_APP_TITLE")

    # Contestant models, fanned out in parallel.
    model_claude: str = Field("anthropic/claude-sonnet-4.5", alias="MODEL_CLAUDE")
    model_gpt: str = Field("openai/gpt-4o", alias="MODEL_GPT")
    model_gemini: str = Field("google/gemini-2.5-pro", alias="MODEL_GEMINI")

    # Judge model.
    model_judge: str = Field("anthropic/claude-sonnet-4.5", alias="MODEL_JUDGE")

    request_timeout_seconds: float = Field(90.0, alias="REQUEST_TIMEOUT_SECONDS")
    max_tokens: int = Field(1024, alias="MAX_TOKENS")

    cors_origins: str = Field(
        "http://localhost:5173,http://127.0.0.1:5173", alias="CORS_ORIGINS"
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def contestants(self) -> list[tuple[str, str]]:
        """(display label, model slug) pairs, in display order."""
        return [
            ("Claude", self.model_claude),
            ("GPT-4", self.model_gpt),
            ("Gemini", self.model_gemini),
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
