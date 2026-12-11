import { Outlet } from "react-router";
import { useTranslation } from "react-i18next";
import { LanguageToggle } from "../../shared/i18n/LanguageToggle";
import { ThemeToggle } from "../../shared/theme/ThemeToggle";

/** Public pages: brand, language and theme toggles, and one centered card. */
export function AuthLayout() {
  const { t } = useTranslation();
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="mx-auto flex h-14 w-full max-w-5xl items-center justify-between px-4">
        <span className="font-semibold tracking-tight">{t("app.name")}</span>
        <div className="flex items-center gap-3">
          <LanguageToggle />
          <ThemeToggle />
        </div>
      </header>
      <main className="flex flex-1 items-start justify-center px-4 pt-10 sm:pt-20">
        <div className="w-full max-w-sm rounded-xl border border-border bg-surface p-6 shadow-sm">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
