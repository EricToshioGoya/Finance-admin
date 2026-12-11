# 03 — Security and SSDLC

Security is designed in, not added later. Controls trace to RNF-03 (security), RNF-04
(privacy/LGPD) and business rules. Architecture context: [03-architecture.md](03-architecture.md).

## 1. Assets

| Asset | Why it matters |
|-------|----------------|
| Credentials and sessions | Account takeover exposes all financial data |
| Financial records (income, expenses, assets, liabilities, goals) | Highly sensitive personal data under LGPD |
| E-mail address | Personal identifier |
| Integrity of balances and calculations | Wrong numbers lead to wrong financial decisions |
| Availability of the service | Reviewers and users must be able to access it |

## 2. Threat model (STRIDE)

| Threat | Example | Main controls |
|--------|---------|---------------|
| **S**poofing | Credential stuffing, session hijacking | argon2id, login throttling, `HttpOnly` + `Secure` cookies, HTTPS only |
| **T**ampering | Changing another user's records via guessed IDs | Workspace scoping on every query (RB-03), UUIDs, server-side validation of every rule |
| **R**epudiation | "I never deleted that entry" | Structured logs with request ID; audit log planned (#30) |
| **I**nformation disclosure | Reading another workspace; leaking data in logs or errors | Isolation tests per endpoint, no personal data in logs, generic auth errors (RF-01.4, RF-20.1) |
| **D**enial of service | Brute-force logins, reset e-mail flooding, heavy goal calculations | Throttling (RNF-03), reset limit (RB-19), bounded parameters (RB-29) |
| **E**levation of privilege | Using an API without a session or with a forged CSRF request | Authentication dependency on every router, CSRF token on state-changing requests |

## 3. Controls

| ID | Control | Traces to |
|----|---------|-----------|
| SEC-01 | Passwords hashed with argon2id; minimum 12 characters, different from the e-mail | RNF-03 |
| SEC-02 | Server-side sessions; random 256-bit identifiers stored hashed; idle timeout 60 minutes; absolute lifetime 12 hours; identifier rotated at login and password change; all sessions ended on password reset | RNF-03, RF-20.2, [ADR-0005](adr/0005-authentication-sessions.md) |
| SEC-03 | Cookies `HttpOnly`, `Secure`, `SameSite=Lax`, first-party (web app and API on one origin); CSRF token header on POST/PUT/PATCH/DELETE | RNF-03, [ADR-0009](adr/0009-deployment.md) |
| SEC-04 | Login throttling: 5 failures per e-mail in 15 minutes block that e-mail for 15 minutes | RNF-03 |
| SEC-05 | Generic messages for invalid login and password recovery | RF-01.4, RF-20.1 |
| SEC-06 | Reset links single-use, expiring in 30 minutes, at most 3 requests per hour | RB-19 |
| SEC-07 | Every repository method requires `workspace_id`; integration test attempts cross-workspace access on each endpoint | RB-03 |
| SEC-08 | Input validated by Pydantic schemas and domain rules; parameterized SQL only (SQLAlchemy) | OWASP A03 |
| SEC-09 | React escaping by default; no `dangerouslySetInnerHTML`; Content-Security-Policy header | RNF-03 |
| SEC-10 | Security headers: HSTS, CSP, `X-Content-Type-Options`, `Referrer-Policy`, `frame-ancestors 'none'` | RNF-03 |
| SEC-11 | HTTPS only in deployment | RNF-03 |
| SEC-12 | Secrets only in environment variables; `.env` ignored by git; secret scanning on the repository | Constitution rule 6 |
| SEC-13 | Logs in JSON without personal data or amounts; e-mails never logged | RNF-04, RNF-07 |
| SEC-14 | No tracking cookies or third-party analytics; Central Bank requests carry no personal data | RNF-04 |
| SEC-15 | Dependencies pinned with lock files; automated vulnerability alerts and audits in CI | OWASP A06 |
| SEC-16 | Daily `pg_dump` by a scheduled workflow, encrypted, kept 7 days; restore tested before the first public release; internal job endpoints protected by a bearer token from the environment | RNF-08, [ADR-0007](adr/0007-central-bank-data.md), [ADR-0009](adr/0009-deployment.md) |

### OWASP Top 10 coverage

| Category | Controls |
|----------|----------|
| A01 Broken access control | SEC-07, SEC-03 |
| A02 Cryptographic failures | SEC-01, SEC-02, SEC-11 |
| A03 Injection | SEC-08, SEC-09 |
| A04 Insecure design | Threat model (section 2), business rules enforced in the domain |
| A05 Security misconfiguration | SEC-10, SEC-12, settings validated at startup |
| A06 Vulnerable and outdated components | SEC-15 |
| A07 Identification and authentication failures | SEC-01, SEC-02, SEC-04, SEC-05, SEC-06 |
| A08 Software and data integrity failures | Lock files, CI-built images, protected `main` |
| A09 Security logging and monitoring failures | SEC-13, RNF-07 metrics and alerts |
| A10 Server-side request forgery | Outbound calls only to fixed Central Bank and SMTP hosts from configuration |

## 4. SSDLC activities

| Phase | Activity | Evidence |
|-------|----------|----------|
| Requirements | Security and privacy as measurable RNF (RNF-03, RNF-04); abuse cases in business rules | `02-requirements.md` |
| Design | Threat model, controls, ADRs for authentication and external data | This document, ADR-0005, ADR-0007 |
| Implementation | Secure coding rules in the constitution; review checklist item "security impact" on every PR | `CLAUDE.md`, PR template |
| Verification | Automated checks in CI (below); security tests per control | CI logs, `tests/` |
| Release | HTTPS, security headers, secrets in the platform, release notes | Deployment checklist |
| Operation | Monitoring, backups, dependency alerts, incident notes | Metrics, backup policy |

### Automated checks in CI

| Check | Tool |
|-------|------|
| Python security lint | `ruff` with the `S` (bandit) rule set |
| Python dependency audit | `pip-audit` |
| JavaScript dependency audit | `npm audit --audit-level=high` |
| Static analysis | GitHub CodeQL (free for public repositories) |
| Dependency updates | Dependabot |
| Secret scanning | GitHub secret scanning and push protection |

## 5. Privacy (LGPD)

| Topic | Approach |
|-------|----------|
| Data collected | E-mail, preferences and the financial records the user enters — nothing else |
| Legal basis | Performance of the service requested by the user |
| Purpose limitation | Data used only to provide the features; no profiling, advertising or sharing |
| Third parties | Hosting providers (processors); Central Bank receives no personal data |
| Rights of the data subject | Account data export and deletion planned for the beta (#32); until then on request |
| Retention | Data kept while the account exists; backups rotate after 7 days |
