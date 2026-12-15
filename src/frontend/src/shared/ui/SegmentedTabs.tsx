type Props<T extends string> = {
  label: string;
  items: readonly { value: T; label: string }[];
  value: T;
  onChange: (value: T) => void;
};

/** Tabs drawn as a segmented control; keeps the ARIA tab pattern (RNF-05). */
export function SegmentedTabs<T extends string>({ label, items, value, onChange }: Props<T>) {
  return (
    <div role="tablist" aria-label={label} className="inline-flex flex-wrap gap-1 rounded-xl bg-subtle p-1">
      {items.map((item) => {
        const selected = item.value === value;
        return (
          <button
            key={item.value}
            type="button"
            role="tab"
            aria-selected={selected}
            onClick={() => { onChange(item.value); }}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-accent ${
              selected ? "bg-surface text-text shadow-sm" : "text-muted hover:text-text"
            }`}
          >
            {item.label}
          </button>
        );
      })}
    </div>
  );
}
