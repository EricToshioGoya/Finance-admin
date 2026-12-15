import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { Pencil, Plus, Trash2, TrendingDown, TrendingUp } from "lucide-react";
import { errorText } from "../../shared/api/problem";
import { formatMoney } from "../../shared/format/money";
import { ActionButton, Alert, Button } from "../../shared/ui/Button";
import { Card } from "../../shared/ui/Card";
import { Dialog, SecondaryButton } from "../../shared/ui/Dialog";
import { CONTROL } from "../../shared/ui/form";
import { IconButton } from "../../shared/ui/IconButton";
import { PageHeader } from "../../shared/ui/PageHeader";
import { SegmentedTabs } from "../../shared/ui/SegmentedTabs";
import { StatCard } from "../../shared/ui/StatCard";
import { useSession } from "../auth/session";
import { useCategories } from "../categories/api";
import { CategoryBadge } from "../categories/CategoryBadge";
import type { Category } from "../categories/model";
import { useCreateEntry, useDeleteEntry, useEntries, useUpdateEntry } from "./api";
import { EntryForm, type EntryFormValues } from "./EntryForm";
import { CATEGORY_KIND, dateOf, ENTRY_KINDS, monthOf, type Entry, type EntryKind } from "./model";

type Editing = { mode: "create" } | { mode: "edit"; entry: Entry } | null;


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
      <PageHeader
        title={t("entries.title")}
        subtitle={t("entries.subtitle")}
        action={
          <ActionButton onClick={() => { setEditing({ mode: "create" }); }}>
            <Plus size={16} aria-hidden="true" />
            {t(`entries.new.${kind}`)}
          </ActionButton>
        }
      />

      <Card>
        <div className="flex flex-wrap items-end justify-between gap-4">
          <SegmentedTabs
            label={t("entries.title")}
            items={ENTRY_KINDS.map((k) => ({ value: k, label: t(`entries.kinds.${k}`) }))}
            value={kind}
            onChange={(k) => { setKind(k); setCategoryId(null); }}
          />
          <div className="grid w-full gap-3 sm:flex sm:w-auto sm:flex-wrap sm:items-end">
            <label className="space-y-1 text-sm">
              <span className="block font-medium text-muted">{t("entries.from")}</span>
              <input type="month" value={from} onChange={(e) => { if (e.target.value) setFrom(e.target.value); }} className={`${CONTROL} w-full`} />
            </label>
            <label className="space-y-1 text-sm">
              <span className="block font-medium text-muted">{t("entries.to")}</span>
              <input type="month" value={to} min={from} onChange={(e) => { if (e.target.value) setTo(e.target.value); }} className={`${CONTROL} w-full`} />
            </label>
            <label className="space-y-1 text-sm">
              <span className="block font-medium text-muted">{t("entries.category")}</span>
              <select value={categoryId ?? ""} onChange={(e) => { setCategoryId(e.target.value || null); }} className={`${CONTROL} w-full`}>
                <option value="">{t("entries.allCategories")}</option>
                {ofKind.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
        </div>
      </Card>

      {totals.length > 0 ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {totals.map((x) => (
            <StatCard
              key={x.amount.currency}
              label={t(`entries.totalOf.${kind}`, { currency: x.amount.currency })}
              value={formatMoney(x.amount, i18n.language)}
              icon={kind === "income" ? TrendingUp : TrendingDown}
              tone={kind === "income" ? "green" : "red"}
            />
          ))}
        </div>
      ) : null}

      {entries.error ? <Alert>{errorText(t, entries.error.problem.code)}</Alert> : null}
      {remove.error ? <Alert>{errorText(t, remove.error.problem.code)}</Alert> : null}

      <div role="tabpanel" aria-label={t(`entries.kinds.${kind}`)}>
        {entries.isPending ? null : items.length === 0 ? (
          <Card>
            <p className="text-muted">{t("entries.empty")}</p>
          </Card>
        ) : (
          <ul className="divide-y divide-border overflow-hidden rounded-2xl border border-border bg-surface shadow-card">
            {items.map((entry) => {
              const category = byId.get(entry.categoryId);
              const title = entry.description ?? category?.name ?? "";
              return (
                <li key={entry.id} className="flex items-center gap-3 px-4 py-3">
                  {category ? <CategoryBadge icon={category.icon} color={category.color} /> : null}
                  <div className="min-w-0 flex-1">
                    <p className="truncate font-medium">{title}</p>
                    <p className="truncate text-sm text-muted">
                      {dateFormat.format(new Date(`${entry.date}T00:00:00Z`))}
                      {entry.description && category ? ` · ${category.name}` : ""}
                      {entry.scheduled ? (
                        <span className="ml-2 rounded-full bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-900 dark:bg-amber-950 dark:text-amber-200">{t("entries.scheduled")}</span>
                      ) : null}
                    </p>
                  </div>
                  <span className={`whitespace-nowrap font-semibold tabular-nums ${entry.kind === "income" ? "text-success" : ""}`}>{formatMoney(entry.amount, i18n.language)}</span>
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

