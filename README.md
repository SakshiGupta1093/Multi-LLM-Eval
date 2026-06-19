# Multi-LLM Comparison & Eval Platform

Type one prompt, fan it out to **Claude, GPT-4, and Gemini** in parallel (all via
OpenRouter), display the three responses side by side, and have a separate
**LLM-as-judge** score each one on accuracy, conciseness, and reasoning.

```
┌────────────┐   POST /api/compare   ┌──────────────────────────┐
│  React +   │ ────────────────────► │  FastAPI backend         │
│  TypeScript│                       │                          │
│  frontend  │                       │  1. fan-out (asyncio)    │
│            │                       │     ├─ Claude            │
│            │ ◄──────────────────── │     ├─ GPT-4   } parallel│
│  3 cards + │   responses + scores  │     └─ Gemini            │
│  score bars│                       │  2. LLM judge → JSON     │
└────────────┘                       │     (Pydantic-validated) │
                                     └────────────┬─────────────┘
                                                  │ OpenRouter
                                                  ▼
                                    api.openrouter.ai (all models)
```

## Project structure

```
multi-llm-eval/
├── backend/                 FastAPI service
│   ├── app/
│   │   ├── main.py          routes + fan-out + judge orchestration
│   │   ├── config.py        env-driven settings (judge model, key, CORS)
│   │   ├── catalog.py       selectable model catalog + selection limits
│   │   ├── schemas.py       Pydantic request/response + judge validation
│   │   ├── openrouter.py    async OpenRouter (OpenAI-compatible) client
│   │   ├── judge.py         LLM-as-judge call + JSON parsing/validation
│   │   └── prompts.py       judge system/user prompt construction
│   ├── requirements.txt
│   └── .env.example
└── frontend/                React + TypeScript (Vite)
    ├── src/
    │   ├── App.tsx           page + state (prompt, model selection)
    │   ├── api.ts            POST /api/compare
    │   ├── types.ts          mirrors backend schemas
    │   ├── models.ts         model catalog (mirrors backend catalog.py)
    │   └── components/       ModelSelector, PromptBox, ResultCard, ScoreBar
    └── package.json
```

## Quickstart

### 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env        # set OPENROUTER_API_KEY (https://openrouter.ai/keys)
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (separate terminal)

```bash
cd frontend
npm install
npm run dev                 # http://localhost:5173
```

Vite proxies `/api/*` to the backend on port 8000, so there's no CORS fuss in
development. Open http://localhost:5173 and ask away.

## Configuration

All knobs live in `backend/.env` (see `backend/.env.example`):

| Variable | Purpose |
|---|---|
| `OPENROUTER_API_KEY` | **Required.** Your OpenRouter key. |
| `MODEL_JUDGE` | The model that scores the responses. |
| `MAX_TOKENS`, `REQUEST_TIMEOUT_SECONDS` | Generation limits. |
| `CORS_ORIGINS` | Allowed frontend origins (for non-proxied setups). |

The **contestant models are chosen in the UI** (checkboxes, 2 to 4 at a time),
not in `.env`. The selectable list lives in `backend/app/catalog.py` and is
mirrored in `frontend/src/models.ts`; the backend re-validates every selection.

> **Verify model slugs** against https://openrouter.ai/models — provider slugs
> change as new versions ship. Every model (including Claude) is called through
> OpenRouter's OpenAI-compatible endpoint, so swapping a model is a one-line
> `.env` change.

## Notes

- A single model failing does **not** fail the request: its `error` is captured
  and shown on its card; the others are still judged.
- The judge runs once over all successful responses and is forced to return a
  strict JSON object, validated server-side with Pydantic before reaching the UI.
