import { Moon, Sun } from "lucide-react";
import { useTranslation } from "react-i18next";
import { setTheme, useTheme, type Theme } from "./theme";

/**
 * RF-19.1, RF-19.2: switch between light and dark themes immediately; `onChange` lets a
 * signed-in screen save the choice as the user's preference.
 */
export function ThemeToggle({ onChange }: { onChange?: (theme: Theme) => void }) {
  const { t } = useTranslation();
  const theme = useTheme();
  const next: Theme = theme === "dark" ? "light" : "dark";
  const label = next === "dark" ? t("theme.toDark") : t("theme.toLight");
  const Icon = next === "dark" ? Moon : Sun;

  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      onClick={() => {
        setTheme(next);
        onChange?.(next);
      }}
      className="inline-flex items-center gap-2 rounded-lg bg-ink px-2.5 py-2 text-sm font-medium text-on-ink shadow-sm transition-opacity hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent sm:px-3"
    >
      <Icon size={16} aria-hidden="true" />
      <span aria-hidden="true" className="hidden sm:inline">
        {next === "dark" ? t("theme.dark") : t("theme.light")}
      </span>
    </button>
  );
}
