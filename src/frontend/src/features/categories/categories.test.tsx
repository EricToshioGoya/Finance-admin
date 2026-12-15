import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import i18n from "../../i18n";
import { json, mockApi, problem, renderApp, session } from "../../test/render";
import type { Category } from "./model";

const base: Category[] = [
  { id: "e1", kind: "expense_category", name: "Food", position: 0, archived: false, icon: "utensils", color: "amber" },
  { id: "e2", kind: "expense_category", name: "Housing", position: 1, archived: false, icon: "home", color: "orange" },
  { id: "e3", kind: "expense_category", name: "Old gym", position: 2, archived: true, icon: "tag", color: "slate" },
  { id: "i1", kind: "income_source", name: "Salary", position: 0, archived: false, icon: "wallet", color: "green" },
];

/** In-memory fake of the categories API (contract of the S2 plan). */
function fakeApi(opts: { inUse?: string[]; language?: "pt-BR" | "en-US" } = {}) {
  let items = base.map((c) => ({ ...c }));
  const me = { ...session, user: { ...session.user, language: opts.language ?? session.user.language } };
  const handlers = {
    "GET /api/v1/auth/me": () => json(200, me),
    "GET /api/v1/categories": () => json(200, { items }),
    "POST /api/v1/categories": async (r: Request) => {
      const body = (await r.json()) as Pick<Category, "name" | "kind" | "icon" | "color">;
      if (items.some((c) => c.kind === body.kind && c.name.toLowerCase() === body.name.toLowerCase()))
        return problem(409, "categories.name_taken", { name: "categories.name_taken" });
      const created = { ...body, id: `n${String(items.length)}`, position: items.length, archived: false };
      items.push(created);
      return json(201, created);
    },
  } as Record<string, (r: Request) => Response | Promise<Response>>;
  for (const c of base) {
    handlers[`PATCH /api/v1/categories/${c.id}`] = async (r) => {
      const patch = (await r.json()) as Partial<Category>;
      items = items.map((x) => (x.id === c.id ? { ...x, ...patch } : x));
      return json(200, items.find((x) => x.id === c.id));
    };
    handlers[`DELETE /api/v1/categories/${c.id}`] = () => {
      if (opts.inUse?.includes(c.id)) return problem(409, "categories.in_use");
      items = items.filter((x) => x.id !== c.id);
      return new Response(null, { status: 204 });
    };
    handlers[`POST /api/v1/categories/${c.id}/move-records`] = () => json(200, { moved: 3 });
  }
  handlers["PUT /api/v1/categories/order"] = async (r) => {
    const body = (await r.json()) as { ids: string[] };
    items = items.map((x) => ({ ...x, position: body.ids.includes(x.id) ? body.ids.indexOf(x.id) : x.position }));
    return json(200, { items });
  };
  return mockApi(handlers);
}

const rows = () => screen.getAllByRole("listitem").map((li) => li.textContent);

