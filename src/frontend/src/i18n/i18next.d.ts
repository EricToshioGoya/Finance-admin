import "i18next";
import type enUS from "./en-US.json";

// Typed translation keys: a missing key is a compile error.
declare module "i18next" {
  interface CustomTypeOptions {
    defaultNS: "translation";
    resources: { translation: typeof enUS };
  }
}
