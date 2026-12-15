import { amountForInput, parseAmount } from "./amount";

describe("amount input", () => {
  it("parses en-US and pt-BR amounts into decimal strings", () => {
    expect(parseAmount("1,234.50", "en-US")).toBe("1234.50");
    expect(parseAmount("1.234,50", "pt-BR")).toBe("1234.50");
    expect(parseAmount(" 12 ", "pt-BR")).toBe("12");
  });

  it("returns null for text that is not an amount", () => {
    expect(parseAmount("", "en-US")).toBeNull();
    expect(parseAmount("abc", "en-US")).toBeNull();
    expect(parseAmount("-5", "en-US")).toBeNull();
    expect(parseAmount("1.2.3", "en-US")).toBeNull();
  });

  it("shows a stored amount with the locale's decimal separator", () => {
    expect(amountForInput("10.50", "pt-BR")).toBe("10,50");
    expect(amountForInput("10.50", "en-US")).toBe("10.50");
  });
});
