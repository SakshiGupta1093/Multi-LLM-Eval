import { useState } from "react";
import { compare } from "./api";
import type { CompareResponse } from "./types";
import { DEFAULT_SELECTED, MAX_MODELS, MIN_MODELS } from "./models";
import ModelSelector from "./components/ModelSelector";
import PromptBox from "./components/PromptBox";
import ResultCard from "./components/ResultCard";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState<string[]>(DEFAULT_SELECTED);
  const [data, setData] = useState<CompareResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const selectionValid =
    selected.length >= MIN_MODELS && selected.length <= MAX_MODELS;

  function toggleModel(slug: string) {
    setSelected((prev) => {
      if (prev.includes(slug)) return prev.filter((s) => s !== slug);
      if (prev.length >= MAX_MODELS) return prev; // ignore over-selection
      return [...prev, slug];
    });
  }

  async function handleSubmit(prompt: string) {
    setLoading(true);
    setError(null);
    try {
      const result = await compare(prompt, selected);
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
          Pick 2 to 4 models, send them one prompt, then an LLM judge scores each
          response on accuracy, conciseness, and reasoning.
        </p>
      </header>

      <ModelSelector
        selected={selected}
        disabled={loading}
        onToggle={toggleModel}
      />

      <PromptBox
        loading={loading}
        selectionValid={selectionValid}
        onSubmit={handleSubmit}
      />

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
