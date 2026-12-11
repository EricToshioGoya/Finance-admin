import { useTranslation } from "react-i18next";

export function HomePage() {
  const { t } = useTranslation();
  return (
    <section className="space-y-2">
      <h1 className="text-2xl font-semibold">{t("home.title")}</h1>
      <p className="text-muted">{t("home.subtitle")}</p>
    </section>
  );
}
