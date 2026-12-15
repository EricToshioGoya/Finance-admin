import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import { ArrowRight, ReceiptText, Tags, type LucideIcon } from "lucide-react";
import { PageHeader } from "../shared/ui/PageHeader";
import { TONES, type Tone } from "../shared/ui/tones";

const SHORTCUTS: { to: string; key: "entries" | "categories"; icon: LucideIcon; tone: Tone }[] = [
  { to: "/entries", key: "entries", icon: ReceiptText, tone: "indigo" },
  { to: "/categories", key: "categories", icon: Tags, tone: "violet" },
];

/** Home until the dashboard (S10): a greeting and shortcuts to what already exists. */
export function HomePage() {
  const { t } = useTranslation();
  return (
    <section className="space-y-6">
      <PageHeader title={t("home.title")} subtitle={t("home.subtitle")} />
      <div className="grid gap-4 sm:grid-cols-2">
        {SHORTCUTS.map(({ to, key, icon: Icon, tone }) => (
          <Link
            key={to}
            to={to}
            className="group flex items-center gap-4 rounded-2xl border border-border bg-surface p-5 shadow-card transition-shadow hover:shadow-lg focus-visible:outline-2 focus-visible:outline-accent"
          >
            <span aria-hidden="true" className={`inline-flex h-12 w-12 shrink-0 items-center justify-center rounded-xl ${TONES[tone]}`}>
              <Icon size={22} />
            </span>
            <span className="min-w-0 flex-1">
              <span className="block font-semibold">{t(`home.shortcuts.${key}.title`)}</span>
              <span className="block text-sm text-muted">{t(`home.shortcuts.${key}.text`)}</span>
            </span>
            <ArrowRight size={18} aria-hidden="true" className="text-muted transition-transform group-hover:translate-x-0.5" />
          </Link>
        ))}
      </div>
    </section>
  );
}
