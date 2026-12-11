import { useState, type SubmitEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { errorText } from "../../shared/api/problem";
import { Alert, Button } from "../../shared/ui/Button";
import { Field } from "../../shared/ui/Field";
import { useLogin } from "./session";

/** RF-01.3, RF-01.4: login; one generic message for wrong e-mail or password. */
export function LoginPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const login = useLogin();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    login.mutate(
      { email, password },
      {
        onSuccess: () => {
          const from = (location.state as { from?: string } | null)?.from;
          void navigate(from ?? "/", { replace: true });
        },
      },
    );
  }

  return (
    <form onSubmit={submit} className="space-y-4" noValidate>
      <h1 className="text-xl font-semibold">{t("auth.login.title")}</h1>
      {login.error ? <Alert>{errorText(t, login.error.problem.code)}</Alert> : null}
      <Field label={t("auth.email")} type="email" autoComplete="email" required value={email} onChange={(e) => { setEmail(e.target.value); }} />
      <Field label={t("auth.password")} type="password" autoComplete="current-password" required value={password} onChange={(e) => { setPassword(e.target.value); }} />
      <Button type="submit" disabled={login.isPending}>
        {t("auth.login.submit")}
      </Button>
      <div className="flex flex-col gap-1 text-sm">
        <Link to="/forgot-password" className="text-accent underline underline-offset-4 hover:opacity-80">
          {t("auth.login.forgot")}
        </Link>
        <span className="text-muted">
          {t("auth.login.noAccount")}{" "}
          <Link to="/sign-up" className="text-accent underline underline-offset-4 hover:opacity-80">
            {t("auth.login.signUpLink")}
          </Link>
        </span>
      </div>
    </form>
  );
}
