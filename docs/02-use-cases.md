# 02 — Use Cases

Use cases of the **Personal** mode (alpha), in text. They describe the interaction between the
actor and the system; behavior details and rules live in [02-requirements.md](02-requirements.md)
(clause IDs) and concepts in [02-domain-model.md](02-domain-model.md).

## Actors

| Actor | Description |
|-------|-------------|
| **Visitor** | Person without a session (sign-up, login, password recovery) |
| **User** | Authenticated person who owns a personal workspace (RB-03) |
| **Scheduler** | Scheduled workflow that triggers internal jobs ([ADR-0007](adr/0007-central-bank-data.md)) |
| **Central Bank of Brazil** | External system that provides PTAX rates and Focus expectations |
| **E-mail provider** | External system that delivers password reset links |

## Use-case diagram

```mermaid
flowchart LR
    visitor([Visitor])
    user([User])
    scheduler([Scheduler])
    bcb[[Central Bank]]
    mail[[E-mail provider]]

    subgraph FA [Finance Admin — Personal mode]
        uc01((UC-01 Sign up))
        uc02((UC-02 Log in / log out))
        uc03((UC-03 Recover password))
        uc04((UC-04 Manage categories))
        uc05((UC-05 Record income and expenses))
        uc06((UC-06 Invest))
        uc07((UC-07 Manage liabilities))
        uc08((UC-08 Follow the dashboard and net worth))
        uc09((UC-09 Manage budgets))
        uc10((UC-10 Manage goals))
        uc11((UC-11 Plan retirement))
        uc12((UC-12 Resolve pending exchange rates))
    end

    visitor --- uc01 & uc02 & uc03
    user --- uc02 & uc04 & uc05 & uc06 & uc07 & uc08 & uc09 & uc10 & uc11
    scheduler --- uc12
    uc03 --- mail
    uc05 & uc06 & uc07 & uc12 --- bcb
    uc11 --- bcb
```

## Index

| ID | Use case | Primary actor | Requirements | Slice |
|----|----------|---------------|--------------|-------|
| UC-01 | Sign up | Visitor | RF-01.1, RF-01.2, RF-03, RF-17.5, RF-21.2 | S1 |
| UC-02 | Log in and log out | Visitor, User | RF-01.3 – RF-01.5, RNF-03 | S1 |
| UC-03 | Recover password | Visitor | RF-20, RB-19 | S1 |
| UC-04 | Manage categories | User | RF-02, RF-04, RB-04 – RB-06, RB-24 | S2 |
| UC-05 | Record income and expenses | User | RF-05 – RF-07, RF-13, RB-01, RB-02, RB-16, RB-17 | S3, S4 |
| UC-06 | Invest | User | RF-08 – RF-11, RB-08 – RB-10 | S6 |
| UC-07 | Manage liabilities | User | RF-18, RB-11, RB-12 | S7 |
| UC-08 | Follow the dashboard and net worth | User | RF-12, RF-14 – RF-16, RB-07, RB-13, RB-18 | S9, S10 |
| UC-09 | Manage budgets | User | RF-22, RB-21 | S14 |
| UC-10 | Manage goals | User | RF-23, RB-22, RB-23 | S15 |
| UC-11 | Plan retirement | User | RF-24, RB-25 – RB-30 | S16 |
| UC-12 | Resolve pending exchange rates | Scheduler | RF-13.4, RB-14, RB-15 | S8 |

---

## UC-01 — Sign up

