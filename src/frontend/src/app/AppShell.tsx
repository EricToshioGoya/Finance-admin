import { Outlet } from "react-router";
import { useTranslation } from "react-i18next";
import { LanguageToggle } from "../shared/i18n/LanguageToggle";
import { ThemeToggle } from "../shared/theme/ThemeToggle";

/** Minimal shell: brand, language flags and theme toggle (RNF-05: little per screen). */
export function AppShell() {
  const { t } = useTranslation();
  return (
    <div className="min-h-dvh">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4">
          <span className="font-semibold tracking-tight">{t("app.name")}</span>
          <div className="flex items-center gap-3">
            <LanguageToggle />
            <ThemeToggle />
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-10">
        <Outlet />
      </main>
    </div>
  );
}
