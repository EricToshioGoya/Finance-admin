import type { ReactNode } from "react";

type Props = {
  title?: string;
  subtitle?: string;
  action?: ReactNode;
  className?: string;
  children: ReactNode;
};

/** White rounded panel with an optional titled header (docs/03-ui-guidelines.md). */
export function Card({ title, subtitle, action, className = "", children }: Props) {
  return (
    <section className={`rounded-2xl border border-border bg-surface p-5 shadow-card ${className}`}>
      {title ? (
        <header className="mb-4 flex items-start justify-between gap-3">
          <div>
            <h2 className="font-semibold">{title}</h2>
            {subtitle ? <p className="text-sm text-muted">{subtitle}</p> : null}
          </div>
          {action}
        </header>
      ) : null}
      {children}
    </section>
  );
}
