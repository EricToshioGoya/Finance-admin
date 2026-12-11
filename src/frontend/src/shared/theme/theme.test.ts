import { resolveTheme } from "./theme";

describe("RF-19.3 initial theme", () => {
  it("rf_19_3 follows the operating system preference without a saved choice", () => {
    expect(resolveTheme(null, true)).toBe("dark");
    expect(resolveTheme(null, false)).toBe("light");
  });

  it("rf_19_3 a saved choice wins over the system preference", () => {
    expect(resolveTheme("light", true)).toBe("light");
    expect(resolveTheme("dark", false)).toBe("dark");
  });

  it("rf_19_3 ignores invalid stored values", () => {
    expect(resolveTheme("purple", true)).toBe("dark");
  });
});
