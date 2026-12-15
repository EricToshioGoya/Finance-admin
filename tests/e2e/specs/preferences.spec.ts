import { expect, test } from "@playwright/test";

const password = "a-long-e2e-password-123";
const uniqueEmail = () => `e2e+${Date.now()}-${Math.floor(Math.random() * 1e6)}@example.com`;

// Spec S11/S12: language and theme are saved as preferences of the user, so they follow the
// user to another browser (a fresh context has no local storage).
test("rf_17_3 rf_19_2 language and theme follow the user to another browser", async ({ browser }) => {
  const email = uniqueEmail();
  const first = await browser.newContext({ locale: "en-US", colorScheme: "light" });
  const page = await first.newPage();

  await page.goto("/sign-up");
  await page.getByLabel("E-mail").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("heading", { name: "Welcome" })).toBeVisible();

  const saved = (body: string) =>
    page.waitForResponse((r) => r.url().endsWith("/api/v1/auth/me/preferences") && r.request().postData() === body && r.ok());
  await Promise.all([saved('{"theme":"dark"}'), page.getByRole("button", { name: "Switch to dark theme" }).click()]);
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await Promise.all([saved('{"language":"pt-BR"}'), page.getByRole("button", { name: "Português (Brasil)" }).click()]);
  await expect(page.getByRole("heading", { name: "Bem-vindo" })).toBeVisible();
  await first.close();

  const second = await browser.newContext({ locale: "en-US", colorScheme: "light" });
  const other = await second.newPage();
  await other.goto("/login");
  await expect(other.locator("html")).toHaveAttribute("data-theme", "light"); // visitor: system theme
  await other.getByLabel("E-mail").fill(email);
  await other.getByLabel("Password").fill(password);
  await other.getByRole("button", { name: "Log in" }).click();

  await expect(other.getByRole("heading", { name: "Bem-vindo" })).toBeVisible();
  await expect(other.locator("html")).toHaveAttribute("lang", "pt-BR");
  await expect(other.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(other.getByRole("button", { name: "Mudar para o tema claro" })).toBeVisible();
  await second.close();
});
