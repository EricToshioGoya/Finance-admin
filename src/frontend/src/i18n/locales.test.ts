import { detectLocale } from "./locales";

describe("RF-17.4 initial language without a saved preference", () => {
  it("rf_17_4 uses pt-BR when the browser language is Portuguese", () => {
    expect(detectLocale(["pt-BR", "en-US"])).toBe("pt-BR");
    expect(detectLocale(["pt"])).toBe("pt-BR");
    expect(detectLocale(["pt-PT"])).toBe("pt-BR");
  });

  it("rf_17_4 uses en-US for any other browser language", () => {
    expect(detectLocale(["en-GB"])).toBe("en-US");
    expect(detectLocale(["es-ES", "pt-BR"])).toBe("en-US");
    expect(detectLocale([])).toBe("en-US");
  });
});
