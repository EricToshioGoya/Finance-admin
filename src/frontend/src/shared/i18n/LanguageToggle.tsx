import { useTranslation } from "react-i18next";
import { changeLocale } from "../../i18n";
import type { Locale } from "../../i18n/locales";
import { FlagBR, FlagUS } from "./Flags";

const OPTIONS: { locale: Locale; Flag: () => React.JSX.Element; labelKey: "language.ptBR" | "language.enUS" }[] = [
  { locale: "pt-BR", Flag: FlagBR, labelKey: "language.ptBR" },
  { locale: "en-US", Flag: FlagUS, labelKey: "language.enUS" },
];

/**
 * RF-17.1, RF-17.2: flag toggle that switches the language without reloading; `onChange` lets
 * a signed-in screen save the choice as the user's preference (RF-17.3).
 */
export function LanguageToggle({ onChange }: { onChange?: (locale: Locale) => void }) {
  const { t, i18n } = useTranslation();
  return (
    <div role="group" aria-label={t("language.label")} className="flex items-center gap-1">
      {OPTIONS.map(({ locale, Flag, labelKey }) => {
        const active = i18n.language === locale;
        return (
          <button
            key={locale}
            type="button"
            aria-label={t(labelKey)}
            aria-pressed={active}
            title={t(labelKey)}
            onClick={() => {
              void changeLocale(locale);
              onChange?.(locale);
            }}
            className={`rounded-lg p-1.5 transition-opacity focus-visible:outline-2 focus-visible:outline-accent ${
              active ? "bg-subtle opacity-100 ring-1 ring-border" : "opacity-50 hover:opacity-80"
            }`}
          >
            <Flag />
          </button>
        );
      })}
    </div>
  );
}
