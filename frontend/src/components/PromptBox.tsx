import { useState } from "react";

interface Props {
  loading: boolean;
  selectionValid: boolean; // 2-4 models currently selected
  onSubmit: (prompt: string) => void;
}

export default function PromptBox({ loading, selectionValid, onSubmit }: Props) {
  const [text, setText] = useState("");
  const canSubmit = !loading && selectionValid && text.trim().length > 0;

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (canSubmit) onSubmit(text.trim());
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
      <button type="submit" disabled={!canSubmit}>
        {loading ? "Comparing…" : "Compare (⌘/Ctrl+↵)"}
      </button>
    </form>
  );
}
