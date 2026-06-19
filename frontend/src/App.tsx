import { useState } from "react";
import { compare } from "./api";
import type { CompareResponse } from "./types";
import PromptBox from "./components/PromptBox";
import ResultCard from "./components/ResultCard";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<CompareResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(prompt: string) {
    setLoading(true);
    setError(null);
    try {
      const result = await compare(prompt);
      setData(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Multi-LLM Comparison &amp; Eval</h1>
        <p>
          One prompt, fanned out to Claude, GPT-4, and Gemini — then scored by an
          LLM judge on accuracy, conciseness, and reasoning.
        </p>
      </header>

      <PromptBox loading={loading} onSubmit={handleSubmit} />

      {error && <p className="error banner">⚠ {error}</p>}

      {data?.judge_error && (
        <p className="warning banner">Judge unavailable: {data.judge_error}</p>
      )}

      {loading && <p className="status">Querying models and judging…</p>}

      {data && (
        <section className="results-grid">
          {data.results.map((r) => (
            <ResultCard key={r.label} result={r} />
          ))}
        </section>
      )}
    </div>
  );
}
