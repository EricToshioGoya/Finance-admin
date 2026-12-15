import { useState } from "react";
import { useTranslation } from "react-i18next";
import { errorText } from "../../shared/api/problem";
import { Alert, Button } from "../../shared/ui/Button";
import { Dialog, SecondaryButton } from "../../shared/ui/Dialog";
import { useDeleteCategory, useMoveRecords, useUpdateCategory } from "./api";
import type { Category } from "./model";

type Props = { category: Category; targets: Category[]; onClose: () => void };

/**
 * RF-04.1: delete a category without records. RF-04.2: with records the system refuses and offers
 * to archive it or move its records. RF-04.3: move to another active category of the same kind.
 */
export function DeleteCategoryDialog({ category, targets, onClose }: Props) {
  const { t } = useTranslation();
  const remove = useDeleteCategory();
  const archive = useUpdateCategory();
  const move = useMoveRecords();
  const [targetId, setTargetId] = useState(targets[0]?.id ?? "");

  const inUse = remove.error?.problem.code === "categories.in_use";
  const otherError = remove.error && !inUse ? remove.error : (archive.error ?? move.error);

  if (move.isSuccess) {
    return (
      <Dialog title={t("categories.inUseTitle", { name: category.name })} onClose={onClose}>
        <p role="status" className="mb-4 text-sm">
          {t("categories.moved", { count: move.data.moved })}
        </p>
        <SecondaryButton onClick={onClose} className="w-full">
          {t("categories.close")}
        </SecondaryButton>
      </Dialog>
    );
  }

  if (inUse) {
    return (
      <Dialog title={t("categories.inUseTitle", { name: category.name })} onClose={onClose}>
        <div className="space-y-4">
          <p className="text-sm text-muted">{t("categories.inUseText")}</p>
          {otherError ? <Alert>{errorText(t, otherError.problem.code)}</Alert> : null}
          <SecondaryButton
            className="w-full"
            disabled={archive.isPending}
            onClick={() => { archive.mutate({ id: category.id, archived: true }, { onSuccess: onClose }); }}
          >
            {t("categories.archiveInstead")}
          </SecondaryButton>
          {targets.length > 0 ? (
            <div className="space-y-2">
              <label htmlFor="move-target" className="block text-sm font-medium">
                {t("categories.moveTo")}
              </label>
              <select
                id="move-target"
                value={targetId}
                onChange={(e) => { setTargetId(e.target.value); }}
                className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30"
              >
                {targets.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
              <Button disabled={move.isPending} onClick={() => { move.mutate({ id: category.id, targetId }); }}>
                {t("categories.moveButton")}
              </Button>
            </div>
          ) : (
            <p className="text-sm text-muted">{t("categories.noTargets")}</p>
          )}
        </div>
      </Dialog>
    );
  }

  return (
    <Dialog title={t("categories.deleteTitle", { name: category.name })} onClose={onClose}>
      <div className="space-y-4">
        <p className="text-sm text-muted">{t("categories.deleteText")}</p>
        {otherError ? <Alert>{errorText(t, otherError.problem.code)}</Alert> : null}
        <div className="flex gap-2">
          <SecondaryButton onClick={onClose} className="flex-1">
            {t("categories.cancel")}
          </SecondaryButton>
          <button
            type="button"
            disabled={remove.isPending}
            onClick={() => { remove.mutate(category.id, { onSuccess: onClose }); }}
            className="flex-1 rounded-lg bg-red-700 px-4 py-2 font-medium text-white hover:bg-red-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-700 disabled:opacity-60"
          >
            {t("categories.delete")}
          </button>
        </div>
      </div>
    </Dialog>
  );
}
