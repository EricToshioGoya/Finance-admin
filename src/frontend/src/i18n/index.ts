import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import enUS from "./en-US.json";
import ptBR from "./pt-BR.json";
import { detectLocale, isLocale, type Locale } from "./locales";
import { readStored, writeStored } from "../shared/storage";

const STORAGE_KEY = "fa.locale";

export function initialLocale(): Locale {
  const stored = readStored(STORAGE_KEY);
  if (isLocale(stored)) return stored;
  return detectLocale(navigator.languages.length > 0 ? navigator.languages : [navigator.language]);
}

export function changeLocale(locale: Locale): Promise<unknown> {
  writeStored(STORAGE_KEY, locale);
  return i18n.changeLanguage(locale);
}

i18n.on("languageChanged", (lng) => {
  document.documentElement.lang = lng;
});

void i18n.use(initReactI18next).init({
  resources: { "en-US": { translation: enUS }, "pt-BR": { translation: ptBR } },
  lng: initialLocale(),
  fallbackLng: "en-US",
  interpolation: { escapeValue: false }, // React already escapes output
  returnNull: false,
});

export default i18n;
