/**
 * Per-browser convenience storage. It may be unavailable (private mode, blocked site data),
 * so every access is guarded and the app works without it. Signed-in users also have their
 * preferences saved on the server (RF-17.3, RF-19.2).
 */
export function readStored(key: string): string | null {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return null;
  }
}

export function writeStored(key: string, value: string): void {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    // Storage blocked: the choice simply lasts for this page view.
  }
}
