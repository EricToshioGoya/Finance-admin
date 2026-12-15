import { useSyncExternalStore } from "react";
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

// One theme for the whole page, shared by the toggle and the session (RF-19.2).
let current: Theme | null = null;
const listeners = new Set<() => void>();

/** Applies the theme at once and remembers it in this browser. */
export function setTheme(theme: Theme): void {
  applyTheme(theme);
  writeStored(STORAGE_KEY, theme);
  current = theme;
  listeners.forEach((notify) => { notify(); });
}

function subscribe(notify: () => void): () => void {
  listeners.add(notify);
  return () => listeners.delete(notify);
}

function snapshot(): Theme {
  current ??= initialTheme();
  return current;
}

export function useTheme(): Theme {
  return useSyncExternalStore(subscribe, snapshot);
}
