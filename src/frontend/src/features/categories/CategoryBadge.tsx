import { COLORS, ICONS } from "./palette";
import type { CategoryColor, CategoryIcon } from "./model";

/** Icon in its color, decorative: the category name always carries the meaning. */
export function CategoryBadge({ icon, color, size = "md" }: { icon: CategoryIcon; color: CategoryColor; size?: "sm" | "md" }) {
  const Icon = ICONS[icon];
  const box = size === "sm" ? "h-7 w-7" : "h-9 w-9";
  return (
    <span aria-hidden="true" className={`inline-flex shrink-0 items-center justify-center rounded-lg ${box} ${COLORS[color]}`}>
      <Icon size={size === "sm" ? 16 : 18} strokeWidth={2} />
    </span>
  );
}
