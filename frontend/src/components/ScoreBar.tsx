interface Props {
  label: string;
  value: number; // 1-10
}

export default function ScoreBar({ label, value }: Props) {
  const pct = Math.max(0, Math.min(100, (value / 10) * 100));
  // Red (low) -> green (high) hue.
  const hue = Math.round((value / 10) * 120);
  return (
    <div className="score-row">
      <span className="score-label">{label}</span>
      <div className="score-track">
        <div
          className="score-fill"
          style={{ width: `${pct}%`, backgroundColor: `hsl(${hue} 65% 45%)` }}
        />
      </div>
      <span className="score-value">{value}/10</span>
    </div>
  );
}
