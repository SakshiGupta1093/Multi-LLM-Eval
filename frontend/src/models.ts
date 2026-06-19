// Selectable model catalog. Mirrors backend/app/catalog.py (the backend is the
// authority and re-validates every selection).

export interface ModelInfo {
  slug: string;
  name: string;
  company: string;
}

export const MIN_MODELS = 2;
export const MAX_MODELS = 4;

export const MODEL_CATALOG: ModelInfo[] = [
  { slug: "anthropic/claude-sonnet-4-5", name: "Claude Sonnet 4.5", company: "Anthropic" },
  { slug: "anthropic/claude-opus-4-5", name: "Claude Opus 4.5", company: "Anthropic" },
  { slug: "openai/gpt-4o", name: "GPT-4o", company: "OpenAI" },
  { slug: "openai/gpt-4o-mini", name: "GPT-4o mini", company: "OpenAI" },
  { slug: "google/gemini-2.5-pro", name: "Gemini 2.5 Pro", company: "Google" },
  { slug: "google/gemini-flash-1.5", name: "Gemini Flash 1.5", company: "Google" },
  { slug: "meta-llama/llama-3.1-8b-instruct", name: "Llama 3.1 8B Instruct", company: "Meta" },
];

// Pre-selected on first load (3 models, within the 2-4 range).
export const DEFAULT_SELECTED: string[] = [
  "anthropic/claude-sonnet-4-5",
  "openai/gpt-4o",
  "google/gemini-2.5-pro",
];
