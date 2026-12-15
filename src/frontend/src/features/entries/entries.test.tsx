import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import i18n from "../../i18n";
import { json, mockApi, problem, renderApp, session } from "../../test/render";
import type { Category } from "../categories/model";
import type { Entry } from "./model";

const categories: Category[] = [
  { id: "c-food", kind: "expense_category", name: "Food", position: 0, archived: false, icon: "utensils", color: "amber" },
  { id: "c-gym", kind: "expense_category", name: "Old gym", position: 1, archived: true, icon: "tag", color: "slate" },
  { id: "c-salary", kind: "income_source", name: "Salary", position: 0, archived: false, icon: "wallet", color: "green" },
];

const entry = (over: Partial<Entry> & Pick<Entry, "id" | "kind" | "categoryId">): Entry => ({
  amount: { amount: "10.00", currency: "USD" },
  date: "2026-12-10",
  description: null,
  scheduled: false,
  ...over,
});

const seed: Entry[] = [
  entry({ id: "x1", kind: "expense", categoryId: "c-food", date: "2026-12-03", description: "Lunch" }),
  entry({ id: "x2", kind: "expense", categoryId: "c-gym", date: "2026-12-09", description: "Gym", amount: { amount: "50.00", currency: "USD" } }),
  entry({ id: "x3", kind: "expense", categoryId: "c-food", date: "2026-12-20", description: "Dinner", scheduled: true }),
  entry({ id: "i1", kind: "income", categoryId: "c-salary", date: "2026-12-05", description: "December pay", amount: { amount: "3000.00", currency: "USD" } }),
];

/** In-memory fake of the entries API (contract of the S3 plan). */
function fakeApi(opts: { pageSize?: number; reject?: Record<string, string> } = {}) {
  let items = seed.map((e) => ({ ...e }));
  const handlers: Record<string, (r: Request) => Response | Promise<Response>> = {
    "GET /api/v1/auth/me": () => json(200, session),
    "GET /api/v1/categories": () => json(200, { items: categories }),
    "GET /api/v1/entries": (r) => {
      const q = new URL(r.url).searchParams;
      const kind = q.get("kind");
      const categoryId = q.get("categoryId");
      const of = items
        .filter((e) => e.kind === kind && (!categoryId || e.categoryId === categoryId))
        .sort((a, b) => b.date.localeCompare(a.date));
      const start = Number(q.get("cursor") ?? "0");
      const size = opts.pageSize ?? 50;
      const page = of.slice(start, start + size);
      const next = start + size < of.length ? String(start + size) : null;
      const total = of.length ? [{ kind, amount: { amount: "70.00", currency: "USD" } }] : [];
      return json(200, { items: page, nextCursor: next, totals: total, period: { from: "2026-12-01", to: "2026-12-31" } });
    },
    "POST /api/v1/entries": async (r) => {
      if (opts.reject) return problem(422, "request.invalid", opts.reject);
      const body = (await r.json()) as Omit<Entry, "id" | "scheduled">;
      // The API flags entries dated after its today (fixed here at 2026-12-15) as scheduled (RB-17).
      const scheduled = body.date > "2026-12-15";
      const created = { ...body, description: body.description ?? null, id: `n${String(items.length)}`, scheduled };
      items.push(created);
      return json(201, created);
    },
  };
  for (const e of seed) {
    handlers[`PATCH /api/v1/entries/${e.id}`] = async (r) => {
      const patch = (await r.json()) as Partial<Entry>;
      items = items.map((x) => (x.id === e.id ? { ...x, ...patch } : x));
      return json(200, items.find((x) => x.id === e.id));
    };
    handlers[`DELETE /api/v1/entries/${e.id}`] = () => {
      items = items.filter((x) => x.id !== e.id);
      return new Response(null, { status: 204 });
    };
  }
  return mockApi(handlers);
}

const rows = () => within(screen.getByRole("tabpanel")).getAllByRole("listitem");

async function openExpenses() {
  renderApp("/entries");
  await screen.findByText("Lunch");
}

async function openIncome() {
  renderApp("/entries");
  await screen.findByText("Lunch");
  await userEvent.click(screen.getByRole("tab", { name: "Income" }));
  await screen.findByText("December pay");
}

