export type Money = { amount: string; currency: "BRL" | "USD" | "EUR" };

/**
 * Formats a decimal-string amount for display. The frontend never does money arithmetic
 * (constitution, ADR-0004): the string goes straight to Intl, which formats it exactly.
 */
export function formatMoney(money: Money, locale: string): string {
  const formatter = new Intl.NumberFormat(locale, { style: "currency", currency: money.currency });
  return formatter.format(money.amount as Intl.StringNumericLiteral);
}
