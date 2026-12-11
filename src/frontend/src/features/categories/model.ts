// Contract of `.specify/plans/s2-categories.md` (Appendix B of docs/02-requirements.md).
// TODO(#84): replace these types with the generated OpenAPI types when the API is merged.

export const CATEGORY_KINDS = ["income_source", "expense_category", "investment_type", "liability_type"] as const;
export type CategoryKind = (typeof CATEGORY_KINDS)[number];

export const CATEGORY_ICONS = [
  "wallet", "briefcase", "home", "building", "utensils", "shopping-cart", "car", "bus",
  "plane", "heart-pulse", "graduation-cap", "gamepad", "gift", "receipt", "landmark", "percent",
  "credit-card", "coins", "piggy-bank", "trending-up", "chart-pie", "bitcoin", "tag", "more-horizontal",
] as const;
export type CategoryIcon = (typeof CATEGORY_ICONS)[number];

export const CATEGORY_COLORS = [
  "slate", "red", "orange", "amber", "green", "teal", "cyan", "blue", "indigo", "violet", "pink", "brown",
] as const;
export type CategoryColor = (typeof CATEGORY_COLORS)[number];

export type Category = {
  id: string;
  kind: CategoryKind;
  name: string;
  position: number;
  archived: boolean;
  icon: CategoryIcon;
  color: CategoryColor;
};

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
