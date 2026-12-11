import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import i18n from "../../i18n";
import { json, mockApi, problem, renderApp, session } from "../../test/render";

const noSession = { "GET /api/v1/auth/me": () => problem(401, "identity.not_authenticated") };

beforeEach(async () => {
  await i18n.changeLanguage("en-US");
});

afterEach(() => {
  vi.unstubAllGlobals();
});

async function fill(label: RegExp | string, value: string) {
  await userEvent.type(await screen.findByLabelText(label), value);
}

describe("Sign-up", () => {
  it("rf_01_1 rf_01_6 sends e-mail, password, base currency and language, then opens the app", async () => {
    const calls = mockApi({ ...noSession, "POST /api/v1/auth/sign-up": () => json(201, session) });
    const router = renderApp("/sign-up");

    await fill("E-mail", "ana@example.com");
    await fill("Password", "a-long-password-123");
    await userEvent.selectOptions(screen.getByLabelText("Base currency"), "EUR");
    await userEvent.click(screen.getByRole("button", { name: "Create account" }));

    await waitFor(() => { expect(router.state.location.pathname).toBe("/"); });
    expect(calls.find((c) => c.key === "POST /api/v1/auth/sign-up")?.body).toEqual({
      email: "ana@example.com",
      password: "a-long-password-123",
      baseCurrency: "EUR",
      language: "en-US",
    });
    expect(await screen.findByRole("heading", { name: "Welcome" })).toBeInTheDocument();
  });

  it("rf_01_2 shows a registered e-mail next to the e-mail field", async () => {
    mockApi({
      ...noSession,
      "POST /api/v1/auth/sign-up": () => problem(409, "identity.email_taken", { email: "identity.email_taken" }),
    });
    renderApp("/sign-up");

    await fill("E-mail", "ana@example.com");
    await fill("Password", "a-long-password-123");
    await userEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(await screen.findByText("This e-mail is already registered.")).toBeInTheDocument();
    expect(screen.getByLabelText("E-mail")).toHaveAttribute("aria-invalid", "true");
  });

  it("rnf_03 shows the password policy error next to the password field", async () => {
    mockApi({
      ...noSession,
      "POST /api/v1/auth/sign-up": () =>
        problem(422, "identity.password_too_short", { password: "identity.password_too_short" }),
    });
    renderApp("/sign-up");

    await fill("E-mail", "ana@example.com");
    await fill("Password", "short");
    await userEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(await screen.findByText("Use at least 12 characters.")).toBeInTheDocument();
  });
});

describe("Login and logout", () => {
  it("rf_01_3 correct credentials open the app", async () => {
    mockApi({ ...noSession, "POST /api/v1/auth/login": () => json(200, session) });
    const router = renderApp("/login");

    await fill("E-mail", "ana@example.com");
    await fill("Password", "a-long-password-123");
    await userEvent.click(screen.getByRole("button", { name: "Log in" }));

    await waitFor(() => { expect(router.state.location.pathname).toBe("/"); });
  });

  it("rf_01_4 invalid credentials get one generic message", async () => {
    mockApi({ ...noSession, "POST /api/v1/auth/login": () => problem(401, "identity.invalid_credentials") });
    renderApp("/login");

    await fill("E-mail", "nobody@example.com");
    await fill("Password", "whatever-password");
    await userEvent.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("E-mail or password is incorrect.");
  });

  it("rnf_03 a blocked login explains the 15-minute wait", async () => {
    mockApi({ ...noSession, "POST /api/v1/auth/login": () => problem(429, "identity.login_blocked") });
    renderApp("/login");

    await fill("E-mail", "ana@example.com");
    await fill("Password", "whatever-password");
    await userEvent.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Too many attempts. Try again in 15 minutes.");
  });

  it("rf_01_5 logout ends the session, sends the CSRF token and returns to login", async () => {
    const calls = mockApi({
      "GET /api/v1/auth/me": () => json(200, session),
      "POST /api/v1/auth/logout": () => new Response(null, { status: 204 }),
    });
    const router = renderApp("/");

    await userEvent.click(await screen.findByRole("button", { name: "Log out" }));

    await waitFor(() => { expect(router.state.location.pathname).toBe("/login"); });
    const logout = calls.find((c) => c.key === "POST /api/v1/auth/logout");
    expect(logout?.request.headers.get("X-CSRF-Token")).toBe("csrf-123");
    expect(await screen.findByRole("heading", { name: "Log in" })).toBeInTheDocument();
  });

  it("rf_01_5 without a session the app redirects to login", async () => {
    mockApi(noSession);
    const router = renderApp("/");
    await waitFor(() => { expect(router.state.location.pathname).toBe("/login"); });
  });
});

describe("Password recovery", () => {
  it("rf_20_1 shows the same confirmation for any e-mail", async () => {
    mockApi({ "POST /api/v1/auth/password-reset": () => json(202, { status: "accepted" }) });
    renderApp("/forgot-password");

    await fill("E-mail", "unknown@example.com");
    await userEvent.click(screen.getByRole("button", { name: "Send link" }));

    expect(await screen.findByRole("status")).toHaveTextContent("If this e-mail is registered, a link was sent.");
  });

  it("rf_20_2 a valid link saves the new password and opens the app", async () => {
    const calls = mockApi({ ...noSession, "POST /api/v1/auth/password-reset/confirm": () => json(200, session) });
    const router = renderApp("/reset-password?token=tok-1");

    await fill("New password", "another-long-password");
    await userEvent.click(screen.getByRole("button", { name: "Save password" }));

    await waitFor(() => { expect(router.state.location.pathname).toBe("/"); });
    expect(calls.find((c) => c.key === "POST /api/v1/auth/password-reset/confirm")?.body).toEqual({
      token: "tok-1",
      newPassword: "another-long-password",
    });
  });

  it("rf_20_3 an expired or used link offers a new request", async () => {
    mockApi({ "POST /api/v1/auth/password-reset/confirm": () => problem(410, "identity.reset_link_invalid") });
    renderApp("/reset-password?token=old");

    await fill("New password", "another-long-password");
    await userEvent.click(screen.getByRole("button", { name: "Save password" }));

    expect(await screen.findByRole("heading", { name: "This link is no longer valid" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Request a new link" })).toHaveAttribute("href", "/forgot-password");
  });

  it("rf_20_3 a link without a token is treated as invalid", () => {
    mockApi({});
    renderApp("/reset-password");
    expect(screen.getByRole("heading", { name: "This link is no longer valid" })).toBeInTheDocument();
  });
});
