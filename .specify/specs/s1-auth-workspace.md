# Spec: S1 — Authentication and workspace

- **ID prefix:** clause IDs of the catalog (`docs/02-requirements.md`)
- **Status:** Implemented
- **Related issues:** #36 (slice), #56 – #62 (tasks)

## Context

A visitor must be able to create an account, log in, log out and recover a forgotten password.
Sign-up creates the user's personal workspace, which owns every record from then on (RB-03).
The workspace is born ready to use: base currency chosen by the user, opening cash balance zero
and the default categories in the user's language. This slice also sets up the backend,
frontend and CI foundations used by every later slice.

## Requirements (EARS)

Clauses are owned by the catalog; this table copies them for reference. When the two differ,
the catalog wins.

### Functional

| ID | Requirement |
|----|-------------|
| RF-01.1 | WHEN a visitor submits sign-up with a valid e-mail that is not registered, a password that meets the password policy and a base currency, the system SHALL create the user and a personal workspace. |
| RF-01.2 | IF the sign-up e-mail is already registered, THEN the system SHALL reject the sign-up and keep no partial data. |
| RF-01.3 | WHEN a user submits correct credentials, the system SHALL start an authenticated session. |
| RF-01.4 | IF the credentials are invalid, THEN the system SHALL deny access with a message that does not reveal whether the e-mail exists. |
| RF-01.5 | WHEN a user logs out, the system SHALL end the session. |
| RF-01.6 | WHEN a sign-up succeeds, the system SHALL start an authenticated session for the new user. |
| RF-03.1 | WHEN a workspace is created, the system SHALL create the default categories in the user's language. |
| RF-17.4 | WHEN a visitor without a saved preference opens the system, the system SHALL use pt-BR if the browser language is Portuguese and en-US otherwise. |
| RF-17.5 | WHEN a visitor signs up, the system SHALL save the interface language in use as the user's preference. |
| RF-20.1 | WHEN a visitor requests password recovery for an e-mail, the system SHALL send a reset link if the e-mail is registered and SHALL show the same confirmation message whether or not it is registered. |
| RF-20.2 | WHEN the user submits a new password through a valid reset link, the system SHALL update the password, invalidate the link and end every other session of the user. |
| RF-20.3 | IF the reset link is expired or already used, THEN the system SHALL refuse it and offer a new request. |
| RF-21.2 | WHEN a workspace is created, the system SHALL set the opening cash balance to zero at the creation date. |

### Business rules

| ID | Rule (summary) |
|----|----------------|
| RB-03 | Each user owns exactly one personal workspace; a user accesses only the records of their own workspace. |
| RB-19 | A reset link is single-use and expires after 30 minutes; at most 3 reset requests per e-mail per hour are processed. |
| RB-20 | Each workspace has exactly one opening cash balance with a date; it defaults to zero at the creation date. |

### Non-functional (parts covered by this slice)

| ID | Part covered |
|----|--------------|
| RNF-03 | argon2id; password of at least 12 characters different from the e-mail; CSRF protection; session ends after 60 minutes of inactivity or 12 hours after login; new session identifier at every login and password change; 5 failed logins for an e-mail in 15 minutes block that e-mail for 15 minutes. HTTPS is verified at deployment. |
| RNF-10 | Every interface text of the slice comes from translation files; CI fails on a missing key. |

## Out of scope

- Category management (RF-02, RF-03.2) — slice S2.
- Setting the opening cash balance (RF-21.1) — slice S5.
- Language toggle and switching (RF-17.1 – RF-17.3) — slice S11.
- Theme (RF-19), account export and deletion (#32), audit log (#30).

## Acceptance tests

Backend tests live in `src/backend/tests/`; `unit/` has no I/O, `integration/` runs against
PostgreSQL. Names are indicative; each clause keeps at least one test with its ID prefix.

| Clause | Test (file::name) |
|--------|-------------------|
| RF-01.1 | `integration/identity/test_sign_up.py::test_rf_01_1_sign_up_creates_user_and_workspace` |
| RF-01.2 | `integration/identity/test_sign_up.py::test_rf_01_2_duplicate_email_rejected_without_partial_data` |
| RF-01.3 | `integration/identity/test_login.py::test_rf_01_3_correct_credentials_start_session` |
| RF-01.4 | `integration/identity/test_login.py::test_rf_01_4_invalid_credentials_same_error_for_unknown_email` |
| RF-01.5 | `integration/identity/test_logout.py::test_rf_01_5_logout_ends_session` |
| RF-01.6 | `integration/identity/test_sign_up.py::test_rf_01_1_sign_up_creates_user_and_workspace` (session cookie); `src/frontend/src/features/auth/auth.test.tsx` (`rf_01_6`) |
| RF-03.1 | `unit/identity/test_default_categories.py::test_rf_03_1_default_categories_in_user_language` |
| RF-03.1 | `integration/identity/test_sign_up.py::test_rf_03_1_sign_up_creates_default_categories` |
| RF-17.4 | `src/frontend/src/i18n/detect.test.ts` — `rf_17_4 uses pt-BR for Portuguese browsers` |
| RF-17.5 | `integration/identity/test_sign_up.py::test_rf_17_5_sign_up_saves_language` |
| RF-20.1 | `integration/identity/test_password_reset.py::test_rf_20_1_same_response_for_unknown_email` |
| RF-20.2 | `integration/identity/test_password_reset.py::test_rf_20_2_reset_updates_password_and_ends_other_sessions` |
| RF-20.3 | `integration/identity/test_password_reset.py::test_rf_20_3_expired_or_used_link_refused` |
| RF-21.2 | `unit/identity/test_workspace.py::test_rf_21_2_opening_cash_balance_zero_at_creation_date` |
| RB-03 | `unit/identity/test_workspace.py::test_rb_03_user_owns_one_workspace` |
| RB-03 | `integration/identity/test_isolation.py::test_rb_03_session_cannot_read_other_workspace` |
| RB-19 | `unit/identity/test_password_reset_token.py::test_rb_19_token_single_use_and_expires_after_30_minutes` |
| RB-19 | `unit/identity/test_password_reset_token.py::test_rb_19_at_most_3_requests_per_hour` |
| RB-20 | `unit/identity/test_workspace.py::test_rb_20_exactly_one_opening_cash_balance` |
| RNF-03 | `unit/identity/test_password_policy.py::test_rnf_03_password_min_12_chars_and_not_email` |
| RNF-03 | `unit/identity/test_session.py::test_rnf_03_session_idle_and_absolute_timeout` |
| RNF-03 | `unit/identity/test_login_throttle.py::test_rnf_03_five_failures_block_for_15_minutes` |
| RNF-03 | `integration/identity/test_csrf.py::test_rnf_03_state_change_without_csrf_token_rejected` |
| RNF-03 | `integration/identity/test_login.py::test_rnf_03_login_rotates_session_identifier` |
| RNF-03 | `integration/identity/test_passwords.py::test_rnf_03_password_stored_with_argon2id` |
| RNF-10 | `scripts/check_i18n_keys.py` in CI |

End-to-end flow 1 of `docs/03-testing-strategy.md` (sign up → default categories exist → log out
→ log in) runs in Playwright (`tests/e2e/auth.spec.ts`).
