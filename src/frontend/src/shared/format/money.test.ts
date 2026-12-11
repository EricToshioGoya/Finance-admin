import { formatMoney } from "./money";

// Intl may use a narrow no-break space; normalize for readable assertions.
const norm = (s: string) => s.replace(/[\u00a0\u202f]/g, " ");

describe("Money formatting (ADR-0004, RF-17.2)", () => {
  it("formats with the locale conventions", () => {
    expect(norm(formatMoney({ amount: "1234.56", currency: "BRL" }, "pt-BR"))).toBe("R$ 1.234,56");
    expect(norm(formatMoney({ amount: "1234.56", currency: "USD" }, "en-US"))).toBe("$1,234.56");
  });

  it("formats decimal strings exactly, without floating-point loss", () => {
    expect(norm(formatMoney({ amount: "12345678901234567.89", currency: "USD" }, "en-US"))).toBe(
      "$12,345,678,901,234,567.89",
    );
  });
});
