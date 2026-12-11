# Plan: S1 — Authentication and workspace

- **Spec:** `.specify/specs/s1-auth-workspace.md`
- **Status:** Implemented

## Approach

The slice implements the `identity` module of [03-architecture.md](../../docs/03-architecture.md)
and the foundations every later slice reuses.

| Layer | Content |
|-------|---------|
| `identity/domain` | `User`, `Workspace`, `Email`, `PasswordPolicy`, `Session`, `PasswordResetToken`, `LoginThrottle`; ports `UserRepository`, `WorkspaceRepository`, `SessionRepository`, `PasswordResetTokenRepository`, `LoginFailureRepository`, `PasswordHasher`, `TokenGenerator`, `Mailer`; typed errors `identity.*` |
| `identity/application` | Use cases `SignUp`, `LogIn`, `LogOut`, `GetCurrentUser`, `RequestPasswordReset`, `ResetPassword`, `CleanUpExpiredSessions`; one transaction each |
| `identity/infrastructure` | SQLAlchemy repositories, argon2id hasher (`argon2-cffi`), `secrets`-based token generator, SMTP and console mailers |
| `identity/api` | Router `/api/v1/auth`, request/response schemas, `current_session` dependency that yields `user_id` and `workspace_id` |
| `categories` (minimal) | `Category` entity and `CreateDefaultCategories` application service; `SignUp` calls it through the application layer (dependency rule) |
| `shared` | `Money`, `Clock`, `DomainError` with stable code, RFC 9457 handler, security headers, structured logging without personal data |

### Main flows

