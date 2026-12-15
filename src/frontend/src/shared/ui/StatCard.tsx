import type { LucideIcon } from "lucide-react";
import { TONES, type Tone } from "./tones";

type Props = { label: string; value: string; icon: LucideIcon; tone: Tone; hint?: string };

/** KPI card: small caps label, large tabular value and a pastel icon tile. */
export function StatCard({ label, value, icon: Icon, tone, hint }: Props) {
  return (
    <div className="flex items-start justify-between gap-3 rounded-2xl border border-border bg-surface p-5 shadow-card">
      <div className="min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wide text-muted">{label}</p>
        <p className="mt-1 truncate text-2xl font-bold tabular-nums tracking-tight sm:text-3xl">{value}</p>
        {hint ? <p className="mt-1 text-sm text-muted">{hint}</p> : null}
      </div>
      <span aria-hidden="true" className={`inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${TONES[tone]}`}>
        <Icon size={20} strokeWidth={2} />
      </span>
    </div>
  );
}
