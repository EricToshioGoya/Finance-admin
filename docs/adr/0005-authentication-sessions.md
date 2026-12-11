# ADR-0005: Server-side sessions with secure cookies

- **Status:** Proposed
- **Date:** 2026-12-11

## Context

Password reset must end every other session (RF-20.2); sessions expire after 60 minutes of
inactivity and logins are throttled (RNF-03). The web app and the API share one site.

## Options considered

1. **JWT access + refresh tokens** — stateless; revocation needs a deny list, tokens in
   JavaScript-readable storage are exposed to XSS.
2. **Server-side sessions** stored in PostgreSQL, referenced by an `HttpOnly`, `Secure`,
   `SameSite=Lax` cookie, plus a CSRF token header.

## Decision

Option 2. Session identifiers are random 256-bit values stored hashed; idle timeout 60 minutes;
passwords hashed with argon2id; failed-login counter per e-mail for throttling.

## Consequences

- Easier: immediate revocation (logout, password reset), no token handling in the browser.
- Harder: one database read per request — negligible at the alpha scale; cross-site API access
  is not supported (not needed).
