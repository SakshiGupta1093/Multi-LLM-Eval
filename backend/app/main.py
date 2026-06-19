"""FastAPI app: receive a prompt, fan out to all models, then judge the results."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .catalog import AVAILABLE_MODELS, MAX_MODELS, MIN_MODELS, MODELS_BY_SLUG
from .config import Settings, get_settings
from .judge import JudgeError, judge_responses
from .openrouter import OpenRouterClient, OpenRouterError
from .schemas import CompareRequest, CompareResponse, ModelResult


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Hold one shared httpx client for the app's lifetime (connection reuse)."""
    settings = get_settings()
    timeout = httpx.Timeout(settings.request_timeout_seconds)
    async with httpx.AsyncClient(timeout=timeout) as http_client:
        app.state.settings = settings
        app.state.http_client = http_client
        yield


app = FastAPI(title="Multi-LLM Comparison & Eval", lifespan=lifespan)


def _configure_cors(app: FastAPI, settings: Settings) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["*"],
        allow_headers=["*"],
    )


_configure_cors(app, get_settings())


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/models")
async def models() -> dict[str, object]:
    """Expose the selectable model catalog, judge, and selection limits."""
    settings: Settings = app.state.settings
    return {
        "available": [m.model_dump() for m in AVAILABLE_MODELS],
        "judge": settings.model_judge,
        "min_models": MIN_MODELS,
        "max_models": MAX_MODELS,
    }


async def _call_one(
    client: OpenRouterClient, label: str, model: str, prompt: str
) -> ModelResult:
    """Call a single contestant model; never raises — errors are captured."""
    messages = [{"role": "user", "content": prompt}]
    try:
        result = await client.chat(model=model, messages=messages)
        return ModelResult(
            label=label,
            model=model,
            content=result.content,
            latency_ms=result.latency_ms,
        )
    except OpenRouterError as exc:
        return ModelResult(label=label, model=model, error=str(exc))


@app.post("/api/compare", response_model=CompareResponse)
async def compare(req: CompareRequest) -> CompareResponse:
    settings: Settings = app.state.settings
    client = OpenRouterClient(settings, app.state.http_client)

    # Map each requested slug to its display name (used as the unique label).
    contestants = [(MODELS_BY_SLUG[slug].name, slug) for slug in req.models]

    # 1. Fan out to all selected contestants simultaneously.
    results = await asyncio.gather(
        *(
            _call_one(client, label, model, req.prompt)
            for label, model in contestants
        )
    )

    # 2. Judge only the responses that actually came back.
    labeled = {r.label: r.content for r in results if r.content is not None}
    judge_error: str | None = None
    if labeled:
        try:
            verdict = await judge_responses(client, settings, req.prompt, labeled)
            for r in results:
                if r.label in verdict.scores:
                    r.scores = verdict.scores[r.label]
        except JudgeError as exc:
            judge_error = str(exc)
    else:
        judge_error = "all model calls failed; nothing to judge"

    return CompareResponse(
        prompt=req.prompt, results=list(results), judge_error=judge_error
    )
