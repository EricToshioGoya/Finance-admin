import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import i18n from "../../i18n";
import { ThemeToggle } from "./ThemeToggle";

describe("Theme toggle", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en-US");
    delete document.documentElement.dataset.theme;
  });

  it("rf_19_1 switches between light and dark immediately", async () => {
    render(<ThemeToggle />);

    await userEvent.click(screen.getByRole("button", { name: "Switch to dark theme" }));
    expect(document.documentElement.dataset.theme).toBe("dark");

    await userEvent.click(screen.getByRole("button", { name: "Switch to light theme" }));
    expect(document.documentElement.dataset.theme).toBe("light");
  });
});
