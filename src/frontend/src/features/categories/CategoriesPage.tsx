import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Archive, ArchiveRestore, ChevronDown, ChevronUp, Pencil, Plus, Trash2 } from "lucide-react";
import { errorText } from "../../shared/api/problem";
import { ActionButton, Alert } from "../../shared/ui/Button";
import { Card } from "../../shared/ui/Card";
import { Dialog } from "../../shared/ui/Dialog";
import { IconButton } from "../../shared/ui/IconButton";
import { PageHeader } from "../../shared/ui/PageHeader";
import { SegmentedTabs } from "../../shared/ui/SegmentedTabs";
import { useCategories, useCreateCategory, useReorderCategories, useUpdateCategory } from "./api";
import { CategoryForm } from "./CategoryForm";
import { DeleteCategoryDialog } from "./DeleteCategoryDialog";
import { CATEGORY_KINDS, categoriesOfKind, DEFAULT_COLOR, DEFAULT_ICON, reorderedIds, type Category, type CategoryKind } from "./model";
import { CategoryBadge } from "./CategoryBadge";

type Editing = { mode: "create" } | { mode: "edit"; category: Category } | null;

/** Categories screen (UC-04): one kind at a time, in the user's order (RNF-05). */
export function CategoriesPage() {
  const { t } = useTranslation();
  const [kind, setKind] = useState<CategoryKind>("expense_category");
  const [editing, setEditing] = useState<Editing>(null);
  const [deleting, setDeleting] = useState<Category | null>(null);
  const categories = useCategories();
  const create = useCreateCategory();
  const update = useUpdateCategory();
  const reorder = useReorderCategories();

  const { active, archived } = categoriesOfKind(categories.data ?? [], kind);
  const rowError = update.error ?? reorder.error;

  function move(id: string, delta: -1 | 1) {
    // Every category of the kind, archived ones included and kept in place (plan and spec S2).
    const ids = reorderedIds(categories.data ?? [], kind, id, delta);
    if (ids !== null) reorder.mutate({ kind, ids });
  }

  function closeForm() {
    setEditing(null);
    create.reset();
    update.reset();
  }

  return (
    <section className="space-y-6">
      <PageHeader
        title={t("categories.title")}
        subtitle={t("categories.subtitle")}
        action={
          <ActionButton onClick={() => { setEditing({ mode: "create" }); }}>
            <Plus size={16} aria-hidden="true" />
            {t("categories.new")}
          </ActionButton>
        }
      />

      <SegmentedTabs
        label={t("categories.title")}
        items={CATEGORY_KINDS.map((k) => ({ value: k, label: t(`categories.kinds.${k}`) }))}
        value={kind}
        onChange={setKind}
      />

      {categories.error ? <Alert>{errorText(t, categories.error.problem.code)}</Alert> : null}
      {rowError ? <Alert>{errorText(t, rowError.problem.code)}</Alert> : null}

      <div role="tabpanel" aria-label={t(`categories.kinds.${kind}`)} className="space-y-6">
        {categories.isPending ? null : active.length === 0 ? (
          <Card>
            <p className="text-muted">{t("categories.empty")}</p>
          </Card>
        ) : (
          <ul className="divide-y divide-border overflow-hidden rounded-2xl border border-border bg-surface shadow-card">
            {active.map((c, i) => (
              <li key={c.id} className="flex items-center gap-3 px-4 py-3">
                <CategoryBadge icon={c.icon} color={c.color} />
                <span className="min-w-0 flex-1 truncate">{c.name}</span>
                <IconButton label={t("categories.moveUp", { name: c.name })} disabled={i === 0 || reorder.isPending} onClick={() => { move(c.id, -1); }}>
                  <ChevronUp size={18} />
                </IconButton>
                <IconButton label={t("categories.moveDown", { name: c.name })} disabled={i === active.length - 1 || reorder.isPending} onClick={() => { move(c.id, 1); }}>
                  <ChevronDown size={18} />
                </IconButton>
                <IconButton label={t("categories.edit", { name: c.name })} onClick={() => { setEditing({ mode: "edit", category: c }); }}>
                  <Pencil size={18} />
                </IconButton>
                <IconButton label={t("categories.archive", { name: c.name })} onClick={() => { update.mutate({ id: c.id, archived: true }); }}>
                  <Archive size={18} />
                </IconButton>
                <IconButton label={t("categories.delete_named", { name: c.name })} onClick={() => { setDeleting(c); }}>
                  <Trash2 size={18} />
                </IconButton>
              </li>
            ))}
          </ul>
        )}

        {archived.length > 0 ? (
          <div className="space-y-2">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-muted">{t("categories.archived")}</h2>
            <ul className="divide-y divide-border overflow-hidden rounded-2xl border border-dashed border-border">
              {archived.map((c) => (
                <li key={c.id} className="flex items-center gap-3 px-4 py-2.5 text-muted">
                  <CategoryBadge icon={c.icon} color={c.color} size="sm" />
                  <span className="min-w-0 flex-1 truncate">{c.name}</span>
                  <IconButton label={t("categories.unarchive", { name: c.name })} onClick={() => { update.mutate({ id: c.id, archived: false }); }}>
                    <ArchiveRestore size={18} />
                  </IconButton>
                  <IconButton label={t("categories.delete_named", { name: c.name })} onClick={() => { setDeleting(c); }}>
                    <Trash2 size={18} />
                  </IconButton>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </div>

      {editing ? (
        <Dialog title={editing.mode === "create" ? t("categories.newIn", { kind: t(`categories.kinds.${kind}`) }) : t("categories.editTitle")} onClose={closeForm}>
          <CategoryForm
            initial={editing.mode === "create" ? { name: "", icon: DEFAULT_ICON, color: DEFAULT_COLOR } : editing.category}
            error={editing.mode === "create" ? create.error : update.error}
            pending={create.isPending || update.isPending}
            onCancel={closeForm}
            onSubmit={(input) => {
              if (editing.mode === "create") create.mutate({ ...input, kind }, { onSuccess: closeForm });
              else update.mutate({ id: editing.category.id, ...input }, { onSuccess: closeForm });
            }}
          />
        </Dialog>
      ) : null}

      {deleting ? (
        <DeleteCategoryDialog
          category={deleting}
          targets={active.filter((c) => c.id !== deleting.id)}
          onClose={() => { setDeleting(null); }}
        />
      ) : null}
    </section>
  );
}

