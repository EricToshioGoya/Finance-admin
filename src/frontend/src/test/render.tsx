import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import { createMemoryRouter, RouterProvider } from "react-router";
import { routes } from "../app/router";

/** Renders the real routes at `path` with a fresh query cache. */
export function renderApp(path: string) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
  return router;
}

type Handler = (request: Request) => Response | Promise<Response>;

/** Stubs `fetch` with handlers keyed by "METHOD /path"; records every request. */
export function mockApi(handlers: Record<string, Handler>) {
  const calls: { key: string; request: Request; body: unknown }[] = [];
  const fetchMock = vi.fn(async (input: Request) => {
    const url = new URL(input.url);
    const key = `${input.method} ${url.pathname}`;
    const text = await input.clone().text();
    calls.push({ key, request: input, body: text ? (JSON.parse(text) as unknown) : undefined });
    const handler = handlers[key];
    if (!handler) throw new Error(`Unexpected request: ${key}`);
    return handler(input);
  });
  vi.stubGlobal("fetch", fetchMock);
  return calls;
}

export function json(status: number, body: unknown, contentType = "application/json") {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": contentType } });
}

export const problem = (status: number, code: string, errors?: Record<string, string>) =>
  json(status, { type: "about:blank", status, code, ...(errors ? { errors } : {}) }, "application/problem+json");

export const session = {
  user: { id: "u1", email: "ana@example.com", language: "en-US", theme: null },
  workspace: {
    id: "w1",
    type: "personal",
    baseCurrency: "USD",
    openingCashBalance: { amount: "0.00", currency: "USD" },
    openingDate: "2026-12-11",
  },
  csrfToken: "csrf-123",
};
