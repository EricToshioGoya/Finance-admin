import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

// RNF-05: WCAG 2.1 AA (contrast, labels, roles) in both themes.
const WCAG = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"];

async function expectAccessible(page: Page) {
  const result = await new AxeBuilder({ page }).withTags(WCAG).analyze();
  expect(result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`)).toEqual([]);
}

for (const colorScheme of ["light", "dark"] as const) {
  test.describe(`rnf_05 WCAG 2.1 AA (${colorScheme})`, () => {
    test.use({ colorScheme });

    test(`rnf_05 public pages are accessible (${colorScheme})`, async ({ page }) => {
      for (const path of ["/login", "/sign-up", "/forgot-password", "/reset-password"]) {
        await page.goto(path);
        await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
        await expectAccessible(page);
      }
    });

    test(`rnf_05 error states and the app shell are accessible (${colorScheme})`, async ({ page }) => {
      await page.goto("/login");
      await page.getByLabel("E-mail").fill("nobody@example.com");
      await page.getByLabel("Password").fill("wrong-password-123");
      await page.getByRole("button", { name: "Log in" }).click();
      await expect(page.getByRole("alert")).toBeVisible();
      await expectAccessible(page);

      await page.goto("/sign-up");
      await page.getByLabel("E-mail").fill(`a11y+${Date.now()}@example.com`);
      await page.getByLabel("Password").fill("a-long-e2e-password-123");
      await page.getByRole("button", { name: "Create account" }).click();
      await expect(page.getByRole("heading", { name: "Welcome" })).toBeVisible();
      await expectAccessible(page);
    });
  });
}
