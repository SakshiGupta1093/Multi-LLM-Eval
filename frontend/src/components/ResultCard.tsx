import type { ModelResult } from "../types";
import ScoreBar from "./ScoreBar";

interface Props {
  result: ModelResult;
}

export default function ResultCard({ result }: Props) {
  const { label, model, content, error, latency_ms, scores } = result;

  return (
    <article className="card">
      <header className="card-header">
        <h2>{label}</h2>
        <span className="model-slug" title={model}>
          {model}
        </span>
        {latency_ms != null && (
          <span className="latency">{(latency_ms / 1000).toFixed(2)}s</span>
        )}
      </header>

      <div className="card-body">
        {error ? (
          <p className="error">⚠ {error}</p>
        ) : (
          <pre className="content">{content}</pre>
        )}
      </div>

      <footer className="card-scores">
        {scores ? (
          <>
            <ScoreBar label="Accuracy" value={scores.accuracy} />
            <ScoreBar label="Conciseness" value={scores.conciseness} />
            <ScoreBar label="Reasoning" value={scores.reasoning} />
            {scores.rationale && (
              <p className="rationale">{scores.rationale}</p>
            )}
          </>
        ) : (
          !error && <p className="no-scores">Not scored.</p>
        )}
      </footer>
    </article>
  );
}
