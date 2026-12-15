import { NavLink, Outlet, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { House, LogOut, ReceiptText, Tags, type LucideIcon } from "lucide-react";
import { useLogout, usePreferencesSync, useSavePreferences } from "../features/auth/session";
import { LanguageToggle } from "../shared/i18n/LanguageToggle";
import { ThemeToggle } from "../shared/theme/ThemeToggle";
import { Brand } from "../shared/ui/Brand";

const NAV: { to: string; key: "nav.home" | "nav.entries" | "nav.categories"; icon: LucideIcon; end: boolean }[] = [
  { to: "/", key: "nav.home", icon: House, end: true },
  { to: "/entries", key: "nav.entries", icon: ReceiptText, end: false },
  { to: "/categories", key: "nav.categories", icon: Tags, end: false },
];

/**
 * Authenticated shell: brand, navigation, language flags, theme button and logout
 * (docs/03-ui-guidelines.md). Language and theme are saved as preferences (RF-17.3, RF-19.2).
 */
export function AppShell() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const logout = useLogout();
  const savePreferences = useSavePreferences();
  usePreferencesSync();
  return (
    <div className="min-h-dvh">
      <header className="sticky top-0 z-40 border-b border-border bg-surface/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-x-6 gap-y-3 px-4 py-3 sm:px-6">
          <Brand compact />
          <nav aria-label={t("nav.label")} className="order-last flex w-full gap-1 overflow-x-auto md:order-none md:w-auto">
            {NAV.map(({ to, key, icon: Icon, end }) => (
              <NavLink key={to} to={to} end={end} className={navClass}>
                <Icon size={16} aria-hidden="true" />
                {t(key)}
              </NavLink>
            ))}
          </nav>
          <div className="flex items-center gap-1.5 sm:gap-2">
            <LanguageToggle onChange={(language) => { savePreferences.mutate({ language }); }} />
            <ThemeToggle onChange={(theme) => { savePreferences.mutate({ theme }); }} />
            <button
              type="button"
              onClick={() => { logout.mutate(undefined, { onSettled: () => void navigate("/login", { replace: true }) }); }}
              disabled={logout.isPending}
              className="inline-flex items-center gap-2 rounded-lg border border-border px-2.5 py-2 text-sm font-medium text-muted transition-colors hover:bg-subtle hover:text-text focus-visible:outline-2 focus-visible:outline-accent sm:px-3"
            >
              <LogOut size={16} aria-hidden="true" />
              <span className="sr-only sm:not-sr-only">{t("auth.logout")}</span>
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <Outlet />
      </main>
    </div>
  );
}

function navClass({ isActive }: { isActive: boolean }) {
  return `inline-flex shrink-0 items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-accent ${
    isActive ? "bg-accent/10 text-accent" : "text-muted hover:bg-subtle hover:text-text"
  }`;
}
