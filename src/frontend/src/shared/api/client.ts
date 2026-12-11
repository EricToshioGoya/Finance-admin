import createClient, { type Middleware } from "openapi-fetch";
import type { paths } from "./schema";

let csrfToken: string | null = null;

/** Set from the sign-up, login and `me` responses (plan S1); cleared on logout. */
export function setCsrfToken(token: string | null): void {
  csrfToken = token;
}

export function getCsrfToken(): string | null {
  return csrfToken;
}

const UNSAFE_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);

const csrfMiddleware: Middleware = {
  onRequest({ request }) {
    if (csrfToken !== null && UNSAFE_METHODS.has(request.method)) {
      request.headers.set("X-CSRF-Token", csrfToken);
    }
    return request;
  },
};

/** Typed client generated from the API's OpenAPI schema; same origin, cookies included. */
export const api = createClient<paths>({
  baseUrl: globalThis.location.origin, // same origin (ADR-0009)
  credentials: "same-origin",
  // Resolved on every call so tests can stub the global fetch.
  fetch: (request) => globalThis.fetch(request),
});
api.use(csrfMiddleware);
