import {
  Bitcoin, Briefcase, Building2, Bus, Car, ChartPie, Coins, CreditCard, Ellipsis, Gamepad2, Gift,
  GraduationCap, HeartPulse, House, Landmark, Percent, PiggyBank, Plane, Receipt, ShoppingCart, Tag,
  TrendingUp, Utensils, Wallet, type LucideIcon,
} from "lucide-react";
import type { CategoryColor, CategoryIcon } from "./model";

export const ICONS: Record<CategoryIcon, LucideIcon> = {
  wallet: Wallet, briefcase: Briefcase, home: House, building: Building2, utensils: Utensils,
  "shopping-cart": ShoppingCart, car: Car, bus: Bus, plane: Plane, "heart-pulse": HeartPulse,
  "graduation-cap": GraduationCap, gamepad: Gamepad2, gift: Gift, receipt: Receipt, landmark: Landmark,
  percent: Percent, "credit-card": CreditCard, coins: Coins, "piggy-bank": PiggyBank,
  "trending-up": TrendingUp, "chart-pie": ChartPie, bitcoin: Bitcoin, tag: Tag, "more-horizontal": Ellipsis,
};

// Static class names (Tailwind scans them). Icon on a tinted background: the icon color has at
// least 3:1 contrast with the tint in both themes (WCAG 2.1 AA, 1.4.11; RNF-05).
export const COLORS: Record<CategoryColor, string> = {
  slate: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200",
  red: "bg-red-100 text-red-700 dark:bg-red-950 dark:text-red-300",
  orange: "bg-orange-100 text-orange-700 dark:bg-orange-950 dark:text-orange-300",
  amber: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300",
  green: "bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-300",
  teal: "bg-teal-100 text-teal-700 dark:bg-teal-950 dark:text-teal-300",
  cyan: "bg-cyan-100 text-cyan-800 dark:bg-cyan-950 dark:text-cyan-300",
  blue: "bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-300",
  indigo: "bg-indigo-100 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300",
  violet: "bg-violet-100 text-violet-700 dark:bg-violet-950 dark:text-violet-300",
  pink: "bg-pink-100 text-pink-700 dark:bg-pink-950 dark:text-pink-300",
  brown: "bg-[#f3e8dd] text-[#7a4a26] dark:bg-[#2e2118] dark:text-[#e0b48c]",
};

/** Solid swatches for the color picker; the selected one also gets a ring (not color alone). */
export const SWATCHES: Record<CategoryColor, string> = {
  slate: "bg-slate-500 dark:bg-slate-400",
  red: "bg-red-600 dark:bg-red-400",
  orange: "bg-orange-500 dark:bg-orange-400",
  amber: "bg-amber-400 dark:bg-amber-300",
  green: "bg-green-600 dark:bg-green-400",
  teal: "bg-teal-600 dark:bg-teal-400",
  cyan: "bg-cyan-500 dark:bg-cyan-300",
  blue: "bg-blue-600 dark:bg-blue-400",
  indigo: "bg-indigo-600 dark:bg-indigo-400",
  violet: "bg-violet-600 dark:bg-violet-400",
  pink: "bg-pink-500 dark:bg-pink-400",
  brown: "bg-[#8b5a2b] dark:bg-[#c08457]",
};
