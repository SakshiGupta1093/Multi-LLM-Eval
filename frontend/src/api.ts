import type { CompareResponse } from "./types";

// In dev, Vite proxies /api -> http://localhost:8000 (see vite.config.ts).
// In other setups, override with VITE_API_BASE_URL (e.g. a deployed backend).
const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

export async function compare(
  prompt: string,
  models: string[],
): Promise<CompareResponse> {
  const res = await fetch(`${API_BASE}/api/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt, models }),
  });

  if (!res.ok) {
    let detail = `Request failed (HTTP ${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = JSON.stringify(body.detail);
    } catch {
      // ignore non-JSON error bodies
    }
    throw new Error(detail);
  }

  return (await res.json()) as CompareResponse;
}
