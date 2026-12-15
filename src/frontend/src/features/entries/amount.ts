/**
 * Amount typed by the user → decimal string for the API (ADR-0004). Only the notation of the
 * locale is converted (pt-BR "1.234,56", en-US "1,234.56"); there is no float and no rule here:
 * the backend checks RB-01.
 */
export function parseAmount(text: string, locale: string): string | null {
  const [group, decimal] = locale.startsWith("pt") ? [".", ","] : [",", "."];
  const compact = text.replace(/\s/g, "").split(group).join("");
  const normalized = decimal === "," ? compact.replace(",", ".") : compact;
  return /^\d+(\.\d+)?$/.test(normalized) ? normalized : null;
}

/** Decimal string from the API → text for the amount field in the locale's notation. */
export function amountForInput(amount: string, locale: string): string {
  return locale.startsWith("pt") ? amount.replace(".", ",") : amount;
}
