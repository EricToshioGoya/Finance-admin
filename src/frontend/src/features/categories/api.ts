import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../shared/api/client";
import { fail, guarded } from "../../shared/api/call";
import type { CategoryColor, CategoryIcon, CategoryKind } from "./model";

export const CATEGORIES_KEY = ["categories"] as const;

/** RF-02.5 */
export function useCategories() {
  return useQuery({
    queryKey: CATEGORIES_KEY,
    queryFn: guarded(async () => {
      const { data, error, response } = await api.GET("/api/v1/categories");
      return data?.items ?? fail(error, response);
    }),
  });
}

export type CategoryInput = { name: string; icon: CategoryIcon; color: CategoryColor };

function useInvalidating<TInput, TOutput>(call: (input: TInput) => Promise<TOutput>) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: guarded(call),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: CATEGORIES_KEY }),
  });
}

/** RF-02.1, RF-02.7 */
export const useCreateCategory = () =>
  useInvalidating(async (body: CategoryInput & { kind: CategoryKind }) => {
    const { data, error, response } = await api.POST("/api/v1/categories", { body });
    return data ?? fail(error, response);
  });

/** RF-02.2 – RF-02.4, RF-02.7 */
export const useUpdateCategory = () =>
  useInvalidating(async ({ id, ...body }: { id: string } & Partial<CategoryInput & { archived: boolean }>) => {
    const { data, error, response } = await api.PATCH("/api/v1/categories/{category_id}", {
      params: { path: { category_id: id } },
      body,
    });
    return data ?? fail(error, response);
  });

/** RF-02.6 */
export const useReorderCategories = () =>
  useInvalidating(async (body: { kind: CategoryKind; ids: string[] }) => {
    const { data, error, response } = await api.PUT("/api/v1/categories/order", { body });
    return data ?? fail(error, response);
  });

/** RF-04.1, RF-04.2 */
export const useDeleteCategory = () =>
  useInvalidating(async (id: string) => {
    const { error, response } = await api.DELETE("/api/v1/categories/{category_id}", {
      params: { path: { category_id: id } },
    });
    if (!response.ok) fail(error, response);
  });

/** RF-04.3 */
export const useMoveRecords = () =>
  useInvalidating(async ({ id, targetId }: { id: string; targetId: string }) => {
    const { data, error, response } = await api.POST("/api/v1/categories/{category_id}/move-records", {
      params: { path: { category_id: id } },
      body: { targetId },
    });
    return data ?? fail(error, response);
  });
