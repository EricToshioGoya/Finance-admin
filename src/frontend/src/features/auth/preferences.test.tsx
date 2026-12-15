import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import i18n from "../../i18n";
import { setTheme } from "../../shared/theme/theme";
import { json, mockApi, renderApp, session } from "../../test/render";

const PATCH = "PATCH /api/v1/auth/me/preferences";

type User = Omit<typeof session.user, "theme"> & { theme: "light" | "dark" | null };

function withUser(user: Partial<User>) {
  return { ...session, user: { ...session.user, ...user } };
}

/** Answers the PATCH like the API: the session with the changed preferences. */
function savesPreferences() {
  return async (request: Request) => {
    const body = (await request.json()) as Partial<User>;
    return json(200, withUser(body));
  };
}

beforeEach(async () => {
  await i18n.changeLanguage("en-US");
  setTheme("light");
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("Saved language (RF-17.3)", () => {
  it("rf_17_3 saves the selected language as the user's preference", async () => {
    const calls = mockApi({ "GET /api/v1/auth/me": () => json(200, session), [PATCH]: savesPreferences() });
    renderApp("/");

    await userEvent.click(await screen.findByRole("button", { name: "Português (Brasil)" }));

    expect(await screen.findByRole("heading", { name: "Bem-vindo" })).toBeInTheDocument();
    const call = calls.find((c) => c.key === PATCH);
    expect(call?.body).toEqual({ language: "pt-BR" });
    expect(call?.request.headers.get("X-CSRF-Token")).toBe("csrf-123");
  });

  it("rf_17_3 applies the saved language when the session starts", async () => {
    mockApi({ "GET /api/v1/auth/me": () => json(200, withUser({ language: "pt-BR" })) });
    renderApp("/");

    expect(await screen.findByRole("heading", { name: "Bem-vindo" })).toBeInTheDocument();
    expect(document.documentElement.lang).toBe("pt-BR");
  });
});

describe("Saved theme (RF-19.2)", () => {
  it("rf_19_2 applies the theme immediately and saves it as the user's preference", async () => {
    const calls = mockApi({ "GET /api/v1/auth/me": () => json(200, session), [PATCH]: savesPreferences() });
    renderApp("/");

    await userEvent.click(await screen.findByRole("button", { name: "Switch to dark theme" }));

    expect(document.documentElement.dataset.theme).toBe("dark");
    await waitFor(() => { expect(calls.find((c) => c.key === PATCH)?.body).toEqual({ theme: "dark" }); });
    expect(screen.getByRole("button", { name: "Switch to light theme" })).toBeInTheDocument();
  });

  it("rf_19_2 applies the saved theme when the session starts", async () => {
    mockApi({ "GET /api/v1/auth/me": () => json(200, withUser({ theme: "dark" })) });
    renderApp("/");

    expect(await screen.findByRole("button", { name: "Switch to light theme" })).toBeInTheDocument();
    expect(document.documentElement.dataset.theme).toBe("dark");
  });

  it("rf_19_3 keeps the browser theme while the user has no saved theme", async () => {
    mockApi({ "GET /api/v1/auth/me": () => json(200, session) });
    renderApp("/");

    expect(await screen.findByRole("button", { name: "Switch to dark theme" })).toBeInTheDocument();
    expect(document.documentElement.dataset.theme).toBe("light");
  });
});

describe("Visitor (no session)", () => {
  it("rf_17_3 rf_19_2 toggles on public pages are not saved on the server", async () => {
    const calls = mockApi({
      "GET /api/v1/auth/me": () => json(401, { type: "about:blank", status: 401, code: "identity.not_authenticated" }, "application/problem+json"),
    });
    renderApp("/login");

    await userEvent.click(await screen.findByRole("button", { name: "Switch to dark theme" }));
    await userEvent.click(screen.getByRole("button", { name: "Português (Brasil)" }));

    expect(document.documentElement.dataset.theme).toBe("dark");
    expect(calls.some((c) => c.key === PATCH)).toBe(false);
  });
});
