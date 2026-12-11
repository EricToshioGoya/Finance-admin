import type { components } from "../../shared/api/schema";

type Schemas = components["schemas"];
export type Category = Schemas["CategoryOut"];
export type CategoryKind = Schemas["CategoryKind"];
export type CategoryIcon = Schemas["CategoryIcon"];
export type CategoryColor = Schemas["CategoryColor"];

// Display order of the tokens (Appendix B). `satisfies` plus the exhaustiveness checks below make
// `tsc` fail if the API adds or removes a token.
export const CATEGORY_KINDS = ["income_source", "expense_category", "investment_type", "liability_type"] as const satisfies readonly CategoryKind[];
export const CATEGORY_ICONS = [
  "wallet", "briefcase", "home", "building", "utensils", "shopping-cart", "car", "bus",
  "plane", "heart-pulse", "graduation-cap", "gamepad", "gift", "receipt", "landmark", "percent",
  "credit-card", "coins", "piggy-bank", "trending-up", "chart-pie", "bitcoin", "tag", "more-horizontal",
] as const satisfies readonly CategoryIcon[];
export const CATEGORY_COLORS = [
  "slate", "red", "orange", "amber", "green", "teal", "cyan", "blue", "indigo", "violet", "pink", "brown",
] as const satisfies readonly CategoryColor[];

type Exhaustive<All, Listed> = [All] extends [Listed] ? true : never;
export const TOKENS_MATCH_API: [
  Exhaustive<CategoryKind, (typeof CATEGORY_KINDS)[number]>,
  Exhaustive<CategoryIcon, (typeof CATEGORY_ICONS)[number]>,
  Exhaustive<CategoryColor, (typeof CATEGORY_COLORS)[number]>,
] = [true, true, true];

export const DEFAULT_ICON: CategoryIcon = "tag";
export const DEFAULT_COLOR: CategoryColor = "slate";

/** Categories of one kind in the user's order (RF-02.5, RB-24), active first. */
export function categoriesOfKind(all: readonly Category[], kind: CategoryKind) {
  const ofKind = all.filter((c) => c.kind === kind).sort((a, b) => a.position - b.position);
  return { active: ofKind.filter((c) => !c.archived), archived: ofKind.filter((c) => c.archived) };
}

/**
 * Full order of one kind after moving an active category one step (RF-02.6). Archived categories
 * keep their positions (S2 spec): the moved category swaps places with the nearest active
 * neighbour in that direction. Returns null when there is no active neighbour.
 */
export function reorderedIds(all: readonly Category[], kind: CategoryKind, id: string, delta: -1 | 1): string[] | null {
  const ordered = all.filter((c) => c.kind === kind).sort((a, b) => a.position - b.position);
  const from = ordered.findIndex((c) => c.id === id);
  if (from < 0) return null;
  let to = from + delta;
  while (to >= 0 && to < ordered.length && ordered[to]?.archived) to += delta;
  const source = ordered[from];
  const target = ordered[to];
  if (source === undefined || target === undefined) return null;
  const ids = ordered.map((c) => c.id);
  ids[from] = target.id;
  ids[to] = source.id;
  return ids;
}