beforeEach(async () => {
  await i18n.changeLanguage("en-US");
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("Categories screen", () => {
  it("rf_02_5 groups by kind in the user's order and indicates archived ones", async () => {
    fakeApi();
    renderApp("/categories");

    expect(await screen.findByText("Food")).toBeInTheDocument();
    expect(rows().slice(0, 2)).toEqual(["Food", "Housing"]);
    const archived = screen.getByRole("heading", { name: "Archived" });
    expect(archived).toBeInTheDocument();
    expect(screen.getByText("Old gym")).toBeInTheDocument();
    expect(screen.queryByText("Salary")).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole("tab", { name: "Income sources" }));
    expect(await screen.findByText("Salary")).toBeInTheDocument();
    expect(screen.queryByText("Food")).not.toBeInTheDocument();
  });

  it("rf_02_1 rf_02_7 creates a category with name, icon and color", async () => {
    const calls = fakeApi();
    renderApp("/categories");
    await screen.findByText("Food");

    await userEvent.click(screen.getByRole("button", { name: "New category" }));
    const dialog = await screen.findByRole("dialog");
    await userEvent.type(within(dialog).getByLabelText("Name"), "  Pets ");
    await userEvent.click(within(dialog).getByRole("radio", { name: "Gift" }));
    await userEvent.click(within(dialog).getByRole("radio", { name: "Pink" }));
    await userEvent.click(within(dialog).getByRole("button", { name: "Save" }));

    await waitFor(() => { expect(screen.queryByRole("dialog")).not.toBeInTheDocument(); });
    expect(calls.find((c) => c.key === "POST /api/v1/categories")?.body).toEqual({
      name: "Pets",
      icon: "gift",
      color: "pink",
      kind: "expense_category",
    });
    expect(await screen.findByText("Pets")).toBeInTheDocument();
  });

  it("rb_04 a name already used in the kind is shown next to the field", async () => {
    fakeApi();
    renderApp("/categories");
    await screen.findByText("Food");

    await userEvent.click(screen.getByRole("button", { name: "New category" }));
    const dialog = await screen.findByRole("dialog");
    await userEvent.type(within(dialog).getByLabelText("Name"), "food");
    await userEvent.click(within(dialog).getByRole("button", { name: "Save" }));

    expect(await within(dialog).findByText("A category with this name already exists here.")).toBeInTheDocument();
    expect(within(dialog).getByLabelText("Name")).toHaveAttribute("aria-invalid", "true");
  });

  it("rf_02_2 renames a category", async () => {
    const calls = fakeApi();
    renderApp("/categories");
    await userEvent.click(await screen.findByRole("button", { name: "Edit Food" }));
    const dialog = await screen.findByRole("dialog");
    const name = within(dialog).getByLabelText("Name");
    await userEvent.clear(name);
    await userEvent.type(name, "Groceries");
    await userEvent.click(within(dialog).getByRole("button", { name: "Save" }));

    expect(await screen.findByText("Groceries")).toBeInTheDocument();
    expect(calls.find((c) => c.key === "PATCH /api/v1/categories/e1")?.body).toEqual({
      name: "Groceries",
      icon: "utensils",
      color: "amber",
    });
  });

  it("rf_02_3 rf_02_4 archives and restores a category", async () => {
    const calls = fakeApi();
    renderApp("/categories");
    await userEvent.click(await screen.findByRole("button", { name: "Archive Housing" }));
    expect(await screen.findByRole("button", { name: "Restore Housing" })).toBeInTheDocument();
    expect(calls.find((c) => c.key === "PATCH /api/v1/categories/e2")?.body).toEqual({ archived: true });

    await userEvent.click(screen.getByRole("button", { name: "Restore Housing" }));
    expect(await screen.findByRole("button", { name: "Archive Housing" })).toBeInTheDocument();
  });

  it("rf_02_6 reorders with every category of the kind, archived ones kept in place", async () => {
    const calls = fakeApi();
    renderApp("/categories");
    await userEvent.click(await screen.findByRole("button", { name: "Move Food down" }));

    await waitFor(() => { expect(rows().slice(0, 2)).toEqual(["Housing", "Food"]); });
    expect(calls.find((c) => c.key === "PUT /api/v1/categories/order")?.body).toEqual({
      kind: "expense_category",
      ids: ["e2", "e1", "e3"],
    });
    expect(screen.getByRole("button", { name: "Move Housing up" })).toBeDisabled();
  });

  it("rf_04_1 deletes a category without records after confirmation", async () => {
    fakeApi();
    renderApp("/categories");
    await userEvent.click(await screen.findByRole("button", { name: "Delete Housing" }));
    const dialog = await screen.findByRole("dialog", { name: "Delete “Housing”?" });
    await userEvent.click(within(dialog).getByRole("button", { name: "Delete" }));

    await waitFor(() => { expect(screen.queryByText("Housing")).not.toBeInTheDocument(); });
  });

  it("rf_04_2 rf_04_3 a category with records offers archive or moving its records", async () => {
    const calls = fakeApi({ inUse: ["e1"] });
    renderApp("/categories");
    await userEvent.click(await screen.findByRole("button", { name: "Delete Food" }));
    await userEvent.click(within(await screen.findByRole("dialog")).getByRole("button", { name: "Delete" }));

    const dialog = await screen.findByRole("dialog", { name: "“Food” has records" });
    expect(within(dialog).getByRole("button", { name: "Archive instead" })).toBeInTheDocument();
    const target = within(dialog).getByLabelText("Move records to");
    expect(within(target).getAllByRole("option").map((o) => o.textContent)).toEqual(["Housing"]);

    await userEvent.click(within(dialog).getByRole("button", { name: "Move records" }));
    expect(await screen.findByRole("status")).toHaveTextContent("3 records moved.");
    expect(calls.find((c) => c.key === "POST /api/v1/categories/e1/move-records")?.body).toEqual({ targetId: "e2" });
  });

  it("rf_04_2 archive instead hides the category from active ones", async () => {
    fakeApi({ inUse: ["e1"] });
    renderApp("/categories");
    await userEvent.click(await screen.findByRole("button", { name: "Delete Food" }));
    await userEvent.click(within(await screen.findByRole("dialog")).getByRole("button", { name: "Delete" }));
    await userEvent.click(await screen.findByRole("button", { name: "Archive instead" }));

    expect(await screen.findByRole("button", { name: "Restore Food" })).toBeInTheDocument();
  });

  it("rf_03_2 default categories are renamed, archived and deleted like any other", async () => {
    // "Food" and "Housing" are default categories created at sign-up (RF-03.1).
    fakeApi();
    renderApp("/categories");
    expect(await screen.findByRole("button", { name: "Edit Food" })).toBeEnabled();
    expect(screen.getByRole("button", { name: "Archive Food" })).toBeEnabled();
    expect(screen.getByRole("button", { name: "Delete Food" })).toBeEnabled();
  });

  it("rf_02_1 shows the categories screen in Portuguese", async () => {
    fakeApi({ language: "pt-BR" }); // the saved preference of the user (RF-17.3)
    renderApp("/categories");
    expect(await screen.findByRole("heading", { name: "Categorias" })).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "Gastos" })).toHaveAttribute("aria-selected", "true");
  });
});
