import { useState, type SubmitEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";
import { useTranslation } from "react-i18next";
import { errorText } from "../../shared/api/problem";
import { Alert, Button } from "../../shared/ui/Button";
import { Field } from "../../shared/ui/Field";
import { useConfirmPasswordReset } from "./session";

/** RF-20.2, RF-20.3: new password through the e-mailed link; invalid links offer a new request. */
export function ResetPasswordPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const token = params.get("token") ?? "";
  const confirm = useConfirmPasswordReset();
  const [newPassword, setNewPassword] = useState("");

  const code = confirm.error?.problem.code;
  if (token === "" || code === "identity.reset_link_invalid") {
    return (
      <div className="space-y-3">
        <h1 className="text-xl font-semibold">{t("auth.reset.invalidTitle")}</h1>
        <p className="text-sm text-muted">{t("auth.reset.invalidText")}</p>
        <Link to="/forgot-password" className="block text-sm text-accent underline underline-offset-4 hover:opacity-80">
          {t("auth.reset.requestNew")}
        </Link>
      </div>
    );
  }

  const fieldError = confirm.error?.problem.errors.newPassword;

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    confirm.mutate({ token, newPassword }, { onSuccess: () => void navigate("/", { replace: true }) });
  }

  return (
    <form onSubmit={submit} className="space-y-4" noValidate>
      <h1 className="text-xl font-semibold">{t("auth.reset.title")}</h1>
      {confirm.error && !fieldError ? <Alert>{errorText(t, confirm.error.problem.code)}</Alert> : null}
      <Field
        label={t("auth.reset.newPassword")}
        type="password"
        autoComplete="new-password"
        required
        value={newPassword}
        hint={t("auth.passwordHint")}
        error={fieldError ? errorText(t, fieldError) : undefined}
        onChange={(e) => { setNewPassword(e.target.value); }}
      />
      <Button type="submit" disabled={confirm.isPending}>
        {t("auth.reset.submit")}
      </Button>
    </form>
  );
}
