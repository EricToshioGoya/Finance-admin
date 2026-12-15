import { useState, type SubmitEvent } from "react";
import { useTranslation } from "react-i18next";
import { errorText, type ProblemError } from "../../shared/api/problem";
import { Alert, Button } from "../../shared/ui/Button";
import { SecondaryButton } from "../../shared/ui/Dialog";
import { Field } from "../../shared/ui/Field";
import type { Category } from "../categories/model";
import { amountForInput, parseAmount } from "./amount";
import { CURRENCIES, type Currency } from "./model";

export type EntryFormValues = {
  amount: { amount: string; currency: Currency };
  date: string;
  categoryId: string;
  description: string | null;
};

type Props = {
  initial: EntryFormValues;
  categories: readonly Category[];
  error: ProblemError | null;
  pending: boolean;
  onSubmit: (values: EntryFormValues) => void;
  onCancel: () => void;
};

const SELECT =
  "w-full rounded-md border border-border bg-surface px-3 py-2 outline-none focus-visible:ring-2 focus-visible:ring-accent";

/** Amount, currency, date, category and description of an entry (RF-05.1, RF-06.1). */
export function EntryForm({ initial, categories, error, pending, onSubmit, onCancel }: Props) {
  const { t, i18n } = useTranslation();
  const [amount, setAmount] = useState(amountForInput(initial.amount.amount, i18n.language));
  const [currency, setCurrency] = useState<Currency>(initial.amount.currency);
  const [date, setDate] = useState(initial.date);
  const [categoryId, setCategoryId] = useState(initial.categoryId);
  const [description, setDescription] = useState(initial.description ?? "");
  const [badAmount, setBadAmount] = useState(false);

  const fields = error?.problem.errors ?? {};
  const fieldError = (name: string) => {
    const code = fields[name];
    return code ? errorText(t, code) : undefined;
  };
  const amountError = badAmount ? errorText(t, "entries.amount_invalid") : fieldError("amount") ?? fieldError("amount.amount");
  const known = ["amount", "amount.amount", "date", "categoryId", "description"];
  const otherError = error && !known.some((f) => f in fields) ? errorText(t, error.problem.code) : null;

  function submit(e: SubmitEvent<HTMLFormElement>) {
    e.preventDefault();
    const parsed = parseAmount(amount, i18n.language);
    setBadAmount(parsed === null);
    if (parsed === null) return;
    onSubmit({ amount: { amount: parsed, currency }, date, categoryId, description: description.trim() || null });
  }

  return (
    <form onSubmit={submit} className="space-y-4" noValidate>
      {otherError ? <Alert>{otherError}</Alert> : null}
      <div className="grid grid-cols-[1fr_auto] gap-2">
        <Field
          label={t("entries.amount")}
          inputMode="decimal"
          autoComplete="off"
          required
          value={amount}
          error={amountError}
          onChange={(e) => { setAmount(e.target.value); }}
        />
        <div className="space-y-1">
          <label htmlFor="entry-currency" className="block text-sm font-medium">
            {t("entries.currency")}
          </label>
          <select id="entry-currency" value={currency} onChange={(e) => { setCurrency(e.target.value as Currency); }} className={SELECT}>
            {CURRENCIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
      </div>
      <Field label={t("entries.date")} type="date" required value={date} error={fieldError("date")} onChange={(e) => { setDate(e.target.value); }} />
      <div className="space-y-1">
        <label htmlFor="entry-category" className="block text-sm font-medium">
          {t("entries.category")}
        </label>
        <select
          id="entry-category"
          value={categoryId}
          aria-invalid={fieldError("categoryId") ? true : undefined}
          aria-describedby={fieldError("categoryId") ? "entry-category-error" : undefined}
          onChange={(e) => { setCategoryId(e.target.value); }}
          className={SELECT}
        >
          {categories.map((c) => (
            <option key={c.id} value={c.id}>
              {c.archived ? t("entries.archivedCategory", { name: c.name }) : c.name}
            </option>
          ))}
        </select>
        {fieldError("categoryId") ? (
          <p id="entry-category-error" className="text-sm text-red-700 dark:text-red-400">
            {fieldError("categoryId")}
          </p>
        ) : null}
      </div>
      <Field
        label={t("entries.description")}
        maxLength={200}
        value={description}
        error={fieldError("description")}
        onChange={(e) => { setDescription(e.target.value); }}
      />
      <div className="flex justify-end gap-2">
        <SecondaryButton onClick={onCancel}>{t("entries.cancel")}</SecondaryButton>
        <Button type="submit" disabled={pending || !categoryId} className="w-auto">
          {t("entries.save")}
        </Button>
      </div>
    </form>
  );
}
