# Spec: S11 and S12 — Language and theme preferences

- **ID prefix:** clause IDs of the catalog (`docs/02-requirements.md`)
- **Status:** Implemented
- **Related issues:** #45 (S11, language switch), #17 (S12, dark mode)

## Context

The interface already switches language and theme without reloading (RF-17.1, RF-17.2,
RF-19.1) and picks sensible defaults for visitors (RF-17.4, RF-19.3); sign-up saves the language
in use (RF-17.5, S1). Until now the choices lived only in the browser, so a user who signs in on
another device lost them. This slice saves both choices as preferences of the user
(`User.language`, `User.theme` in `docs/02-domain-model.md`) and applies them whenever a
session starts.

## Requirements (EARS)

Clauses are owned by the catalog; this table copies them for reference. When the two differ,
the catalog wins.

### Functional

| ID | Requirement |
|----|-------------|
| RF-17.1 | The system SHALL provide a language toggle showing the Brazil 🇧🇷 and USA 🇺🇸 flags. |
| RF-17.2 | WHEN the user selects a language, the system SHALL switch every interface text and the number, date and currency formats to pt-BR or en-US without reloading the page. |
| RF-17.3 | WHEN the user selects a language, the system SHALL save it as the user's preference. |
| RF-17.4 | WHEN a visitor without a saved preference opens the system, the system SHALL use pt-BR if the browser language is Portuguese and en-US otherwise. |
| RF-17.5 | WHEN a visitor signs up, the system SHALL save the interface language in use as the user's preference. |
| RF-19.1 | The system SHALL provide light and dark themes. |
| RF-19.2 | WHEN the user toggles the theme, the system SHALL apply it immediately and save it as the user's preference. |
| RF-19.3 | WHEN a visitor without a saved preference opens the system, the system SHALL follow the operating system preference. |

### Non-functional

| ID | Requirement |
|----|-------------|
| RNF-10 | Every interface text SHALL come from translation files; CI SHALL fail if a key is missing in pt-BR or en-US. |

## Behavior decisions

- **Where the preference lives.** Signed in: on the user (`users.language`, `users.theme`) and
  mirrored in the browser. Visitor: only in the browser (`fa.locale`, `fa.theme`).
- **No saved theme.** `theme` is optional; while it is empty the interface follows the operating
  system (RF-19.3). Toggling saves an explicit `light` or `dark`.
- **Which choice wins.** When a session starts or is restored, the saved preferences of the user
  replace the browser ones. Later toggles apply at once and are then saved; a failed save keeps
  the choice in the browser and does not block the interface.
- **Endpoint.** `PATCH /api/v1/auth/me/preferences` with `language` and/or `theme`; requires a
  session and the CSRF header (SEC-03); answers with the session body, like `GET /auth/me`.
  An empty body, a `null` value or an unknown field is `request.invalid`.

## Out of scope

- Clearing a saved theme back to "follow the system" (no screen asks for it in the alpha).
- RNF-05 contrast in both themes: already gated by `tests/e2e/specs/accessibility.spec.ts`;
  the dashboard limits of RNF-05 belong to S10.
- Default economic scenario (RF-24), another `User` preference, arrives with S16.

## Acceptance tests

Backend tests live in `src/backend/tests/`; frontend tests in `src/frontend/src/`; end-to-end
tests in `tests/e2e/specs/`.

| Clause | Test (file::name) |
|--------|-------------------|
| RF-17.1 | `shared/i18n/LanguageToggle.test.tsx::rf_17_1 shows the ...` |
| RF-17.2 | `shared/i18n/LanguageToggle.test.tsx::rf_17_2 switches every text ...` |
| RF-17.3 | `unit/identity/test_user_preferences.py::test_rf_17_3_change_language` |
| RF-17.3 | `integration/identity/test_preferences.py::test_rf_17_3_language_is_saved_and_restored` |
| RF-17.3 | `features/auth/preferences.test.tsx::rf_17_3 saves the selected language ...` |
| RF-17.3 | `e2e/specs/preferences.spec.ts::rf_17_3 rf_19_2 language and theme follow the user ...` |
| RF-17.4 | `i18n/locales.test.ts::rf_17_4 ...` |
| RF-17.5 | `integration/identity/test_sign_up.py::test_rf_17_5_sign_up_saves_language` |
| RF-19.1 | `shared/theme/ThemeToggle.test.tsx::rf_19_1 switches between light and dark ...` |
| RF-19.2 | `unit/identity/test_user_preferences.py::test_rf_19_2_change_theme` |
| RF-19.2 | `integration/identity/test_preferences.py::test_rf_19_2_theme_is_saved_and_restored` |
| RF-19.2 | `features/auth/preferences.test.tsx::rf_19_2 applies the theme immediately and saves it ...` |
| RF-19.2 | `e2e/specs/preferences.spec.ts::rf_17_3 rf_19_2 language and theme follow the user ...` |
| RF-19.3 | `shared/theme/theme.test.ts::rf_19_3 follows the operating system preference` |
| RNF-10 | `i18n/keys.test.ts::rnf_10 every key exists in pt-BR and en-US ...` |
