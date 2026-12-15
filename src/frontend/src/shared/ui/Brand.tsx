import { Wallet } from "lucide-react";
import { useTranslation } from "react-i18next";

/** Gradient brand tile with the product name and tagline. */
/** `compact` hides the name on phones, where the header row is short. */
export function Brand({ compact = false }: { compact?: boolean }) {
  const { t } = useTranslation();
  return (
    <div className="flex items-center gap-3">
      <span aria-hidden="true" className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white shadow-sm">
        <Wallet size={20} strokeWidth={2.2} />
      </span>
      <div className={`leading-tight ${compact ? "hidden sm:block" : ""}`}>
        <p className="font-bold tracking-tight">{t("app.name")}</p>
        <p className="hidden text-xs text-muted sm:block">{t("app.headerTagline")}</p>
      </div>
    </div>
  );
}
