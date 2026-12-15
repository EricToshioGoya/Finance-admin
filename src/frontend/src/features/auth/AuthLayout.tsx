import { Outlet } from "react-router";
import { LanguageToggle } from "../../shared/i18n/LanguageToggle";
import { ThemeToggle } from "../../shared/theme/ThemeToggle";
import { Brand } from "../../shared/ui/Brand";

/** Public pages: brand, language and theme toggles, and one centered card. */
export function AuthLayout() {
  return (
    <div className="flex min-h-dvh flex-col bg-gradient-to-b from-indigo-50/70 to-bg dark:from-indigo-950/30">
      <header className="mx-auto flex w-full max-w-7xl items-center justify-between px-4 py-4 sm:px-6">
        <Brand />
        <div className="flex items-center gap-2">
          <LanguageToggle />
          <ThemeToggle />
        </div>
      </header>
      <main className="flex flex-1 items-start justify-center px-4 pt-8 sm:pt-16">
        <div className="w-full max-w-sm rounded-2xl border border-border bg-surface p-7 shadow-card">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
