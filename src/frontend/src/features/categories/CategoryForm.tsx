import { useState, type SubmitEvent } from "react";
import { useTranslation } from "react-i18next";
import { errorText } from "../../shared/api/problem";
import type { ProblemError } from "../../shared/api/problem";
import { Alert, Button } from "../../shared/ui/Button";
import { SecondaryButton } from "../../shared/ui/Dialog";
import { Field } from "../../shared/ui/Field";
import { CATEGORY_COLORS, CATEGORY_ICONS, type CategoryColor, type CategoryIcon } from "./model";
import { COLORS, ICONS, SWATCHES } from "./palette";
import type { CategoryInput } from "./api";

type Props = {
  initial: CategoryInput;
  error: ProblemError | null;
  pending: boolean;
  onSubmit: (input: CategoryInput) => void;
  onCancel: () => void;
};

/** Name, icon and color of a category (RF-02.1, RF-02.2, RF-02.7). */
export function CategoryForm({ initial, error, pending, onSubmit, onCancel }: Props) {
  const { t } = useTranslation();
  const [name, setName] = useState(initial.name);
  const [icon, setIcon] = useState<CategoryIcon>(initial.icon);
  const [color, setColor] = useState<CategoryColor>(initial.color);

  const nameError = error?.problem.errors.name;
  function submit(e: SubmitEvent<HTMLFormElement>) {
    e.preventDefault();
    onSubmit({ name: name.trim(), icon, color });
  }

  return (
    <form onSubmit={submit} className="space-y-4" noValidate>
      {error && !nameError ? <Alert>{errorText(t, error.problem.code)}</Alert> : null}
      <Field
        label={t("categories.name")}
        required
        maxLength={40}
        value={name}
        error={nameError ? errorText(t, nameError) : undefined}
        onChange={(e) => { setName(e.target.value); }}
      />
      <fieldset>
        <legend className="mb-2 text-sm font-medium">{t("categories.icon")}</legend>
        <div role="radiogroup" aria-label={t("categories.icon")} className="grid grid-cols-8 gap-1">
          {CATEGORY_ICONS.map((token) => {
            const Icon = ICONS[token];
            const selected = token === icon;
            return (
              <button
                key={token}
                type="button"
                role="radio"
                aria-checked={selected}
                aria-label={t(`categories.icons.${token}`)}
                title={t(`categories.icons.${token}`)}
                onClick={() => { setIcon(token); }}
                className={`flex h-9 items-center justify-center rounded-md border focus-visible:outline-2 focus-visible:outline-accent ${
                  selected ? `${COLORS[color]} border-text` : "border-transparent text-muted hover:border-border"
                }`}
              >
                <Icon size={18} aria-hidden="true" />
              </button>
            );
          })}
        </div>
      </fieldset>
      <fieldset>
        <legend className="mb-2 text-sm font-medium">{t("categories.color")}</legend>
        <div role="radiogroup" aria-label={t("categories.color")} className="flex flex-wrap gap-2">
          {CATEGORY_COLORS.map((token) => {
            const selected = token === color;
            return (
              <button
                key={token}
                type="button"
                role="radio"
                aria-checked={selected}
                aria-label={t(`categories.colors.${token}`)}
                title={t(`categories.colors.${token}`)}
                onClick={() => { setColor(token); }}
                className={`h-8 w-8 rounded-full p-0.5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent ${
                  selected ? "ring-2 ring-text ring-offset-2 ring-offset-surface" : ""
                }`}
              >
                <span aria-hidden="true" className={`block h-full w-full rounded-full ${SWATCHES[token]}`} />
              </button>
            );
          })}
        </div>
      </fieldset>
      <div className="flex gap-2">
        <SecondaryButton onClick={onCancel} className="flex-1">
          {t("categories.cancel")}
        </SecondaryButton>
        <Button type="submit" disabled={pending || name.trim() === ""} className="flex-1">
          {t("categories.save")}
        </Button>
      </div>
    </form>
  );
}
