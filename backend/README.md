# Backend — Multi-LLM Comparison & Eval

FastAPI service that fans a prompt out to Claude, GPT-4, and Gemini (all via
OpenRouter), then runs a separate LLM-as-judge call to score each response on
accuracy, conciseness, and reasoning.

## Setup

```bash
cd backend
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS/Linux:         source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env      # then edit .env and set OPENROUTER_API_KEY
```

Get an API key at https://openrouter.ai/keys. Verify the model slugs in `.env`
against https://openrouter.ai/models — the defaults may drift over time.

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

- Health check: `GET http://localhost:8000/api/health`
- Configured models: `GET http://localhost:8000/api/models`
- Interactive docs: `http://localhost:8000/docs`

## API

`POST /api/compare`

```json
{ "prompt": "Explain how a hash map works." }
```

Returns each model's response plus judge scores:

```json
{
  "prompt": "Explain how a hash map works.",
  "results": [
    {
      "label": "Claude",
      "model": "anthropic/claude-sonnet-4.5",
      "content": "...",
      "latency_ms": 2143,
      "scores": { "accuracy": 9, "conciseness": 8, "reasoning": 9, "rationale": "..." }
    }
  ],
  "judge_error": null
}
```

## Design notes

- **One HTTP client** is held for the app lifetime (`lifespan`) for connection reuse.
- **Contestants run concurrently** via `asyncio.gather`; a single model failing
  does not fail the request — its `error` field is populated instead.
- **The judge** is a separate call (`app/judge.py`) using `response_format:
  {type: json_object}` plus Pydantic validation (`JudgeVerdict`). Only models
  that returned content are scored.