- **Sign-up (RF-01.1, RF-01.2, RF-03.1, RF-17.5, RF-21.2):** validate e-mail and password policy →
  in one transaction create `User` (language from the request), `Workspace` (base currency,
  opening cash balance zero at today's date from `Clock`) and the default categories in the
  user's language → start a session. A unique index on the normalized e-mail turns a race into
  `identity.email_taken` with a full rollback.
- **Login (RF-01.3, RF-01.4, RNF-03):** check throttle → verify hash (a dummy verify for an unknown
  e-mail keeps timing similar) → on failure record it and return `identity.invalid_credentials`
  → on success issue a new session identifier and discard any identifier presented.
- **Session check on every request:** hash the cookie value, load the session, reject if idle
  > 60 minutes or older than 12 hours, update `last_seen_at`; state-changing methods also require
  `X-CSRF-Token` equal to the session's token.
- **Password reset (RF-20, RB-19):** request → if fewer than 3 requests in the last hour and the
  e-mail exists, store the hashed token (30 minutes) and send the link; always return `202` with
  the same body. Confirm → validate token, apply the policy, update the hash, mark the token used,
  delete every session of the user and start a new one.
- **Expired-session cleanup:** `POST /api/internal/jobs/session-cleanup`, protected by a bearer
  token from the environment and a PostgreSQL advisory lock, called by a scheduled GitHub Actions
  workflow ([ADR-0009](../../docs/adr/0009-deployment.md)).

## Data model changes

First Alembic migrations. All identifiers are UUID v4; timestamps are `timestamptz` (UTC).

| Table | Columns | Constraints |
|-------|---------|-------------|
| `users` | `id`, `email` (normalized), `password_hash`, `language` (`pt-BR`/`en-US`), `created_at` | unique `email` |
| `workspaces` | `id`, `owner_id`, `type` (`personal`), `base_currency` (`BRL`/`USD`/`EUR`), `opening_cash_balance` `NUMERIC(18,2)`, `opening_date`, `created_at` | unique `owner_id` (RB-03 in the alpha) |
| `categories` | `id`, `workspace_id`, `kind`, `name`, `position`, `archived`, `created_at` | unique (`workspace_id`, `kind`, lower(trim(`name`))) (RB-04) |
| `sessions` | `id`, `token_hash`, `user_id`, `workspace_id`, `csrf_token`, `created_at`, `last_seen_at` | unique `token_hash`; index `user_id` |
| `password_reset_tokens` | `id`, `token_hash`, `user_id`, `created_at`, `expires_at`, `used_at` | unique `token_hash`; index (`user_id`, `created_at`) |
| `login_failures` | `id`, `email_hash`, `occurred_at` | index (`email_hash`, `occurred_at`) |

The opening cash balance currency is the workspace base currency. `login_failures` keeps a hash
of the e-mail, not the e-mail itself.

## API contract

| Method | Path | Request | Response | Clauses |
|--------|------|---------|----------|---------|
| POST | `/api/v1/auth/sign-up` | `email`, `password`, `baseCurrency` (`BRL`/`USD`/`EUR`), `language` (`pt-BR`/`en-US`) | `201` session body, session cookie; `409 identity.email_taken`; `422` field errors | RF-01.1, RF-01.2, RF-03.1, RF-17.5, RF-21.2 |
| POST | `/api/v1/auth/login` | `email`, `password` | `200` session body, new session cookie; `401 identity.invalid_credentials`; `429 identity.login_blocked` | RF-01.3, RF-01.4, RNF-03 |
| POST | `/api/v1/auth/logout` | — (CSRF header) | `204`, cookie cleared; `401`; `403 identity.csrf_invalid` | RF-01.5 |
| GET | `/api/v1/auth/me` | — | `200` session body; `401 identity.not_authenticated` | RNF-03 |
| POST | `/api/v1/auth/password-reset` | `email` | `202 {"status": "accepted"}` always | RF-20.1, RB-19 |
| POST | `/api/v1/auth/password-reset/confirm` | `token`, `newPassword` | `200` session body, new session cookie; `410 identity.reset_link_invalid`; `422` field errors on `newPassword` | RF-20.2, RF-20.3, RB-19 |
| POST | `/api/internal/jobs/session-cleanup` | bearer token | `200 {"job", "removed"}`; `401`; `409 jobs.already_running` | RNF-03 |

**Session body:** `{"user": {"id", "email", "language"}, "workspace": {"id", "type", "baseCurrency",
"openingCashBalance": {"amount", "currency"}, "openingDate"}, "csrfToken"}`.

**Errors:** RFC 9457 with `code` and optional `errors` (field → code). Field codes:
`identity.email_invalid`, `identity.password_too_short`, `identity.password_too_long`,
`identity.password_equals_email`; schema violations use `request.invalid` with
`validation.<type>` per field.

**Reset link:** `<FA_PUBLIC_URL>/reset-password?token=<token>` — the web app reads the token and
calls the confirm endpoint.

Cookie `session`: `HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`, 12 hours. The CSRF token is
returned in the session body and sent back in `X-CSRF-Token` on POST/PUT/PATCH/DELETE of
authenticated routes (sign-up, login and reset are exempt because no session exists yet).

## UI changes

| Screen | Content |
|--------|---------|
| Sign-up | E-mail, password, base currency (BRL, USD, EUR); language detected by RF-17.4 and sent |
| Login | E-mail, password; link to sign-up and to password recovery |
| Forgot password | E-mail; same confirmation for any e-mail |
| Reset password | New password; expired or used link shows the message and a link to a new request |
| Authenticated shell | Empty home with the workspace name and logout; filled by later slices |

Every string comes from `en-US.json` and `pt-BR.json`; backend error codes map to translated
messages next to the field (RNF-05).

## Execution order

| # | Task | Depends on |
|---|------|------------|
| 1 | Spec, plan and tasks (#56) | — |
| 2 | Backend foundation (#57) | 1 |
| 3 | Identity domain rules (#58) | 2 |
| 4 | Identity persistence and API (#59) | 3 |
| 5 | Frontend foundation (#60) | 2 (can run in parallel with 3 and 4) |
| 6 | Authentication screens (#61) | 4, 5 |
| 7 | Traceability report and end-to-end flow (#62) | 6 |

## Risks and open questions

- **E-mail delivery in development:** a local SMTP catcher in `docker compose` and the console
  mailer in tests; the real provider is chosen at the first deployment (ADR-0009).
- **Free-tier cold starts** may delay the first request; the scheduled cleanup tolerates retries.
- **Timing attacks on login:** mitigated by the dummy hash verification; not measured in CI.
- **Throttling by e-mail only** can be used to lock out a known user for 15 minutes; accepted for
  the alpha (RNF-03), revisit with IP-based limits before the beta.
