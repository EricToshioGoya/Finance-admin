import { useState, type SubmitEvent } from "react";
import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import { errorText } from "../../shared/api/problem";
import { Alert, Button } from "../../shared/ui/Button";
import { Field } from "../../shared/ui/Field";
import { useRequestPasswordReset } from "./session";

/** RF-20.1: the same confirmation whether or not the e-mail is registered. */
export function ForgotPasswordPage() {
  const { t } = useTranslation();
  const request = useRequestPasswordReset();
  const [email, setEmail] = useState("");

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    request.mutate(email);
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">{t("auth.forgot.title")}</h1>
      {request.isSuccess ? (
        <p role="status" className="text-sm">
          {t("auth.forgot.sent")}
        </p>
      ) : (
        <form onSubmit={submit} className="space-y-4" noValidate>
          <p className="text-sm text-muted">{t("auth.forgot.description")}</p>
          {request.error ? <Alert>{errorText(t, request.error.problem.code)}</Alert> : null}
          <Field label={t("auth.email")} type="email" autoComplete="email" required value={email} onChange={(e) => { setEmail(e.target.value); }} />
          <Button type="submit" disabled={request.isPending}>
            {t("auth.forgot.submit")}
          </Button>
        </form>
      )}
      <Link to="/login" className="block text-sm text-accent underline underline-offset-4 hover:opacity-80">
        {t("auth.forgot.backToLogin")}
      </Link>
    </div>
  );
}
