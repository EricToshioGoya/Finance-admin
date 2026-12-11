export const LOCALES = ["pt-BR", "en-US"] as const;
export type Locale = (typeof LOCALES)[number];

export function isLocale(value: unknown): value is Locale {
  return typeof value === "string" && (LOCALES as readonly string[]).includes(value);
}

/** RF-17.4: pt-BR when the browser language is Portuguese, en-US otherwise. */
export function detectLocale(browserLanguages: readonly string[]): Locale {
  const first = browserLanguages[0]?.toLowerCase() ?? "";
  return first === "pt" || first.startsWith("pt-") ? "pt-BR" : "en-US";
}
