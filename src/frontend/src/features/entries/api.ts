import { useInfiniteQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../shared/api/client";
import { fail, guarded } from "../../shared/api/call";
import type { components } from "../../shared/api/schema";
import { CATEGORIES_KEY } from "../categories/api";
import type { EntryKind, EntryList } from "./model";

export const ENTRIES_KEY = ["entries"] as const;

export type EntryFilters = { kind: EntryKind; from: string; to: string; categoryId: string | null };
export type EntryInput = components["schemas"]["EntryCreate"];
export type EntryPatch = components["schemas"]["EntryPatch"];

/** RF-05.5, RF-06.5: entries of the period, newest first, one cursor page at a time. */
export function useEntries(filters: EntryFilters) {
  return useInfiniteQuery({
    queryKey: [...ENTRIES_KEY, filters],
    initialPageParam: null as string | null,
    queryFn: guarded(async ({ pageParam }: { pageParam: string | null }): Promise<EntryList> => {
      const { data, error, response } = await api.GET("/api/v1/entries", {
        params: {
          query: {
            kind: filters.kind,
            from: filters.from,
            to: filters.to,
            ...(filters.categoryId ? { categoryId: filters.categoryId } : {}),
            ...(pageParam ? { cursor: pageParam } : {}),
          },
        },
      });
      return data ?? fail(error, response);
    }),
    getNextPageParam: (last: EntryList) => last.nextCursor ?? undefined,
  });
}

function useInvalidating<TInput, TOutput>(call: (input: TInput) => Promise<TOutput>) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: guarded(call),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ENTRIES_KEY });
      // Categories are refreshed too: deleting one depends on its linked entries (RF-04.2).
      await queryClient.invalidateQueries({ queryKey: CATEGORIES_KEY });
    },
  });
}

/** RF-05.1, RF-06.1 */
export const useCreateEntry = () =>
  useInvalidating(async (body: EntryInput) => {
    const { data, error, response } = await api.POST("/api/v1/entries", { body });
    return data ?? fail(error, response);
  });

/** RF-05.2, RF-06.2 */
export const useUpdateEntry = () =>
  useInvalidating(async ({ id, ...body }: { id: string } & EntryPatch) => {
    const { data, error, response } = await api.PATCH("/api/v1/entries/{entry_id}", {
      params: { path: { entry_id: id } },
      body,
    });
    return data ?? fail(error, response);
  });

/** RF-05.3, RF-06.3 */
export const useDeleteEntry = () =>
  useInvalidating(async (id: string) => {
    const { error, response } = await api.DELETE("/api/v1/entries/{entry_id}", {
      params: { path: { entry_id: id } },
    });
    if (!response.ok) fail(error, response);
  });
