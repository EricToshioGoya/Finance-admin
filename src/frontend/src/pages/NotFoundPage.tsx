import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import { Card } from "../shared/ui/Card";

export function NotFoundPage() {
  const { t } = useTranslation();
  return (
    <Card className="mx-auto max-w-md space-y-3 text-center">
      <p aria-hidden="true" className="text-5xl font-bold tracking-tight text-accent">404</p>
      <h1 className="text-2xl font-semibold">{t("notFound.title")}</h1>
      <Link to="/" className="font-medium text-accent underline-offset-4 hover:underline">
        {t("notFound.back")}
      </Link>
    </Card>
  );
}
