import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Archive, ArchiveRestore, ChevronDown, ChevronUp, Pencil, Plus, Trash2 } from "lucide-react";
import { errorText } from "../../shared/api/problem";
import { Alert } from "../../shared/ui/Button";
import { Dialog } from "../../shared/ui/Dialog";
import { useCategories, useCreateCategory, useReorderCategories, useUpdateCategory } from "./api";
import { CategoryForm } from "./CategoryForm";
import { DeleteCategoryDialog } from "./DeleteCategoryDialog";
import { CATEGORY_KINDS, categoriesOfKind, DEFAULT_COLOR, DEFAULT_ICON, type Category, type CategoryKind } from "./model";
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

  function move(index: number, delta: -1 | 1) {
    const ids = active.map((c) => c.id);
    const [moved] = ids.splice(index, 1);
    if (moved === undefined) return;
    ids.splice(index + delta, 0, moved);
    // The order request carries every category of the kind, archived ones included (plan S2).
    reorder.mutate({ kind, ids: [...ids, ...archived.map((c) => c.id)] });
  }

  function closeForm() {
    setEditing(null);
    create.reset();
    update.reset();
  }

  return (
    <section className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">{t("categories.title")}</h1>
        <button
          type="button"
          onClick={() => { setEditing({ mode: "create" }); }}
          className="inline-flex items-center gap-1 rounded-md bg-accent px-3 py-2 text-sm font-medium text-on-accent hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          <Plus size={16} aria-hidden="true" />
          {t("categories.new")}
        </button>
      </div>

      <div role="tablist" aria-label={t("categories.title")} className="flex gap-1 overflow-x-auto border-b border-border">
        {CATEGORY_KINDS.map((k) => (
          <button
            key={k}
            type="button"
            role="tab"
            aria-selected={k === kind}
            onClick={() => { setKind(k); }}
            className={`-mb-px whitespace-nowrap border-b-2 px-3 py-2 text-sm font-medium focus-visible:outline-2 focus-visible:outline-accent ${
              k === kind ? "border-accent text-text" : "border-transparent text-muted hover:text-text"
            }`}
          >
            {t(`categories.kinds.${k}`)}
          </button>
        ))}
      </div>

      {categories.error ? <Alert>{errorText(t, categories.error.problem.code)}</Alert> : null}
      {rowError ? <Alert>{errorText(t, rowError.problem.code)}</Alert> : null}

      <div role="tabpanel" aria-label={t(`categories.kinds.${kind}`)} className="space-y-6">
        {categories.isPending ? null : active.length === 0 ? (
          <p className="text-muted">{t("categories.empty")}</p>
        ) : (
          <ul className="divide-y divide-border rounded-xl border border-border bg-surface">
            {active.map((c, i) => (
              <li key={c.id} className="flex items-center gap-3 px-3 py-2">
                <CategoryBadge icon={c.icon} color={c.color} />
                <span className="min-w-0 flex-1 truncate">{c.name}</span>
                <IconButton label={t("categories.moveUp", { name: c.name })} disabled={i === 0 || reorder.isPending} onClick={() => { move(i, -1); }}>
                  <ChevronUp size={18} />
                </IconButton>
                <IconButton label={t("categories.moveDown", { name: c.name })} disabled={i === active.length - 1 || reorder.isPending} onClick={() => { move(i, 1); }}>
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
            <h2 className="text-sm font-medium text-muted">{t("categories.archived")}</h2>
            <ul className="divide-y divide-border rounded-xl border border-dashed border-border">
              {archived.map((c) => (
                <li key={c.id} className="flex items-center gap-3 px-3 py-2 text-muted">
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

function IconButton({ label, children, ...props }: { label: string } & React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      {...props}
      className="rounded-md p-1.5 text-muted hover:bg-bg hover:text-text focus-visible:outline-2 focus-visible:outline-accent disabled:opacity-30"
    >
      <span aria-hidden="true">{children}</span>
    </button>
  );
}