async function fill(amount: string, date: string, description: string) {
  const dialog = screen.getByRole("dialog");
  await userEvent.type(within(dialog).getByLabelText("Amount"), amount);
  const dateInput = within(dialog).getByLabelText("Date");
  await userEvent.clear(dateInput);
  await userEvent.type(dateInput, date);
  await userEvent.type(within(dialog).getByLabelText("Description"), description);
}

beforeEach(async () => {
  await i18n.changeLanguage("en-US");
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("Entries screen", () => {
  it("rf_06_5 lists the period's expenses newest first", async () => {
    const calls = fakeApi();
    await openExpenses();

    expect(rows().map((li) => within(li).getByText(/Lunch|Gym|Dinner/).textContent)).toEqual(["Dinner", "Gym", "Lunch"]);
    expect(screen.getByText(/\$70\.00/)).toBeInTheDocument();
    const list = calls.find((c) => c.key === "GET /api/v1/entries");
    const query = new URL(list?.request.url ?? "").searchParams;
    expect(query.get("kind")).toBe("expense");
    expect(query.get("from")).toMatch(/^\d{4}-\d{2}$/);
  });

  it("rf_05_5 lists the period's income in its own tab and loads more pages", async () => {
    fakeApi({ pageSize: 2 });
    renderApp("/entries");
    await screen.findByText("Dinner");
    expect(screen.queryByText("Lunch")).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Load more" }));
    expect(await screen.findByText("Lunch")).toBeInTheDocument();

    await userEvent.click(screen.getByRole("tab", { name: "Income" }));
    expect(await screen.findByText("December pay")).toBeInTheDocument();
    expect(screen.queryByText("Lunch")).not.toBeInTheDocument();
  });

  it("rf_06_6 shows a future expense as scheduled", async () => {
    fakeApi();
    await openExpenses();
    const dinner = rows().find((li) => li.textContent.includes("Dinner"));
    expect(dinner && within(dinner).getByText("Scheduled")).toBeInTheDocument();
    const lunch = rows().find((li) => li.textContent.includes("Lunch"));
    expect(lunch && within(lunch).queryByText("Scheduled")).toBeNull();
  });

  it("rf_05_6 shows a future income entry as scheduled", async () => {
    fakeApi();
    renderApp("/entries");
    await screen.findByText("Lunch");
    await userEvent.click(screen.getByRole("tab", { name: "Income" }));
    await userEvent.click(await screen.findByRole("button", { name: "New income" }));
    await fill("100", "2027-01-05", "Bonus");
    await userEvent.click(screen.getByRole("button", { name: "Save" }));
    await screen.findByText("Bonus");
    const bonus = rows().find((li) => li.textContent.includes("Bonus"));
    expect(bonus && within(bonus).getByText("Scheduled")).toBeInTheDocument();
    const pay = rows().find((li) => li.textContent.includes("December pay"));
    expect(pay && within(pay).queryByText("Scheduled")).toBeNull();
  });

  it("rf_06_1 creates an expense with amount, currency, date, category and description", async () => {
    const calls = fakeApi();
    await openExpenses();

    await userEvent.click(screen.getByRole("button", { name: "New expense" }));
    const dialog = screen.getByRole("dialog");
    expect(within(dialog).getByLabelText("Currency")).toHaveValue("USD");
    // RB-05: archived categories are not offered for new entries.
    expect(within(dialog).queryByRole("option", { name: /Old gym/ })).toBeNull();
    await fill("1,234.5", "2026-12-12", "Groceries");
    await userEvent.click(within(dialog).getByRole("button", { name: "Save" }));

    expect(await screen.findByText("Groceries")).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(calls.find((c) => c.key === "POST /api/v1/entries")?.body).toEqual({
      kind: "expense",
      amount: { amount: "1234.5", currency: "USD" },
      date: "2026-12-12",
      categoryId: "c-food",
      description: "Groceries",
    });
  });

  it("rf_05_1 creates an income entry in pt-BR with a comma decimal", async () => {
    const calls = fakeApi();
    await openIncome();
    await i18n.changeLanguage("pt-BR");

    await userEvent.click(screen.getByRole("button", { name: "Nova receita" }));
    const dialog = screen.getByRole("dialog");
    await userEvent.type(within(dialog).getByLabelText("Valor"), "2.500,75");
    await userEvent.click(within(dialog).getByRole("button", { name: "Salvar" }));

    await waitFor(() => {
      expect(calls.find((c) => c.key === "POST /api/v1/entries")?.body).toMatchObject({
        kind: "income",
        amount: { amount: "2500.75", currency: "USD" },
        categoryId: "c-salary",
        description: null,
      });
    });
  });

  it("rf_06_4 indicates the invalid field returned by the API", async () => {
    fakeApi({ reject: { categoryId: "categories.archived" } });
    await openExpenses();

    await userEvent.click(screen.getByRole("button", { name: "New expense" }));
    await fill("10", "2026-12-12", "x");
    await userEvent.click(screen.getByRole("button", { name: "Save" }));

    const category = await within(screen.getByRole("dialog")).findByRole("combobox", { name: "Category" });
    await waitFor(() => {
      expect(category).toHaveAttribute("aria-invalid", "true");
    });
  });

  it("rf_05_4 rejects an amount that is not a positive number before sending", async () => {
    const calls = fakeApi();
    await openIncome();

    await userEvent.click(screen.getByRole("button", { name: "New income" }));
    const dialog = screen.getByRole("dialog");
    await userEvent.type(within(dialog).getByLabelText("Amount"), "abc");
    await userEvent.click(within(dialog).getByRole("button", { name: "Save" }));

    expect(within(dialog).getByLabelText("Amount")).toHaveAttribute("aria-invalid", "true");
    expect(calls.some((c) => c.key === "POST /api/v1/entries")).toBe(false);
  });

  it("rf_06_2 edits an expense and keeps its archived category selectable", async () => {
    const calls = fakeApi();
    await openExpenses();

    await userEvent.click(screen.getByRole("button", { name: "Edit Gym" }));
    const dialog = screen.getByRole("dialog");
    expect(within(dialog).getByRole("combobox", { name: "Category" })).toHaveValue("c-gym");
    const amount = within(dialog).getByLabelText("Amount");
    expect(amount).toHaveValue("50.00");
    await userEvent.clear(amount);
    await userEvent.type(amount, "55");
    await userEvent.click(within(dialog).getByRole("button", { name: "Save" }));

    await waitFor(() => {
      expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    });
    expect(calls.find((c) => c.key === "PATCH /api/v1/entries/x2")?.body).toMatchObject({
      amount: { amount: "55", currency: "USD" },
      categoryId: "c-gym",
    });
  });

  it("rf_05_2 edits an income entry and clears its description", async () => {
    const calls = fakeApi();
    await openIncome();

    await userEvent.click(screen.getByRole("button", { name: "Edit December pay" }));
    await userEvent.clear(within(screen.getByRole("dialog")).getByLabelText("Description"));
    await userEvent.click(screen.getByRole("button", { name: "Save" }));

    await waitFor(() => {
      expect(calls.find((c) => c.key === "PATCH /api/v1/entries/i1")?.body).toMatchObject({ description: null });
    });
  });

  it("rf_06_3 deletes an expense after confirmation", async () => {
    const calls = fakeApi();
    await openExpenses();

    await userEvent.click(screen.getByRole("button", { name: "Delete Lunch" }));
    await userEvent.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Delete" }));

    await waitFor(() => {
      expect(screen.queryByText("Lunch")).not.toBeInTheDocument();
    });
    expect(calls.some((c) => c.key === "DELETE /api/v1/entries/x1")).toBe(true);
  });

  it("rf_05_3 deletes an income entry after confirmation and keeps it on cancel", async () => {
    const calls = fakeApi();
    await openIncome();

    await userEvent.click(screen.getByRole("button", { name: "Delete December pay" }));
    await userEvent.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Cancel" }));
    expect(calls.some((c) => c.key === "DELETE /api/v1/entries/i1")).toBe(false);

    await userEvent.click(screen.getByRole("button", { name: "Delete December pay" }));
    await userEvent.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Delete" }));
    await waitFor(() => {
      expect(screen.queryByText("December pay")).not.toBeInTheDocument();
    });
  });
});
