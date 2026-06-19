# Frontend — Multi-LLM Comparison & Eval

React + TypeScript (Vite). Sends a prompt to the backend's `/api/compare`,
renders the three model responses side by side, and shows judge scores under each.

## Run

```bash
npm install
npm run dev      # http://localhost:5173
```

`vite.config.ts` proxies `/api/*` to `http://localhost:8000` (the FastAPI
backend), so start the backend first. To point at a different/deployed backend,
set `VITE_API_BASE_URL` (see `.env.example`).

## Build

```bash
npm run build    # tsc --noEmit && vite build  ->  dist/
npm run preview  # serve the production build locally
```

## Files

- `src/api.ts` — the single `compare(prompt, models)` fetch call.
- `src/types.ts` — TypeScript mirror of the backend Pydantic schemas.
- `src/models.ts` — selectable model catalog (mirrors backend `catalog.py`).
- `src/components/ModelSelector.tsx` — checkboxes (2 to 4 models, grouped by company).
- `src/components/PromptBox.tsx` — input + submit (⌘/Ctrl+Enter).
- `src/components/ResultCard.tsx` — one model's response + scores.
- `src/components/ScoreBar.tsx` — a single 1 to 10 score bar.
