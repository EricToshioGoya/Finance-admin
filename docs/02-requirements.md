# 02 — Requirements

Requirements catalog for the **alpha (Personal mode)**. This document is the source
of truth for clause IDs; slice specs in `.specify/specs/` reference these IDs and
add acceptance-test detail. Spec and code change in the same PR.

## Conventions

| Item | Rule |
|------|------|
| Types | **RF** functional (what the system does) · **RNF** non-functional (how it behaves, measurable) · **RB** business rule (domain invariant) |
| Notation | RF and RNF in EARS: Ubiquitous, `WHEN` (event), `WHILE` (state), `IF … THEN` (unwanted behavior), `WHERE` (optional feature) |
| Obligation | **SHALL** mandatory (fails acceptance) · **SHOULD** recommended · **MAY** optional |
| Clause IDs | `RF-05.2` = requirement RF-05, clause 2. Tests reference the clause ID in their name |
| Business rules | Declarative invariants; each lists the RF that applies it ("Applied by") |
| Money | All amounts carry a currency; consolidated values are in the workspace **base currency** |

Domain terms are defined in the [glossary](02-domain-model.md#glossary).

## Functional requirements (RF)

### RF-01 — Sign-up and login

| ID | Requirement |
|----|-------------|
| RF-01.1 | WHEN a visitor submits sign-up with a valid e-mail that is not registered, a password that meets the password policy and a base currency, the system SHALL create the user and a personal workspace. |
| RF-01.2 | IF the sign-up e-mail is already registered, THEN the system SHALL reject the sign-up and keep no partial data. |
| RF-01.3 | WHEN a user submits correct credentials, the system SHALL start an authenticated session. |
| RF-01.4 | IF the credentials are invalid, THEN the system SHALL deny access with a message that does not reveal whether the e-mail exists. |
| RF-01.5 | WHEN a user logs out, the system SHALL end the session. |
| RF-01.6 | WHEN a sign-up succeeds, the system SHALL start an authenticated session for the new user. |

### RF-02 — Category management

| ID | Requirement |
|----|-------------|
| RF-02.1 | WHEN the user creates a category with a name and a kind (income source, expense category, investment type or liability type), the system SHALL persist it. |
| RF-02.2 | WHEN the user renames a category, the system SHALL show the new name on every linked record, including past ones. |
| RF-02.3 | WHEN the user archives a category, the system SHALL keep its linked records and SHALL NOT offer it for new records. |
| RF-02.4 | WHEN the user unarchives a category, the system SHALL offer it again for new records. |
| RF-02.5 | WHEN the user lists categories, the system SHALL group them by kind, in the order defined by the user, and indicate the archived ones. |
| RF-02.6 | WHEN the user reorders the categories of a kind, the system SHALL keep that order in lists, forms and chart legends. |
| RF-02.7 | WHEN the user chooses an icon and a color for a category from the predefined accessible [palette](#appendix-b--category-palette), the system SHALL use them wherever the category appears. |

### RF-03 — Default categories

| ID | Requirement |
|----|-------------|
| RF-03.1 | WHEN a workspace is created, the system SHALL create the [default categories](#appendix-a--default-categories) in the user's language. |
| RF-03.2 | The system SHALL allow default categories to be renamed, archived and deleted like any other category. |

### RF-04 — Category deletion and moving records

| ID | Requirement |
|----|-------------|
| RF-04.1 | WHEN the user deletes a category that has no linked records, the system SHALL remove it. |
| RF-04.2 | IF the user tries to delete a category that has linked records, THEN the system SHALL refuse and offer to archive it or move its records. |
| RF-04.3 | WHEN the user moves the records of a category to another category of the same kind, the system SHALL reassign all of them. |

### RF-05 — Income entries

| ID | Requirement |
|----|-------------|
| RF-05.1 | WHEN the user registers an income entry with amount, currency, date, income source and optional description, the system SHALL persist it and update the cash balance. |
| RF-05.2 | WHEN the user edits an income entry, the system SHALL persist the change and recompute the affected balances. |
| RF-05.3 | WHEN the user deletes an income entry, the system SHALL remove it and recompute the affected balances. |
| RF-05.4 | IF an income entry violates RB-01 or RB-02, or uses an archived source, THEN the system SHALL reject it and indicate the invalid field. |
| RF-05.5 | WHEN the user lists income entries, the system SHALL show the entries of the selected period ordered by date, newest first. |
| RF-05.6 | WHEN an income entry has a date later than today, the system SHALL accept it and show it as scheduled (RB-17). |

### RF-06 — Expense entries

| ID | Requirement |
|----|-------------|
| RF-06.1 | WHEN the user registers an expense entry with amount, currency, date, expense category and optional description, the system SHALL persist it and update the cash balance. |
| RF-06.2 | WHEN the user edits an expense entry, the system SHALL persist the change and recompute the affected balances. |
| RF-06.3 | WHEN the user deletes an expense entry, the system SHALL remove it and recompute the affected balances. |
| RF-06.4 | IF an expense entry violates RB-01 or RB-02, or uses an archived category, THEN the system SHALL reject it and indicate the invalid field. |
| RF-06.5 | WHEN the user lists expense entries, the system SHALL show the entries of the selected period ordered by date, newest first. |
| RF-06.6 | WHEN an expense entry has a date later than today, the system SHALL accept it and show it as scheduled (RB-17). |

### RF-07 — Recurring entries

| ID | Requirement |
|----|-------------|
| RF-07.1 | WHEN the user marks an income or expense entry as recurring, the system SHALL make it part of an active recurring series. |
| RF-07.2 | WHEN the user accesses the system for the first time in a calendar month, the system SHALL generate the missing entries of every active series according to RB-16. |
| RF-07.3 | WHEN the user stops a recurring series, the system SHALL NOT generate further entries for it and SHALL keep the existing ones. |
| RF-07.4 | The system SHALL allow each generated entry to be edited or deleted without affecting the other entries of the series. |

### RF-08 — Investment assets

| ID | Requirement |
|----|-------------|
| RF-08.1 | WHEN the user registers an asset with name, investment type, currency and an optional opening value, the system SHALL persist it with the opening value as current value (zero if absent) without changing the cash balance. |
| RF-08.2 | WHEN the user edits the name or the investment type of an asset, the system SHALL persist the change. |
| RF-08.3 | IF the user tries to delete an asset that has contributions or redemptions, THEN the system SHALL refuse. |
| RF-08.4 | WHEN the user lists assets, the system SHALL show each asset with its type and current value, and the total in the base currency. |

### RF-09 — Contributions

| ID | Requirement |
|----|-------------|
| RF-09.1 | WHILE the user is on the investments screen, the system SHALL display the message "You have X available to invest", where X follows RB-08. |
| RF-09.2 | WHEN the user records a contribution to an asset with amount and date not greater than the available amount, the system SHALL persist it, reduce the cash balance and increase the asset's current value. |
| RF-09.3 | IF the contribution amount exceeds the available amount, THEN the system SHALL warn the user, showing the available amount and the resulting cash balance, and SHALL persist the contribution only after explicit confirmation. |
| RF-09.4 | IF the available amount is zero or negative, THEN the system SHALL keep contributions enabled and show the warning of RF-09.3 for any amount. |
| RF-09.5 | IF the exchange rate needed to check a contribution is pending, THEN the system SHALL warn that the available amount could not be verified and SHALL persist the contribution only after explicit confirmation. |

### RF-10 — Redemptions

| ID | Requirement |
|----|-------------|
| RF-10.1 | WHEN the user records a redemption from an asset with amount and date not greater than its current value, the system SHALL persist it, increase the cash balance and decrease the asset's current value. |
| RF-10.2 | IF the redemption amount exceeds the asset's current value, THEN the system SHALL reject it. |

### RF-11 — Asset valuation

| ID | Requirement |
|----|-------------|
| RF-11.1 | WHEN the user updates the current value of an asset with a date and a value greater than or equal to zero, the system SHALL set the current value and record a valuation. |
| RF-11.2 | WHEN the user opens the history of an asset, the system SHALL list its valuations and movements ordered by date. |

### RF-12 — Net worth

| ID | Requirement |
|----|-------------|
| RF-12.1 | WHEN the user opens the net worth screen, the system SHALL show cash balance, total assets, total liabilities and net worth (RB-13) in the base currency. |
| RF-12.2 | WHEN the user selects a period, the system SHALL compute the month-end net worth of each month in that period. |

### RF-13 — Currencies

| ID | Requirement |
|----|-------------|
| RF-13.1 | The system SHALL accept records in BRL, USD and EUR. |
| RF-13.2 | WHEN the user sets the base currency at sign-up or in settings, the system SHALL present every consolidated value in it. |
| RF-13.3 | WHEN a record in a currency different from the base currency is saved, the system SHALL obtain the exchange rate defined by RB-14 and store it with the record. |
| RF-13.4 | IF the exchange rate cannot be obtained, THEN the system SHALL save the record with a pending rate and handle it according to RB-15. |
| RF-13.5 | WHILE there are records with a pending rate, the system SHALL show how many records are excluded from the consolidated values. |

### RF-14 — Dashboard

| ID | Requirement |
|----|-------------|
| RF-14.1 | WHEN the user opens the dashboard, the system SHALL show, for the selected period, total income, total expenses, total contributions and the savings rate. |
| RF-14.2 | WHEN the user opens the dashboard, the system SHALL show five charts: income by source, expenses by category, monthly income × expenses × contributions, net worth over time and allocation by investment type. |
| RF-14.3 | WHEN the user changes the selected period, the system SHALL update every indicator and chart without reloading the page. |
| RF-14.4 | WHEN the user hovers over or taps a chart element, the system SHALL show its label and value. |
| RF-14.5 | IF the selected period has no records, THEN the system SHALL show an empty state instead of empty charts. |

### RF-15 — Savings rate

| ID | Requirement |
|----|-------------|
| RF-15.1 | WHEN the income of the selected period is greater than zero, the system SHALL display the savings rate defined by RB-18. |
| RF-15.2 | IF the income of the selected period is zero, THEN the system SHALL display "—" instead of a percentage. |

### RF-16 — Period selector

| ID | Requirement |
|----|-------------|
| RF-16.1 | The system SHALL provide on every financial screen a period selector for a single month or a range of months, defaulting to the current month. |
| RF-16.2 | WHEN the user changes the period, the system SHALL keep the selection while the user navigates between screens in the same session. |

### RF-17 — Interface language

| ID | Requirement |
|----|-------------|
| RF-17.1 | The system SHALL provide a language toggle showing the Brazil 🇧🇷 and USA 🇺🇸 flags. |
| RF-17.2 | WHEN the user selects a language, the system SHALL switch every interface text and the number, date and currency formats to pt-BR or en-US without reloading the page. |
| RF-17.3 | WHEN the user selects a language, the system SHALL save it as the user's preference. |
| RF-17.4 | WHEN a visitor without a saved preference opens the system, the system SHALL use pt-BR if the browser language is Portuguese and en-US otherwise. |
| RF-17.5 | WHEN a visitor signs up, the system SHALL save the interface language in use as the user's preference. |

### RF-18 — Liabilities

| ID | Requirement |
|----|-------------|
| RF-18.1 | WHEN the user registers a liability with name, liability type, currency, outstanding balance and start date, the system SHALL persist it and record a balance snapshot without changing the cash balance. |
| RF-18.2 | WHEN the user records a payment with date, principal, interest and expense category, the system SHALL reduce the outstanding balance by the principal, reduce the cash balance by principal plus interest, and register the interest as an expense entry (RB-12). |
| RF-18.3 | IF the payment principal exceeds the outstanding balance, THEN the system SHALL reject the payment. |
| RF-18.4 | WHEN the user updates the outstanding balance manually, the system SHALL set it and record a balance snapshot. |
| RF-18.5 | WHEN the outstanding balance of a liability reaches zero, the system SHALL mark it as settled. |

### RF-19 — Theme

| ID | Requirement |
|----|-------------|
| RF-19.1 | The system SHALL provide light and dark themes. |
| RF-19.2 | WHEN the user toggles the theme, the system SHALL apply it immediately and save it as the user's preference. |
| RF-19.3 | WHEN a visitor without a saved preference opens the system, the system SHALL follow the operating system preference. |

### RF-20 — Password recovery

| ID | Requirement |
|----|-------------|
| RF-20.1 | WHEN a visitor requests password recovery for an e-mail, the system SHALL send a reset link if the e-mail is registered and SHALL show the same confirmation message whether or not it is registered. |
| RF-20.2 | WHEN the user submits a new password through a valid reset link, the system SHALL update the password, invalidate the link and end every other session of the user. |
| RF-20.3 | IF the reset link is expired or already used, THEN the system SHALL refuse it and offer a new request. |

### RF-21 — Opening cash balance

| ID | Requirement |
|----|-------------|
| RF-21.1 | WHEN the user sets the opening cash balance and its date, the system SHALL include it in the cash balance according to RB-07. |
| RF-21.2 | WHEN a workspace is created, the system SHALL set the opening cash balance to zero at the creation date. |

### RF-22 — Budgets per expense category

| ID | Requirement |
|----|-------------|
| RF-22.1 | WHEN the user sets a monthly limit for an expense category from a given month, the system SHALL apply it to that month and the following ones until it is changed (RB-21). |
| RF-22.2 | WHEN the user changes or removes a limit from a given month, the system SHALL keep the limits of earlier months unchanged. |
| RF-22.3 | WHEN the user opens the budgets screen, the system SHALL show, for each category with a limit in the selected month, the amount spent, the limit and the percentage used. |
| RF-22.4 | WHEN the spending of a category reaches 80% and 100% of its monthly limit, the system SHALL show a discreet alert on the budgets screen and on the dashboard. |

### RF-23 — Financial goals

| ID | Requirement |
|----|-------------|
| RF-23.1 | WHEN the user creates a goal with name, target amount and optional deadline, the system SHALL persist it in the base currency. |
| RF-23.2 | WHEN the user edits the name, target amount, deadline or linked assets of a goal, the system SHALL persist the change and recompute its progress. |
| RF-23.3 | WHEN the user links assets to a goal, the system SHALL compute its progress according to RB-22. |
| RF-23.4 | WHERE a goal has a deadline in the future and is not achieved, the system SHALL show the suggested monthly contribution defined by RB-23. |
| RF-23.5 | WHEN the progress of a goal reaches 100%, the system SHALL mark it as achieved; WHEN it falls below 100% again, the system SHALL mark it as in progress. |
| RF-23.6 | WHEN the user archives or deletes a goal, the system SHALL keep the linked assets unchanged. |

### RF-24 — Retirement planner

| ID | Requirement |
|----|-------------|
| RF-24.1 | WHEN the user opens the retirement planner, the system SHALL preselect the user's default economic scenario and prefill the parameters with its values (RB-30) and the defaults of RB-29, including the current invested amount equal to the sum of the current values of all assets, converted to the scenario's result currency. |
| RF-24.2 | The system SHALL allow the user to edit every parameter within the limits of RB-29. |
| RF-24.3 | WHEN the user runs a projection with a monthly contribution and a contribution period, the system SHALL compute the gross accumulated amount, the income tax, the inflation loss, the free spending amount in today's money (RB-26) and the equivalent monthly income (RB-27). |
| RF-24.4 | WHEN a projection is computed, the system SHALL show a chart that splits the gross accumulated amount into income tax, inflation loss and free spending, with the value and the percentage of each part. |
| RF-24.5 | WHEN the user runs a goal with a desired monthly income in today's money and a retirement year, the system SHALL compute the required monthly contribution (RB-28). |
| RF-24.6 | IF the current invested amount alone already reaches the goal, THEN the system SHALL show a required contribution of zero and indicate that the goal is already reached. |
| RF-24.7 | IF the retirement year is not later than the current year, or the income mode is perpetual and the real net return of RB-27 is zero or negative, THEN the system SHALL show no result and explain the reason. |
| RF-24.8 | WHEN the user saves a scenario with a name, the system SHALL persist its parameters, its economic scenario and its results; WHEN the user lists scenarios, the system SHALL show them side by side for comparison; WHEN the user deletes a scenario, the system SHALL remove it. |
| RF-24.9 | The system SHALL display, next to every result, a note stating that the values are estimates based on the chosen parameters and not investment advice. |
| RF-24.10 | The system SHALL offer the economic scenarios Brazil (São Paulo), USA and Custom in the retirement planner (RB-30). |
| RF-24.11 | WHEN the user selects an economic scenario, the system SHALL fill the annual return, the annual inflation, the income-tax rate and the result currency with the values of that scenario. |
| RF-24.12 | WHEN the user edits a parameter filled by an economic scenario, the system SHALL switch the selection to Custom and keep the edited values. |
| RF-24.13 | WHEN the user sets a default economic scenario in the settings, the system SHALL save it as the user's preference. |
| RF-24.14 | WHILE the result currency of the selected scenario differs from the base currency, the system SHALL also show each monetary result in the base currency, converted with the latest PTAX rate. |
| RF-24.15 | The system SHALL show the source and the reference date of the values of the selected economic scenario. |

## Non-functional requirements (RNF)

| ID | Category | Requirement |
|----|----------|-------------|
| RNF-01 | Performance | The system SHALL answer 95% of the requests of the main actions (login, list entries, save a record, load the dashboard) in less than 2 s, with 24 months and 1,000 records per workspace, excluding calls to Central Bank services; a retirement goal calculation SHALL complete in less than 500 ms. |
| RNF-02 | Precision | The system SHALL compute money with exact decimal arithmetic, never binary floating point; store amounts with 2 decimal places and exchange rates with 4; round converted amounts half-to-even to 2 decimal places. |
| RNF-03 | Security | The system SHALL hash passwords with argon2id; require passwords of at least 12 characters different from the e-mail; serve the deployed application only over HTTPS; protect session cookies against CSRF; escape user content against XSS; end sessions after 60 minutes of inactivity or 12 hours after login, whichever comes first; issue a new session identifier at every login and password change. IF 5 failed logins occur for the same e-mail within 15 minutes, THEN the system SHALL block logins for that e-mail for 15 minutes. |
| RNF-04 | Privacy (LGPD) | The system SHALL collect only the e-mail and the data the user enters; SHALL NOT use tracking cookies or third-party analytics; requests to Central Bank services (exchange rates and Focus survey) SHALL contain no personal data. |
| RNF-05 | Usability | The system SHALL meet WCAG 2.1 AA contrast in both themes; the dashboard SHALL show at most 4 indicators, 5 charts and one line of budget and goal alerts; from the dashboard, an income or expense entry SHALL be registrable with at most 3 clicks besides typing; validation messages SHALL appear next to the invalid field. |
| RNF-06 | Compatibility | The system SHALL work on the two latest versions of Chrome, Edge, Firefox and Safari, on screens 360 px wide or larger without horizontal scrolling. |
| RNF-07 | Observability | The system SHALL write structured JSON logs with a request ID and no personal data; expose health and readiness endpoints; expose metrics with request count, error count and latency per route. |
| RNF-08 | Reliability | The system SHALL use a relational database with versioned migrations; the deployed database SHALL have an automated daily backup kept for 7 days; calls to Central Bank services SHALL time out after 5 s without preventing records from being saved or simulations from running with fallback values. |
| RNF-09 | Maintainability | The domain layer SHALL have at least 80% test coverage; lint, type checking and tests SHALL pass in CI before any merge into `main`. |
| RNF-10 | Internationalization | Every interface text SHALL come from translation files; CI SHALL fail if a key is missing in pt-BR or en-US. |

## Business rules (RB)

| ID | Rule | Applied by |
|----|------|------------|
| RB-01 | Amounts of entries, contributions, redemptions and payments, budget limits and goal targets are greater than zero and have at most 2 decimal places. Opening values, valuations and outstanding balances are greater than or equal to zero. The opening cash balance may be negative. | RF-05, RF-06, RF-08, RF-09, RF-10, RF-11, RF-18, RF-21, RF-22, RF-23 |
| RB-02 | Every amount has a currency among BRL, USD and EUR. Movements and valuations of an asset use the asset's currency; payments and snapshots of a liability use the liability's currency. | RF-05, RF-06, RF-09, RF-10, RF-11, RF-13, RF-18 |
| RB-03 | In the alpha, each user owns exactly one personal workspace; every record belongs to exactly one workspace; a user accesses only the records of their own workspace. | RF-01 and every RF |
| RB-04 | Category names are unique per kind within a workspace (case-insensitive, ignoring surrounding spaces) and have 1 to 40 characters. | RF-02, RF-03 |
| RB-05 | A category with linked records cannot be deleted. An archived category cannot be chosen for new records; existing records keep it. | RF-02, RF-04, RF-05, RF-06 |
| RB-06 | Records can only be moved between categories of the same kind. | RF-04 |
| RB-07 | Cash balance at date *t* = opening cash balance + Σ income − Σ expenses − Σ contributions + Σ redemptions − Σ liability principal payments, over records dated up to *t*, converted to the base currency. Interest is already counted as an expense entry. Records with a pending rate are excluded. | RF-05, RF-06, RF-09, RF-10, RF-18, RF-21 |
| RB-08 | Available to invest = cash balance at today's date. A contribution that, converted to the base currency, exceeds it is allowed only after explicit confirmation by the user; the cash balance may then become negative. | RF-09 |
| RB-09 | The current value of an asset is its latest valuation. The opening value creates the first valuation; a contribution adds to the current value, a redemption subtracts from it and a manual update replaces it; each change records a valuation on its date. | RF-08, RF-09, RF-10, RF-11 |
| RB-10 | A redemption cannot exceed the current value of the asset on the redemption date. | RF-10 |
| RB-11 | The outstanding balance of a liability is its latest snapshot. The registration creates the first snapshot; a payment subtracts its principal and a manual update replaces it. The principal cannot exceed the outstanding balance. A liability with zero balance is settled. | RF-18 |
| RB-12 | A liability payment has principal ≥ 0 and interest ≥ 0, with a sum greater than zero. Interest greater than zero generates exactly one expense entry, linked to the payment, in the chosen category (default "Interest"). Deleting the payment deletes that entry. | RF-18 |
| RB-13 | Net worth at date *t* = cash balance(*t*) + Σ asset values(*t*) − Σ liability balances(*t*), in the base currency. Registering an asset opening value or a liability does not change the cash balance. | RF-08, RF-12, RF-18 |
| RB-14 | Conversion uses the PTAX selling rate published by the Central Bank of Brazil for the record date; if no rate was published on that date, the rate of the last previous business day. USD ↔ EUR uses the cross rate through BRL. The rate applied to a record is stored and never changed. Month-end values of assets and liabilities use the month-end rate. | RF-12, RF-13 |
| RB-15 | A record whose rate could not be obtained is saved with a pending rate, excluded from consolidated values and charts until the rate is obtained, and retried at least once per hour. | RF-09, RF-13 |
| RB-16 | On the first access in calendar month *M*, for each active series whose latest entry is in an earlier month, the system generates one entry per missing month up to *M*, with the same amount, currency, category and description, on day = min(original day, last day of the month). | RF-07 |
| RB-17 | Records may have any date, including future dates. A record dated after today is *scheduled*: it counts in period totals and charts of its period, and in the cash balance and net worth only from its date onward (RB-07). | RF-05, RF-06, RF-09, RF-10, RF-18 |
| RB-18 | Savings rate of a period = Σ contributions ÷ Σ income × 100, rounded to 1 decimal place; undefined when Σ income = 0. | RF-15 |
| RB-19 | A password reset link is single-use and expires after 30 minutes; at most 3 reset requests per e-mail per hour are processed. | RF-20 |
| RB-20 | Each workspace has exactly one opening cash balance with a date; it defaults to zero at the workspace creation date. | RF-21 |
| RB-21 | A budget limit belongs to one expense category and is valid from a start month until the next limit of the same category. Spending of a month = Σ expense entries of the category in that month, in the base currency. | RF-22 |
| RB-22 | An asset is linked to at most one goal. Goal progress = Σ current values of linked assets, in the base currency ÷ target amount × 100, rounded to 1 decimal place. | RF-23 |
| RB-23 | Suggested monthly contribution = (target amount − Σ current values of linked assets) ÷ number of months from the current month to the deadline month, inclusive; zero when the goal is achieved. | RF-23 |
| RB-24 | Category order and appearance (icon and color) are defined per kind by the user; new categories go to the end of their kind. | RF-02 |
| RB-25 | Annual rates convert to monthly rates as (1 + annual rate)^(1/12) − 1. Calculations use decimal arithmetic with 28 significant digits; values are rounded half-to-even to 2 decimal places only for display. | RF-24 |
| RB-26 | **Projection.** Starting from the current invested amount *P₀*, for each month *m* of the contribution period: balance = balance × (1 + monthly return) + contribution(*m*), where contribution(*m*) = *C* × (1 + annual inflation)^⌊(*m* − 1) / 12⌋ when inflation adjustment is on, else *C*. Gross accumulated amount *FV* = final balance; total contributed = *P₀* + Σ contributions; income tax = max(*FV* − total contributed, 0) × tax rate; net amount = *FV* − income tax; free spending = net amount ÷ (1 + annual inflation)^years; inflation loss = net amount − free spending. Therefore *FV* = income tax + inflation loss + free spending. | RF-24 |
| RB-27 | **Retirement income.** Real net annual return = (1 + annual return × (1 − tax rate)) ÷ (1 + annual inflation) − 1, converted to monthly by RB-25 (*i*). Perpetual mode: monthly income = free spending × *i*, valid only when *i* > 0. Fixed-period mode over *N* years: monthly income = free spending × *i* ÷ (1 − (1 + *i*)^(−12*N*)), or free spending ÷ 12*N* when *i* = 0. Income is expressed in today's money. | RF-24 |
| RB-28 | **Goal.** Contribution period = retirement year − current year, in years. Required free spending = the capital that produces the desired monthly income under RB-27 (inverse formula). Required monthly contribution = the smallest *C*, rounded up to 2 decimal places, whose projection (RB-26) reaches the required free spending; found by bisection because the result grows with *C*. | RF-24 |
| RB-29 | **Defaults and limits.** Default economic scenario: Brazil (São Paulo); inflation adjustment of contributions on; income mode perpetual. Limits: annual return and annual inflation −10% to 50%; income-tax rate on gains 0% to 27.5%; contribution period and retirement period 1 to 60 years; monthly contribution ≥ 0. | RF-24 |
| RB-30 | **Economic scenarios.** **Brazil (São Paulo):** inflation = median IPC-Fipe expectation for the next 12 months from the Central Bank Focus survey, else the IPCA expectation, else the last value obtained, else 4.5%; annual return = (1 + inflation) × (1 + 5% real return) − 1; income-tax rate 15%; result currency BRL; values updated automatically. **USA:** inflation 2.5%; annual return 7%; income-tax rate 15% (federal long-term capital gains); result currency USD; fixed values shown with source and reference date and reviewed at every release. **Custom:** values defined by the user; result currency = base currency. The current invested amount is converted to the result currency with the latest PTAX rate (RB-14). | RF-24 |

## Appendix A — Default categories

Created at workspace creation in the user's language (RF-03).

| Kind | Default categories (en-US / pt-BR) |
|------|-----------------------------------|
| Income source | Salary / Salário · Rental income / Aluguel · Dividends / Dividendos · Other income / Outras receitas |
| Expense category | Income tax / Imposto de renda · Housing / Moradia · Food / Alimentação · Transportation / Transporte · Health / Saúde · Education / Educação · Leisure / Lazer · Interest / Juros · Other expenses / Outras despesas |
| Investment type | Fixed income (CDB) / Renda fixa (CDB) · Treasury bonds / Tesouro Direto · Stocks / Ações · REITs / FIIs · Funds / Fundos · Crypto / Cripto · Other investments / Outros investimentos |
| Liability type | Mortgage / Financiamento imobiliário · Vehicle financing / Financiamento de veículo · Personal loan / Empréstimo pessoal · Other liabilities / Outras dívidas |

## Appendix B — Category palette

Predefined accessible palette of RF-02.7. The backend stores the token; the frontend maps it to
the icon and to a color that meets WCAG 2.1 AA in both themes (RNF-05).

| Item | Tokens |
|------|--------|
| Colors (12) | `slate` · `red` · `orange` · `amber` · `green` · `teal` · `cyan` · `blue` · `indigo` · `violet` · `pink` · `brown` |
| Icons (24) | `wallet` · `briefcase` · `home` · `building` · `utensils` · `shopping-cart` · `car` · `bus` · `plane` · `heart-pulse` · `graduation-cap` · `gamepad` · `gift` · `receipt` · `landmark` · `percent` · `credit-card` · `coins` · `piggy-bank` · `trending-up` · `chart-pie` · `bitcoin` · `tag` · `more-horizontal` |

A category created without a choice uses `tag` and `slate`. Default categories (Appendix A) are
created with this appearance:

| Kind | Default category: icon, color |
|------|-------------------------------|
| Income source | Salary: `wallet`, `green` · Rental income: `home`, `teal` · Dividends: `coins`, `cyan` · Other income: `more-horizontal`, `slate` |
| Expense category | Income tax: `landmark`, `red` · Housing: `home`, `orange` · Food: `utensils`, `amber` · Transportation: `car`, `blue` · Health: `heart-pulse`, `pink` · Education: `graduation-cap`, `indigo` · Leisure: `gamepad`, `violet` · Interest: `percent`, `brown` · Other expenses: `more-horizontal`, `slate` |
| Investment type | Fixed income (CDB): `piggy-bank`, `green` · Treasury bonds: `landmark`, `blue` · Stocks: `trending-up`, `indigo` · REITs: `building`, `teal` · Funds: `chart-pie`, `violet` · Crypto: `bitcoin`, `amber` · Other investments: `more-horizontal`, `slate` |
| Liability type | Mortgage: `home`, `red` · Vehicle financing: `car`, `orange` · Personal loan: `credit-card`, `pink` · Other liabilities: `more-horizontal`, `slate` |

## Pending

- Use cases (text) — waiting for the course material on use cases.