| Item | Description |
|------|-------------|
| **Actor** | Visitor |
| **Goal** | Create an account and start using a personal workspace |
| **Preconditions** | No session |
| **Postconditions** | User, personal workspace (base currency, opening cash balance zero at today's date) and default categories in the user's language exist; a session is active |

### UC-01: main flow

1. The visitor opens the sign-up page.
2. The visitor enters e-mail, password and base currency (BRL, USD or EUR).
3. The system validates the e-mail and the password policy (RNF-03).
4. The system creates the user, the workspace and the default categories in one transaction (RF-01.1, RF-03.1, RF-21.2) and saves the interface language (RF-17.5).
5. The system starts a session (RF-01.6) and shows the home page.

### UC-01: alternative and exception flows

- **3a. Invalid e-mail or weak password:** the system shows the reason next to the field; nothing is created.
- **4a. E-mail already registered:** the system rejects the sign-up and keeps no partial data (RF-01.2).

## UC-02 — Log in and log out

| Item | Description |
|------|-------------|
| **Actor** | Visitor (log in), User (log out) |
| **Goal** | Access the workspace safely and leave it |
| **Preconditions** | Account exists (log in); session active (log out) |
| **Postconditions** | Session started with a new identifier (log in) or ended (log out) |

### UC-02: main flow — log in

1. The visitor enters e-mail and password.
2. The system verifies the credentials and starts a session with a new identifier (RF-01.3, RNF-03).
3. The system opens the page the visitor was trying to reach, or the home page.

### UC-02: main flow — log out

1. The user chooses "Log out".
2. The system ends the session (RF-01.5) and shows the login page.

### UC-02: alternative and exception flows

- **2a. Wrong e-mail or password:** one generic message; the failure is counted (RF-01.4).
- **2b. Five failures in 15 minutes for the e-mail:** logins for that e-mail are blocked for 15 minutes (RNF-03).
- **Any step. Session idle for 60 minutes or older than 12 hours:** the next request is refused and the login page is shown.

## UC-03 — Recover password

| Item | Description |
|------|-------------|
| **Actor** | Visitor; secondary: e-mail provider |
| **Goal** | Choose a new password without knowing the old one |
| **Preconditions** | None |
| **Postconditions** | Password updated, link used, all other sessions ended, new session active |

### UC-03: main flow

1. The visitor asks for password recovery and enters the e-mail.
2. The system shows the same confirmation for any e-mail (RF-20.1) and, if the e-mail is registered, sends a single-use link valid for 30 minutes (RB-19).
3. The visitor opens the link and enters a new password.
4. The system validates the link and the password policy, updates the password, ends every session and starts a new one (RF-20.2).

### UC-03: alternative and exception flows

- **2a. More than 3 requests in the last hour for the e-mail:** same confirmation, no e-mail sent (RB-19).
- **2b. E-mail provider unavailable:** same confirmation; the failure is logged without personal data.
- **4a. Link expired, used or unknown:** the system refuses it and offers a new request (RF-20.3).
- **4b. Weak password:** the reason is shown next to the field; the link stays usable.

## UC-04 — Manage categories

| Item | Description |
|------|-------------|
| **Actor** | User |
| **Goal** | Organize income sources, expense categories, investment types and liability types freely |
| **Preconditions** | Session active |
| **Postconditions** | Categories created, renamed, reordered, customized, archived, deleted or merged as requested |

### UC-04: main flow

1. The user opens the categories screen; the system lists them by kind, in the user's order (RF-02.5).
2. The user creates, renames, reorders or chooses icon and color for a category (RF-02.1, RF-02.2, RF-02.6, RF-02.7).
3. The system saves the change; renames appear on every past record.

### UC-04: alternative and exception flows

- **2a. Name already used in the same kind:** rejected (RB-04).
- **2b. Archive:** the category disappears from new-record forms; history is kept (RF-02.3).
- **2c. Delete a category without records:** removed (RF-04.1).
- **2d. Delete a category with records:** refused; the system offers to archive it or move its records to another category of the same kind (RF-04.2, RF-04.3, RB-06).

## UC-05 — Record income and expenses

| Item | Description |
|------|-------------|
| **Actor** | User; secondary: Central Bank |
| **Goal** | Register what was earned and spent, once or every month |
| **Preconditions** | Session active |
| **Postconditions** | Entry saved; balances, budgets and dashboard reflect it |

### UC-05: main flow

1. The user chooses "Income" or "Expense" and enters amount, currency, date, category and an optional description (RF-05.1, RF-06.1).
2. The user may mark the entry as recurring (RF-07.1).
3. The system validates and saves the entry; if the currency differs from the base currency, it stores the PTAX rate of the date (RF-13.3, RB-14).
4. The system updates the cash balance and the views of the period.

### UC-05: alternative and exception flows

- **1a. Date after today:** accepted and shown as scheduled (RB-17).
- **3a. Invalid amount, currency or archived category:** rejected with the invalid field indicated (RF-05.4, RF-06.4).
- **3b. Exchange rate unavailable:** the entry is saved with a pending rate and excluded from consolidated values (RF-13.4, RB-15) — see UC-12.
- **Edit or delete:** the system recomputes the affected balances (RF-05.2, RF-05.3, RF-06.2, RF-06.3).
- **First access in a new month:** the system generates the missing entries of each active recurring series (RF-07.2, RB-16).

## UC-06 — Invest

| Item | Description |
|------|-------------|
| **Actor** | User; secondary: Central Bank |
| **Goal** | Move money between the cash balance and investment assets and keep their values current |
| **Preconditions** | Session active |
| **Postconditions** | Movement or valuation recorded; cash balance, asset value and net worth updated |

### UC-06: main flow — contribution

1. The user opens the investments screen; the system shows "You have X available to invest" (RF-09.1, RB-08).
2. The user chooses an asset (or registers one with an optional opening value, RF-08.1) and enters amount and date.
3. The system records the contribution, reduces the cash balance and increases the asset's current value (RF-09.2, RB-09).

### UC-06: alternative and exception flows

- **3a. Amount above the available amount (or available ≤ 0):** the system warns with the available amount and the resulting balance; the contribution is saved only after confirmation (RF-09.3, RF-09.4).
- **3b. Exchange rate pending:** the system warns that availability could not be verified and saves only after confirmation (RF-09.5).
- **Redemption:** amount up to the current value; the cash balance increases (RF-10.1); above it, rejected (RF-10.2, RB-10).
- **Valuation:** the user updates the current value with a date; the system records a valuation (RF-11.1).
- **Delete an asset with movements:** refused (RF-08.3).

## UC-07 — Manage liabilities

| Item | Description |
|------|-------------|
| **Actor** | User |
| **Goal** | Track debts and their effect on net worth |
| **Preconditions** | Session active |
| **Postconditions** | Liability, payment or balance update recorded; net worth updated |

### UC-07: main flow

1. The user registers a liability with name, type, currency, outstanding balance and start date; the cash balance does not change (RF-18.1, RB-13).
2. The user records a payment with date, principal, interest and expense category.
3. The system reduces the outstanding balance by the principal, reduces the cash balance by principal plus interest and records the interest as an expense entry (RF-18.2, RB-12).

### UC-07: alternative and exception flows

- **3a. Principal above the outstanding balance:** rejected (RF-18.3).
- **3b. Outstanding balance reaches zero:** the liability is marked as settled (RF-18.5).
- **Manual update of the outstanding balance:** recorded as a snapshot (RF-18.4).

## UC-08 — Follow the dashboard and net worth

| Item | Description |
|------|-------------|
| **Actor** | User |
| **Goal** | Understand the month and the evolution of wealth at a glance |
| **Preconditions** | Session active |
| **Postconditions** | None (read only) |

### UC-08: main flow

1. The user opens the dashboard; the period defaults to the current month (RF-16.1).
2. The system shows total income, expenses, contributions and the savings rate (RF-14.1, RF-15.1) and the five charts (RF-14.2).
3. The user changes the period; everything updates without reloading (RF-14.3).
4. The user opens the net worth screen: cash balance, assets, liabilities and net worth, with month-end history (RF-12).

### UC-08: alternative and exception flows

- **2a. No records in the period:** empty state instead of empty charts (RF-14.5).
- **2b. Income zero:** savings rate shown as "—" (RF-15.2).
- **2c. Records with pending rates:** the number excluded from consolidated values is shown (RF-13.5).

## UC-09 — Manage budgets

| Item | Description |
|------|-------------|
| **Actor** | User |
| **Goal** | Limit monthly spending per expense category |
| **Preconditions** | Session active; expense categories exist |
| **Postconditions** | Limit valid from the chosen month onward |

### UC-09: main flow

1. The user sets a monthly limit for an expense category from a given month (RF-22.1).
2. The system shows, per category, spent amount, limit and percentage used in the selected month (RF-22.3).

### UC-09: alternative and exception flows

- **1a. Change or remove a limit from a month:** earlier months keep their limits (RF-22.2, RB-21).
- **2a. Spending reaches 80% or 100%:** discreet alert on the budgets screen and on the dashboard (RF-22.4).

## UC-10 — Manage goals

| Item | Description |
|------|-------------|
| **Actor** | User |
| **Goal** | Set financial targets and follow their progress |
| **Preconditions** | Session active |
| **Postconditions** | Goal saved; progress recomputed |

### UC-10: main flow

1. The user creates a goal with name, target amount and optional deadline (RF-23.1).
2. The user links assets to the goal; the system computes progress from their current values (RF-23.3, RB-22).
3. With a future deadline, the system shows the suggested monthly contribution (RF-23.4, RB-23).

### UC-10: alternative and exception flows

- **2a. Asset already linked to another goal:** rejected (RB-22).
- **Edit:** name, target, deadline or linked assets change freely; progress is recomputed (RF-23.2).
- **Progress reaches 100%:** marked as achieved; back below 100%, in progress again (RF-23.5).
- **Archive or delete:** linked assets are unchanged (RF-23.6).

## UC-11 — Plan retirement

| Item | Description |
|------|-------------|
| **Actor** | User; secondary: Central Bank (Focus) |
| **Goal** | Know how much will be available after inflation and income tax, or how much to save for a target income |
| **Preconditions** | Session active |
| **Postconditions** | Simulation shown; optionally saved for comparison |

### UC-11: main flow — projection

1. The user opens the planner; the system preselects the default economic scenario and prefills the parameters, including the current invested amount (RF-24.1, RB-29, RB-30).
2. The user enters the monthly contribution and the contribution period.
3. The system shows the gross amount, income tax, inflation loss, free spending in today's money and the equivalent monthly income, with a chart of the three parts (RF-24.3, RF-24.4, RB-25 – RB-27).

### UC-11: main flow — goal

1. As above, step 1.
2. The user enters the desired monthly income in today's money and the retirement year.
3. The system shows the required monthly contribution (RF-24.5, RB-28).

### UC-11: alternative and exception flows

- **1a. Another economic scenario (Brazil, USA, Custom):** parameters refilled; editing any of them switches to Custom (RF-24.11, RF-24.12).
- **1b. Focus survey unavailable:** fallback inflation per RB-30.
- **3a. Goal already reached with the current amount:** required contribution zero (RF-24.6).
- **3b. Retirement year not in the future, or perpetual income with non-positive real return:** no result, reason shown (RF-24.7).
- **Save scenario:** parameters, economic scenario and results kept for side-by-side comparison (RF-24.8).

## UC-12 — Resolve pending exchange rates

| Item | Description |
|------|-------------|
| **Actor** | Scheduler; secondary: Central Bank |
| **Goal** | Complete records saved while the PTAX rate was unavailable |
| **Preconditions** | Records with a pending rate exist |
| **Postconditions** | Rates stored; records included in consolidated values |

### UC-12: main flow

1. The scheduler calls the internal job endpoint hourly with its token ([ADR-0007](adr/0007-central-bank-data.md)).
2. The system looks up the PTAX rate of each pending record's date, falling back to the previous business day (RB-14).
3. The system stores the rate on each record and includes it in consolidated values (RB-15).

### UC-12: alternative and exception flows

- **2a. Central Bank still unavailable:** records stay pending; next run retries.
- **1a. Another run already in progress:** the advisory lock skips the duplicate run.
