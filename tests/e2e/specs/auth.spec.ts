import { expect, test } from "@playwright/test";

const password = "a-long-e2e-password-123";
const uniqueEmail = () => `e2e+${Date.now()}-${Math.floor(Math.random() * 1e6)}@example.com`;

// Testing strategy, critical flow 1 (S1). Default categories (RF-03.1) have no screen yet;
// they are covered by the backend integration test test_rf_03_1_sign_up_creates_default_categories.
test.describe("Flow 1: sign up, log out, log in", () => {
  test("rf_01_1 rf_01_6 rf_01_5 rf_01_3 in English", async ({ page }) => {
    const email = uniqueEmail();
    await page.goto("/");
    await expect(page).toHaveURL(/\/login$/);

    await page.getByRole("link", { name: "Create an account" }).click();
    await page.getByLabel("E-mail").fill(email);
    await page.getByLabel("Password").fill(password);
    await page.getByLabel("Base currency").selectOption("EUR");
    await page.getByRole("button", { name: "Create account" }).click();
    await expect(page.getByRole("heading", { name: "Welcome" })).toBeVisible();

    await page.getByRole("button", { name: "Log out" }).click();
    await expect(page).toHaveURL(/\/login$/);

    // After logout the old session no longer opens the app.
    await page.goto("/");
    await expect(page).toHaveURL(/\/login$/);

    await page.getByLabel("E-mail").fill(email);
    await page.getByLabel("Password").fill(password);
    await page.getByRole("button", { name: "Log in" }).click();
    await expect(page.getByRole("heading", { name: "Welcome" })).toBeVisible();
  });

  test("rf_01_2 rf_01_4 errors in Portuguese", async ({ browser }) => {
    const context = await browser.newContext({ locale: "pt-BR" });
    const page = await context.newPage();
    const email = uniqueEmail();

    await page.goto("/sign-up");
    await page.getByLabel("E-mail").fill(email);
    await page.getByLabel("Senha").fill(password);
    await page.getByRole("button", { name: "Criar conta" }).click();
    await expect(page.getByRole("heading", { name: "Bem-vindo" })).toBeVisible();
    await page.getByRole("button", { name: "Sair" }).click();

    // RF-01.2: the same e-mail cannot sign up again.
    await page.goto("/sign-up");
    await page.getByLabel("E-mail").fill(email);
    await page.getByLabel("Senha").fill(password);
    await page.getByRole("button", { name: "Criar conta" }).click();
    await expect(page.getByText("Este e-mail já está cadastrado.")).toBeVisible();

    // RF-01.4: one generic message for a wrong password.
    await page.goto("/login");
    await page.getByLabel("E-mail").fill(email);
    await page.getByLabel("Senha").fill("wrong-password-123");
    await page.getByRole("button", { name: "Entrar" }).click();
    await expect(page.getByRole("alert")).toHaveText("E-mail ou senha incorretos.");
    await context.close();
  });
});
