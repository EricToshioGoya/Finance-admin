import type { TFunction } from "i18next";
import i18n from "../../i18n";

/** RFC 9457 problem details returned by the API; `code` is translated, never shown raw. */
export type Problem = { status: number; code: string; errors: Record<string, string> };

export function toProblem(body: unknown, status: number): Problem {
  const obj = typeof body === "object" && body !== null ? (body as Record<string, unknown>) : {};
  const code = typeof obj.code === "string" ? obj.code : `http.${String(status)}`;
  const raw = typeof obj.errors === "object" && obj.errors !== null ? obj.errors : {};
  const errors: Record<string, string> = {};
  for (const [field, value] of Object.entries(raw)) {
    if (typeof value === "string") errors[field] = value;
  }
  return { status, code, errors };
}

/** Translates an error code (e.g. `identity.email_taken`); unknown codes fall back to a generic text. */
export function errorText(t: TFunction, code: string): string {
  const key = `errors.${code}`;
  return i18n.exists(key) ? t(key as "errors.generic") : t("errors.generic");
}

export class ProblemError extends Error {
  constructor(readonly problem: Problem) {
    super(problem.code);
  }
}
