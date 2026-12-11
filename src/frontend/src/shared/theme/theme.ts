import { readStored, writeStored } from "../storage";

export type Theme = "light" | "dark";
const STORAGE_KEY = "fa.theme";

/** RF-19.3: without a saved choice, follow the operating system preference. */
export function resolveTheme(stored: string | null, systemPrefersDark: boolean): Theme {
  if (stored === "light" || stored === "dark") return stored;
  return systemPrefersDark ? "dark" : "light";
}

export function systemPrefersDark(): boolean {
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

export function initialTheme(): Theme {
  return resolveTheme(readStored(STORAGE_KEY), systemPrefersDark());
}

export function applyTheme(theme: Theme): void {
  document.documentElement.dataset.theme = theme;
  document.documentElement.style.colorScheme = theme;
}

export function saveTheme(theme: Theme): void {
  writeStored(STORAGE_KEY, theme);
}
