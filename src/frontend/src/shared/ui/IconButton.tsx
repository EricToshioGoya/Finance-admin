import type { ButtonHTMLAttributes } from "react";

/** Icon-only row action; the label is the accessible name and the tooltip. */
export function IconButton({ label, children, ...props }: { label: string } & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      {...props}
      className="rounded-lg p-2 text-muted transition-colors hover:bg-subtle hover:text-text focus-visible:outline-2 focus-visible:outline-accent disabled:opacity-30"
    >
      <span aria-hidden="true">{children}</span>
    </button>
  );
}
