import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { errorText } from "../../shared/api/problem";
import { formatMoney } from "../../shared/format/money";
import { Alert, Button } from "../../shared/ui/Button";
import { Dialog, SecondaryButton } from "../../shared/ui/Dialog";
import { useSession } from "../auth/session";
import { useCategories } from "../categories/api";
import { CategoryBadge } from "../categories/CategoryBadge";
import type { Category } from "../categories/model";
import { useCreateEntry, useDeleteEntry, useEntries, useUpdateEntry } from "./api";
import { EntryForm, type EntryFormValues } from "./EntryForm";
import { CATEGORY_KIND, dateOf, ENTRY_KINDS, monthOf, type Entry, type EntryKind } from "./model";

type Editing = { mode: "create" } | { mode: "edit"; entry: Entry } | null;

const INPUT =
  "rounded-md border border-border bg-surface px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-accent";

/** Entries screen (UC-05): one kind at a time, the period's entries newest first (RNF-05). */
export function EntriesPage() {
  const { t, i18n } = useTranslation();
  const session = useSession();
  const thisMonth = monthOf(new Date());
  const [kind, setKind] = useState<EntryKind>("expense");
  const [from, setFrom] = useState(thisMonth);
  const [to, setTo] = useState(thisMonth);
  const [categoryId, setCategoryId] = useState<string | null>(null);
  const [editing, setEditing] = useState<Editing>(null);
  const [deleting, setDeleting] = useState<Entry | null>(null);

  const categories = useCategories();
  const entries = useEntries({ kind, from, to: to < from ? from : to, categoryId });
  const create = useCreateEntry();
  const update = useUpdateEntry();
  const remove = useDeleteEntry();

  const ofKind = useMemo(
    () => (categories.data ?? []).filter((c) => c.kind === CATEGORY_KIND[kind]),
    [categories.data, kind],
  );
  const byId = useMemo(() => new Map((categories.data ?? []).map((c) => [c.id, c])), [categories.data]);
  const items = entries.data?.pages.flatMap((p) => p.items) ?? [];
  const totals = entries.data?.pages[0]?.totals ?? [];
  const dateFormat = new Intl.DateTimeFormat(i18n.language, { dateStyle: "medium", timeZone: "UTC" });

  function formCategories(current: string | null): Category[] {
    // RB-05: only active categories are offered, plus the entry's own one when archived.
    return ofKind.filter((c) => !c.archived || c.id === current);
  }

  function closeForm() {
    setEditing(null);
    create.reset();
    update.reset();
  }

  function submit(values: EntryFormValues) {
    if (editing?.mode === "edit") {
      update.mutate({ id: editing.entry.id, ...values }, { onSuccess: closeForm });
    } else {
      create.mutate({ kind, ...values }, { onSuccess: closeForm });
    }
  }

  const newEntryDefaults: EntryFormValues = {
    amount: { amount: "", currency: session.data?.workspace.baseCurrency ?? "BRL" },
    date: dateOf(new Date()),
    categoryId: formCategories(null)[0]?.id ?? "",
    description: null,
  };

  return (
    <section className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">{t("entries.title")}</h1>
        <button
          type="button"
          onClick={() => { setEditing({ mode: "create" }); }}
          className="inline-flex items-center gap-1 rounded-md bg-accent px-3 py-2 text-sm font-medium text-on-accent hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          <Plus size={16} aria-hidden="true" />
          {t(`entries.new.${kind}`)}
        </button>
      </div>

      <div role="tablist" aria-label={t("entries.title")} className="flex gap-1 border-b border-border">
        {ENTRY_KINDS.map((k) => (
          <button
            key={k}
            type="button"
            role="tab"
            aria-selected={k === kind}
            onClick={() => { setKind(k); setCategoryId(null); }}
            className={`-mb-px border-b-2 px-3 py-2 text-sm font-medium focus-visible:outline-2 focus-visible:outline-accent ${
              k === kind ? "border-accent text-text" : "border-transparent text-muted hover:text-text"
            }`}
          >
            {t(`entries.kinds.${k}`)}
          </button>
        ))}
      </div>

      <div className="flex flex-wrap items-end gap-3">
        <label className="space-y-1 text-sm">
          <span className="block font-medium">{t("entries.from")}</span>
          <input type="month" value={from} onChange={(e) => { if (e.target.value) setFrom(e.target.value); }} className={INPUT} />
        </label>
        <label className="space-y-1 text-sm">
          <span className="block font-medium">{t("entries.to")}</span>
          <input type="month" value={to} min={from} onChange={(e) => { if (e.target.value) setTo(e.target.value); }} className={INPUT} />
        </label>
        <label className="space-y-1 text-sm">
          <span className="block font-medium">{t("entries.category")}</span>
          <select value={categoryId ?? ""} onChange={(e) => { setCategoryId(e.target.value || null); }} className={INPUT}>
            <option value="">{t("entries.allCategories")}</option>
            {ofKind.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
      </div>

      {totals.length > 0 ? (
        <p className="text-sm text-muted">
          {t("entries.total")}{" "}
          <span className="font-medium text-text">
            {totals.map((x) => formatMoney(x.amount, i18n.language)).join(" · ")}
          </span>
        </p>
      ) : null}

      {entries.error ? <Alert>{errorText(t, entries.error.problem.code)}</Alert> : null}
      {remove.error ? <Alert>{errorText(t, remove.error.problem.code)}</Alert> : null}

      <div role="tabpanel" aria-label={t(`entries.kinds.${kind}`)}>
        {entries.isPending ? null : items.length === 0 ? (
          <p className="text-muted">{t("entries.empty")}</p>
        ) : (
          <ul className="divide-y divide-border rounded-xl border border-border bg-surface">
            {items.map((entry) => {
              const category = byId.get(entry.categoryId);
              const title = entry.description ?? category?.name ?? "";
              return (
                <li key={entry.id} className="flex items-center gap-3 px-3 py-2">
                  {category ? <CategoryBadge icon={category.icon} color={category.color} /> : null}
                  <div className="min-w-0 flex-1">
                    <p className="truncate">{title}</p>
                    <p className="truncate text-sm text-muted">
                      {dateFormat.format(new Date(`${entry.date}T00:00:00Z`))}
                      {entry.description && category ? ` · ${category.name}` : ""}
                      {entry.scheduled ? (
                        <span className="ml-2 rounded bg-bg px-1.5 py-0.5 text-xs font-medium text-text">{t("entries.scheduled")}</span>
                      ) : null}
                    </p>
                  </div>
                  <span className="whitespace-nowrap font-medium tabular-nums">{formatMoney(entry.amount, i18n.language)}</span>
                  <IconButton label={t("entries.edit", { name: title })} onClick={() => { setEditing({ mode: "edit", entry }); }}>
                    <Pencil size={18} />
                  </IconButton>
                  <IconButton label={t("entries.delete_named", { name: title })} onClick={() => { setDeleting(entry); }}>
                    <Trash2 size={18} />
                  </IconButton>
                </li>
              );
            })}
          </ul>
        )}
        {entries.hasNextPage ? (
          <div className="mt-4 flex justify-center">
            <SecondaryButton onClick={() => void entries.fetchNextPage()} disabled={entries.isFetchingNextPage}>
              {t("entries.loadMore")}
            </SecondaryButton>
          </div>
        ) : null}
      </div>

      {editing ? (
        <Dialog title={editing.mode === "create" ? t(`entries.new.${kind}`) : t("entries.editTitle")} onClose={closeForm}>
          <EntryForm
            initial={
              editing.mode === "create"
                ? newEntryDefaults
                : {
                    amount: editing.entry.amount,
                    date: editing.entry.date,
                    categoryId: editing.entry.categoryId,
                    description: editing.entry.description,
                  }
            }
            categories={formCategories(editing.mode === "edit" ? editing.entry.categoryId : null)}
            error={editing.mode === "create" ? create.error : update.error}
            pending={create.isPending || update.isPending}
            onCancel={closeForm}
            onSubmit={submit}
          />
        </Dialog>
      ) : null}

      {deleting ? (
        <Dialog title={t("entries.deleteTitle")} onClose={() => { setDeleting(null); }}>
          <p className="mb-4 text-muted">{t("entries.deleteText")}</p>
          <div className="flex justify-end gap-2">
            <SecondaryButton onClick={() => { setDeleting(null); }}>{t("entries.cancel")}</SecondaryButton>
            <Button
              type="button"
              className="w-auto"
              disabled={remove.isPending}
              onClick={() => { remove.mutate(deleting.id, { onSettled: () => { setDeleting(null); } }); }}
            >
              {t("entries.delete")}
            </Button>
          </div>
        </Dialog>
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
