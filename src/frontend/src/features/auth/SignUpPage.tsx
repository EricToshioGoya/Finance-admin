import { useState, type SubmitEvent } from "react";
import { Link, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { isLocale } from "../../i18n/locales";
import { errorText } from "../../shared/api/problem";
import { Alert, Button } from "../../shared/ui/Button";
import { Field } from "../../shared/ui/Field";
import { useSignUp } from "./session";

const CURRENCIES = ["BRL", "USD", "EUR"] as const;
type Currency = (typeof CURRENCIES)[number];

/** RF-01.1, RF-01.2, RF-01.6: sign-up with base currency; language follows the current UI. */
export function SignUpPage() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const signUp = useSignUp();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [baseCurrency, setBaseCurrency] = useState<Currency>(i18n.language === "pt-BR" ? "BRL" : "USD");

  const fieldErrors = signUp.error?.problem.errors ?? {};
  const fieldError = (name: string) => (fieldErrors[name] ? errorText(t, fieldErrors[name]) : undefined);
  const hasFieldErrors = Object.keys(fieldErrors).length > 0;

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const language = isLocale(i18n.language) ? i18n.language : "en-US";
    signUp.mutate({ email, password, baseCurrency, language }, { onSuccess: () => void navigate("/", { replace: true }) });
  }

  return (
    <form onSubmit={submit} className="space-y-4" noValidate>
      <h1 className="text-xl font-semibold">{t("auth.signUp.title")}</h1>
      {signUp.error && !hasFieldErrors ? <Alert>{errorText(t, signUp.error.problem.code)}</Alert> : null}
      <Field label={t("auth.email")} type="email" autoComplete="email" required value={email} error={fieldError("email")} onChange={(e) => { setEmail(e.target.value); }} />
      <Field label={t("auth.password")} type="password" autoComplete="new-password" required value={password} hint={t("auth.passwordHint")} error={fieldError("password")} onChange={(e) => { setPassword(e.target.value); }} />
      <div className="space-y-1">
        <label htmlFor="base-currency" className="block text-sm font-medium">
          {t("auth.baseCurrency")}
        </label>
        <select
          id="base-currency"
          value={baseCurrency}
          onChange={(e) => { setBaseCurrency(e.target.value as Currency); }}
          className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30"
        >
          {CURRENCIES.map((c) => (
            <option key={c} value={c}>
              {t(`auth.currency.${c}`)}
            </option>
          ))}
        </select>
      </div>
      <Button type="submit" disabled={signUp.isPending}>
        {t("auth.signUp.submit")}
      </Button>
      <p className="text-sm text-muted">
        {t("auth.signUp.haveAccount")}{" "}
        <Link to="/login" className="text-accent underline underline-offset-4 hover:opacity-80">
          {t("auth.signUp.loginLink")}
        </Link>
      </p>
    </form>
  );
}
