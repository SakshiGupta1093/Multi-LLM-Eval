import { MAX_MODELS, MIN_MODELS, MODEL_CATALOG, type ModelInfo } from "../models";

interface Props {
  selected: string[];
  disabled: boolean; // disable all inputs while a comparison is running
  onToggle: (slug: string) => void;
}

// Group the catalog by company, preserving first-seen company order.
function groupByCompany(models: ModelInfo[]): [string, ModelInfo[]][] {
  const groups = new Map<string, ModelInfo[]>();
  for (const m of models) {
    const list = groups.get(m.company) ?? [];
    list.push(m);
    groups.set(m.company, list);
  }
  return [...groups.entries()];
}

export default function ModelSelector({ selected, disabled, onToggle }: Props) {
  const atMax = selected.length >= MAX_MODELS;
  const count = selected.length;

  let hint: string;
  if (count < MIN_MODELS) {
    hint = `Select at least ${MIN_MODELS} models (${count} selected).`;
  } else if (atMax) {
    hint = `Maximum ${MAX_MODELS} models selected.`;
  } else {
    hint = `${count} of ${MAX_MODELS} models selected.`;
  }

  return (
    <fieldset className="model-selector" disabled={disabled}>
      <legend>Choose models to compare</legend>

      <div className="model-groups">
        {groupByCompany(MODEL_CATALOG).map(([company, models]) => (
          <div className="model-group" key={company}>
            <h3 className="model-group-title">{company}</h3>
            {models.map((m) => {
              const checked = selected.includes(m.slug);
              // Block adding a new model once at the max; checked ones stay toggleable.
              const lockedOut = !checked && atMax;
              return (
                <label
                  key={m.slug}
                  className={`model-option${lockedOut ? " locked" : ""}`}
                >
                  <input
                    type="checkbox"
                    checked={checked}
                    disabled={lockedOut}
                    onChange={() => onToggle(m.slug)}
                  />
                  <span className="model-name">{m.name}</span>
                  <span className="model-company">{m.company}</span>
                </label>
              );
            })}
          </div>
        ))}
      </div>

      <p
        className={`selector-hint${count < MIN_MODELS ? " invalid" : ""}`}
        role="status"
      >
        {hint}
      </p>
    </fieldset>
  );
}
