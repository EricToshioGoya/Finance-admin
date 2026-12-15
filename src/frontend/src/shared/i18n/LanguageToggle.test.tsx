import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import i18n from "../../i18n";
import { HomePage } from "../../pages/HomePage";
import { LanguageToggle } from "./LanguageToggle";

describe("Language toggle", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en-US");
  });

  it("rf_17_1 shows the Brazil and USA flags", () => {
    render(<LanguageToggle />);
    expect(screen.getByRole("button", { name: "Português (Brasil)" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "English (US)" })).toHaveAttribute("aria-pressed", "true");
  });

  it("rf_17_2 switches every text and the document language without reloading", async () => {
    render(
      <MemoryRouter>
        <LanguageToggle />
        <HomePage />
      </MemoryRouter>,
    );
    expect(screen.getByRole("heading", { name: "Welcome" })).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Português (Brasil)" }));

    expect(await screen.findByRole("heading", { name: "Bem-vindo" })).toBeInTheDocument();
    expect(document.documentElement.lang).toBe("pt-BR");
    expect(screen.getByRole("button", { name: "Português (Brasil)" })).toHaveAttribute("aria-pressed", "true");
  });
});
