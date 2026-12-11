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
