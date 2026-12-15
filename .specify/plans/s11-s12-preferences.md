# Plan: S11 and S12 — Language and theme preferences

- **Spec:** `.specify/specs/s11-s12-preferences.md`
- **Status:** Implemented

## Approach

The toggles, the defaults for visitors and the translation gate already exist (frontend
foundation and S1). This plan only adds the saved preferences of RF-17.3 and RF-19.2 to the
`identity` module and wires the toggles to them.

| Layer | Content |
|-------|---------|
| `shared/domain` | `Theme` (`light`, `dark`), next to `Language` |
| `identity/domain` | `User.theme: Theme \| None`; `User.change_preferences(language, theme)` changes only the values given |
| `identity/application` | `IdentityService.update_preferences(current, language, theme)`; one transaction; acts only on the user of the session |
| `identity/infrastructure` | Column `users.theme` (`VARCHAR(5)`, nullable); repository maps it |
| `identity/api` | `PATCH /api/v1/auth/me/preferences` (`Current` dependency: session and CSRF); body `PreferencesPatch` (`language?`, `theme?`, at least one, no `null`, no extra field); answers `SessionOut`; `UserOut` gains `theme` |

## Frontend

- `shared/theme/theme.ts` becomes a small store (`useTheme`, `setTheme`) so the toggle and the
  session follow the same value.
- `LanguageToggle` and `ThemeToggle` take an optional `onChange`; `shared/` stays free of
  `features/`.
- `AppShell` (signed in only) passes `onChange` that calls `useSavePreferences`
  (`PATCH /auth/me/preferences`) and runs `usePreferencesSync`, which applies the language and
  theme of the session whenever they change (login, reload, another device).
- Public pages keep the browser-only behavior.

## Data model changes

Migration `users.theme` nullable, no backfill: existing users keep following the system.

## Security

- Same session and CSRF checks as every state-changing route (SEC-03).
- The route touches only the user of the session; there is no user identifier in the request.
- Preferences are not personal data in the sense of SEC-13, but they are not logged either.

## Tests

As listed in the spec: domain unit tests, API integration tests (save, restore on `GET /me`,
CSRF, validation), component tests of both toggles with and without a session, and one
end-to-end flow that toggles both, logs out and logs in again in a fresh browser context.
