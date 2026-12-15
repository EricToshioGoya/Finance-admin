import type { components } from "../../shared/api/schema";

type Schemas = components["schemas"];
export type Entry = Schemas["EntryOut"];
export type EntryKind = Schemas["EntryKind"];
export type EntryList = Schemas["EntryListOut"];
export type Currency = Schemas["Currency"];

export const ENTRY_KINDS = ["income", "expense"] as const satisfies readonly EntryKind[];
export const CURRENCIES = ["BRL", "USD", "EUR"] as const satisfies readonly Currency[];

/** Domain model, association 9: income uses income sources, expense uses expense categories. */
export const CATEGORY_KIND = { income: "income_source", expense: "expense_category" } as const;

/** "YYYY-MM" of a local date (the default period is the current month, RF-16.1). */
export function monthOf(day: Date): string {
  return `${String(day.getFullYear())}-${String(day.getMonth() + 1).padStart(2, "0")}`;
}

/** "YYYY-MM-DD" of a local date. */
export function dateOf(day: Date): string {
  return `${monthOf(day)}-${String(day.getDate()).padStart(2, "0")}`;
}
