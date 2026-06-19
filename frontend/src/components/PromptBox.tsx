import { useState } from "react";

interface Props {
  loading: boolean;
  onSubmit: (prompt: string) => void;
}

export default function PromptBox({ loading, onSubmit }: Props) {
  const [text, setText] = useState("");

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = text.trim();
    if (trimmed && !loading) onSubmit(trimmed);
  }

  return (
    <form className="prompt-box" onSubmit={handleSubmit}>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Ask all three models the same question…"
        rows={4}
        disabled={loading}
        onKeyDown={(e) => {
          // Cmd/Ctrl+Enter submits.
          if ((e.metaKey || e.ctrlKey) && e.key === "Enter") handleSubmit(e);
        }}
      />
      <button type="submit" disabled={loading || !text.trim()}>
        {loading ? "Comparing…" : "Compare (⌘/Ctrl+↵)"}
      </button>
    </form>
  );
}
