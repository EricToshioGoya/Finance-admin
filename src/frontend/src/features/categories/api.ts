import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { getCsrfToken } from "../../shared/api/client";
import { ProblemError, toProblem } from "../../shared/api/problem";
import type { Category, CategoryColor, CategoryIcon, CategoryKind } from "./model";

// TODO(#84): switch to the typed `api` client once the categories routes are in the OpenAPI schema.
async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const csrf = getCsrfToken();
  if (csrf !== null && method !== "GET") headers["X-CSRF-Token"] = csrf;
  let response: Response;
  try {
    response = await globalThis.fetch(
      new Request(`${globalThis.location.origin}${path}`, {
        method,
        headers,
        credentials: "same-origin",
        ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
      }),
    );
  } catch {
    throw new ProblemError({ status: 0, code: "network", errors: {} });
  }
  const text = await response.text();
  const data: unknown = text ? JSON.parse(text) : undefined;
  if (!response.ok) throw new ProblemError(toProblem(data, response.status));
  return data as T;
}

export const CATEGORIES_KEY = ["categories"] as const;

export function useCategories() {
  return useQuery({
    queryKey: CATEGORIES_KEY,
    queryFn: async () => (await request<{ items: Category[] }>("GET", "/api/v1/categories")).items,
  });
}

export type CategoryInput = { name: string; icon: CategoryIcon; color: CategoryColor };

function useInvalidating<TInput, TOutput>(call: (input: TInput) => Promise<TOutput>) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: call,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: CATEGORIES_KEY }),
  });
}

/** RF-02.1, RF-02.7 */
export const useCreateCategory = () =>
  useInvalidating((input: CategoryInput & { kind: CategoryKind }) => request<Category>("POST", "/api/v1/categories", input));

/** RF-02.2 – RF-02.4, RF-02.7 */
export const useUpdateCategory = () =>
  useInvalidating(({ id, ...patch }: { id: string } & Partial<CategoryInput & { archived: boolean }>) =>
    request<Category>("PATCH", `/api/v1/categories/${id}`, patch),
  );

/** RF-02.6 */
export const useReorderCategories = () =>
  useInvalidating((input: { kind: CategoryKind; ids: string[] }) => request<{ items: Category[] }>("PUT", "/api/v1/categories/order", input));

/** RF-04.1, RF-04.2 */
export const useDeleteCategory = () => useInvalidating((id: string) => request<undefined>("DELETE", `/api/v1/categories/${id}`));

/** RF-04.3 */
export const useMoveRecords = () =>
  useInvalidating(({ id, targetId }: { id: string; targetId: string }) =>
    request<{ moved: number }>("POST", `/api/v1/categories/${id}/move-records`, { targetId }),
  );
