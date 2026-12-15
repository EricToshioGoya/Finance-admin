import { NavLink, Outlet, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { useLogout, usePreferencesSync, useSavePreferences } from "../features/auth/session";
import { LanguageToggle } from "../shared/i18n/LanguageToggle";
import { ThemeToggle } from "../shared/theme/ThemeToggle";

/**
 * Authenticated shell: brand, language flags, theme toggle and logout (RNF-05: little per screen).
 * Language and theme are saved as preferences of the user (RF-17.3, RF-19.2).
 */
export function AppShell() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const logout = useLogout();
  const savePreferences = useSavePreferences();
  usePreferencesSync();
  return (
    <div className="min-h-dvh">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4">
          <div className="flex items-center gap-6">
            <span className="font-semibold tracking-tight">{t("app.name")}</span>
            <nav aria-label={t("nav.label")} className="flex gap-4 text-sm">
              <NavLink to="/" end className={navClass}>
                {t("nav.home")}
              </NavLink>
              <NavLink to="/entries" className={navClass}>
                {t("nav.entries")}
              </NavLink>
              <NavLink to="/categories" className={navClass}>
                {t("nav.categories")}
              </NavLink>
            </nav>
          </div>
          <div className="flex items-center gap-3">
            <LanguageToggle onChange={(language) => { savePreferences.mutate({ language }); }} />
            <ThemeToggle onChange={(theme) => { savePreferences.mutate({ theme }); }} />
            <button
              type="button"
              onClick={() => { logout.mutate(undefined, { onSettled: () => void navigate("/login", { replace: true }) }); }}
              disabled={logout.isPending}
              className="rounded-md px-2 py-1 text-sm text-muted hover:text-text focus-visible:outline-2 focus-visible:outline-accent"
            >
              {t("auth.logout")}
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-10">
        <Outlet />
      </main>
    </div>
  );
}

function navClass({ isActive }: { isActive: boolean }) {
  return `rounded-sm py-1 focus-visible:outline-2 focus-visible:outline-accent ${
    isActive ? "font-medium text-text" : "text-muted hover:text-text"
  }`;
}
