import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

const password = "a-long-e2e-password-123";
const uniqueEmail = () => `entry+${Date.now()}-${Math.floor(Math.random() * 1e6)}@example.com`;

async function signUp(page: Page) {
  await page.goto("/sign-up");
  await page.getByLabel("E-mail").fill(uniqueEmail());
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("heading", { name: "Welcome" })).toBeVisible();
}

/** YYYY-MM-DD of today shifted by `days`, in the browser's local calendar. */
const isoDay = (days: number) => {
  const d = new Date();
  d.setDate(d.getDate() + days);
  return `${String(d.getFullYear())}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

const list = (page: Page) => page.getByRole("tabpanel").getByRole("listitem");

// Testing strategy flow 2 (S3): register, edit and delete entries against the real API.
test("rf_06_1 rf_06_2 rf_06_3 rf_06_5 rf_05_1 rf_05_6 manage entries against the real API", async ({ page }) => {
  await signUp(page);
  await page.getByRole("navigation", { name: "Main" }).getByRole("link", { name: "Entries" }).click();
  await expect(page.getByRole("heading", { name: "Entries" })).toBeVisible();
  await expect(page.getByText("No entries in this period.")).toBeVisible();

  // RF-06.1: an expense with amount, currency, date, category and description.
  const dialog = page.getByRole("dialog");
  await page.getByRole("button", { name: "New expense" }).click();
  await dialog.getByLabel("Amount").fill("42.50");
  await dialog.getByLabel("Date").fill(isoDay(0));
  await dialog.getByRole("combobox", { name: "Category" }).selectOption({ label: "Food" });
  await dialog.getByLabel("Description").fill("Groceries");
  await dialog.getByRole("button", { name: "Save" }).click();
  await expect(dialog).toBeHidden();
  await expect(list(page)).toHaveCount(1);
  await expect(list(page).first()).toContainText("Groceries");

  // RF-06.4: an invalid amount is indicated next to the field and nothing is saved.
  await page.getByRole("button", { name: "New expense" }).click();
  await dialog.getByLabel("Amount").fill("1.234");
  await dialog.getByRole("button", { name: "Save" }).click();
  await expect(dialog.getByLabel("Amount")).toHaveAttribute("aria-invalid", "true");
  await dialog.getByRole("button", { name: "Cancel" }).click();
  await expect(list(page)).toHaveCount(1);

  // RF-06.2: edit the amount; RF-06.5: the list and the total follow the API.
  await page.getByRole("button", { name: "Edit Groceries" }).click();
  await dialog.getByLabel("Amount").fill("40");
  await dialog.getByRole("button", { name: "Save" }).click();
  await expect(dialog).toBeHidden();
  await expect(list(page).first()).toContainText("$40.00");

  // RF-06.6 via income (RF-05.1, RF-05.6): a future-dated entry is accepted and shown as scheduled.
  await page.getByRole("tab", { name: "Income" }).click();
  await page.getByRole("button", { name: "New income" }).click();
  await dialog.getByLabel("Amount").fill("3000");
  await dialog.getByLabel("Date").fill(isoDay(1));
  await dialog.getByLabel("Description").fill("Bonus");
  await dialog.getByRole("button", { name: "Save" }).click();
  await expect(dialog).toBeHidden();
  await page.getByRole("textbox", { name: "To", exact: true }).fill(isoDay(1).slice(0, 7));
  await expect(list(page).filter({ hasText: "Bonus" })).toContainText("Scheduled");

  // RNF-05: the screen with data meets WCAG 2.1 AA.
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  expect(result.violations.map((v) => v.id)).toEqual([]);

  // RF-06.3: delete the expense after confirmation.
  await page.getByRole("tab", { name: "Expenses" }).click();
  await page.getByRole("button", { name: "Delete Groceries" }).click();
  await dialog.getByRole("button", { name: "Delete" }).click();
  await expect(dialog).toBeHidden();
  await expect(page.getByText("No entries in this period.")).toBeVisible();
});
