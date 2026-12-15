import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

const password = "a-long-e2e-password-123";
const uniqueEmail = () => `cat+${Date.now()}-${Math.floor(Math.random() * 1e6)}@example.com`;

async function signUp(page: Page) {
  await page.goto("/sign-up");
  await page.getByLabel("E-mail").fill(uniqueEmail());
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("heading", { name: "Welcome" })).toBeVisible();
}

const rowNames = (page: Page) => page.getByRole("tabpanel").getByRole("listitem").allTextContents();

// Testing strategy flow 1, completed by S2: sign-up creates the default categories (RF-03.1).
test("rf_03_1 sign-up creates the default categories of every kind", async ({ page }) => {
  await signUp(page);
  await page.getByRole("navigation", { name: "Main" }).getByRole("link", { name: "Categories" }).click();
  await expect(page.getByRole("heading", { name: "Categories" })).toBeVisible();

  await expect.poll(() => rowNames(page)).toEqual([
    "Income tax", "Housing", "Food", "Transportation", "Health", "Education", "Leisure", "Interest", "Other expenses",
  ]);
  await page.getByRole("tab", { name: "Income sources" }).click();
  await expect.poll(() => rowNames(page)).toEqual(["Salary", "Rental income", "Dividends", "Other income"]);
  await page.getByRole("tab", { name: "Investments" }).click();
  await expect.poll(async () => (await rowNames(page)).length).toBe(7);
  await page.getByRole("tab", { name: "Liabilities" }).click();
  await expect.poll(async () => (await rowNames(page)).length).toBe(4);
});

test("rf_02_1 rf_02_2 rf_02_3 rf_02_6 rf_04_1 manage categories against the real API", async ({ page }) => {
  await signUp(page);
  await page.goto("/categories");
  await expect(page.getByText("Food")).toBeVisible();

  // RF-02.1, RF-02.7: create with icon and color.
  await page.getByRole("button", { name: "New category" }).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByLabel("Name").fill("Pets");
  await dialog.getByRole("radio", { name: "Gift" }).click();
  await dialog.getByRole("radio", { name: "Pink" }).click();
  await dialog.getByRole("button", { name: "Save" }).click();
  await expect(dialog).toBeHidden();
  await expect.poll(async () => (await rowNames(page)).at(-1)).toBe("Pets");

  // RB-04: the same name in the kind is refused next to the field.
  await page.getByRole("button", { name: "New category" }).click();
  await dialog.getByLabel("Name").fill("pets");
  await dialog.getByRole("button", { name: "Save" }).click();
  await expect(dialog.getByText("A category with this name already exists here.")).toBeVisible();
  await dialog.getByRole("button", { name: "Cancel" }).click();

  // RF-02.2: rename.
  await page.getByRole("button", { name: "Edit Pets" }).click();
  await dialog.getByLabel("Name").fill("Pet care");
  await dialog.getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("tabpanel").getByText("Pet care", { exact: true })).toBeVisible();

  // RF-02.6: reorder; the new order survives a reload.
  await page.getByRole("button", { name: "Move Income tax down" }).click();
  await expect.poll(async () => (await rowNames(page)).slice(0, 2)).toEqual(["Housing", "Income tax"]);
  await page.reload();
  await expect.poll(async () => (await rowNames(page)).slice(0, 2)).toEqual(["Housing", "Income tax"]);

  // RF-02.3: archive moves it to the archived section.
  await page.getByRole("button", { name: "Archive Leisure" }).click();
  await expect(page.getByRole("button", { name: "Restore Leisure" })).toBeVisible();

  // RF-04.1: delete without records.
  await page.getByRole("button", { name: "Delete Pet care" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Delete" }).click();
  await expect(page.getByRole("dialog")).toBeHidden();
  await expect(page.getByRole("tabpanel").getByText("Pet care", { exact: true })).toBeHidden();

  // RNF-05: the screen with data meets WCAG 2.1 AA.
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  expect(result.violations.map((v) => v.id)).toEqual([]);
});
