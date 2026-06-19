// Mirrors the backend Pydantic schemas in backend/app/schemas.py.

export interface Scores {
  accuracy: number;
  conciseness: number;
  reasoning: number;
  rationale: string;
}

export interface ModelResult {
  label: string;
  model: string;
  content: string | null;
  error: string | null;
  latency_ms: number | null;
  scores: Scores | null;
}

export interface CompareResponse {
  prompt: string;
  results: ModelResult[];
  judge_error: string | null;
}
