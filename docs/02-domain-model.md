# 02 — Domain Model

Conceptual model of the **Personal** mode (alpha). It describes the business — concepts,
attributes, relationships and rules — and not the database, framework or architecture.
This text is the **source**; the diagram is a **view** of it.

Requirements and rules referenced here: [02-requirements.md](02-requirements.md).

## 1. Classes and responsibilities

### Entities

| Class | Responsibility | Main attributes | Operations (rules) |
|-------|----------------|-----------------|--------------------|
| **User** | Person who accesses the system; holds identity and preferences. | email, language, theme, defaultEconomicScenario | requestPasswordReset() (RB-19) |
| **Workspace** | Financial space that owns every record; consolidates values in the base currency. Type is Personal in the alpha; Business later. | type, baseCurrency, openingCashBalance: Money, openingDate | cashBalance(date) (RB-07), availableToInvest() (RB-08), netWorth(date) (RB-13) |
| **Category** | User-defined classification of a kind: income source, expense category, investment type or liability type. | name, kind, archived, position, icon, color | archive(), moveRecordsTo(category) (RB-04, RB-05, RB-06, RB-24) |
| **Entry** | An income or expense with amount, currency and date; may be scheduled (future). | kind, amount: Money, date, description, appliedRate, rateStatus | isScheduled() (RB-17) |
| **RecurringSeries** | Groups entries that repeat monthly and generates the missing ones. | active | generateUntil(month) (RB-16), stop() |
| **Asset** | An investment position (e.g. "CDB Bank X") of an investment type and currency. | name, currency | currentValue() (RB-09), contribute(), redeem() (RB-10), revalue() |
| **InvestmentMovement** | A contribution to or a redemption from an asset. | kind, amount: Money, date, confirmedAboveAvailable, appliedRate, rateStatus | — |
| **AssetValuation** | The value of an asset on a date; the latest one is the current value. | date, value: Money, reason | — |
| **Liability** | A debt (mortgage, loan) of a liability type and currency. | name, currency, startDate, settled | outstandingBalance() (RB-11), pay() (RB-12), rebalance() |
| **LiabilityPayment** | A payment split into principal and interest. | date, principal: Money, interest: Money | — |
| **LiabilityBalanceSnapshot** | The outstanding balance of a liability on a date. | date, balance: Money, reason | — |
| **Budget** | Monthly spending limit of an expense category, valid from a start month. | monthlyLimit: Money, validFrom | spent(month), usage(month) (RB-21) |
| **Goal** | Financial target with optional deadline, measured by linked assets. | name, targetAmount: Money, deadline, status, archived | progress() (RB-22), suggestedMonthlyContribution() (RB-23) |
| **RetirementScenario** | A retirement simulation (projection or goal) with its parameters and results; may be saved for comparison. | name, mode, initialAmount: Money, monthlyContribution: Money, contributionYears, retirementYear, desiredMonthlyIncome: Money, annualReturn, annualInflation, taxRate, adjustContributions, incomeMode, retirementYears | project() (RB-25, RB-26), monthlyIncome() (RB-27), requiredContribution() (RB-28) |
| **EconomicScenario** | Set of economic assumptions (inflation, return, income tax, result currency) used by retirement simulations: Brazil (São Paulo), USA or Custom (shared reference data). | code, resultCurrency, inflationSource, realReturn, nominalReturn, taxRate, source, referenceDate | inflation(), annualReturn() (RB-30) |
| **ExchangeRate** | Official PTAX selling rate of a currency on a business day (shared reference data). | currency, date, sellingRate | rateFor(currency, date) (RB-14) |

### Value objects

| Value object | Meaning | Rules |
|--------------|---------|-------|
| **Money** | Amount plus ISO 4217 currency (BRL, USD, EUR). Immutable; exact decimal. | RB-01, RB-02, RNF-02 |
| **Period** | A month or a range of months used to filter and aggregate. | RF-16 |

## 2. Relationships and multiplicities

Read as "1 *A* has *n* *B*". Composition (◆) means the part does not exist without the whole.

| # | Relationship | Multiplicity | Rule / note |
|---|--------------|--------------|-------------|
| 1 | User **owns** Workspace | 1 User — 1 Workspace | RB-03. Becomes 1 — 1..* with Business mode. |
| 2 | Workspace ◆ Category | 1 — 0..* | Default set created with the workspace (RF-03). |
| 3 | Workspace ◆ Entry | 1 — 0..* | |
| 4 | Workspace ◆ RecurringSeries | 1 — 0..* | |
| 5 | Workspace ◆ Asset | 1 — 0..* | |
| 6 | Workspace ◆ Liability | 1 — 0..* | |
| 7 | Workspace ◆ Budget | 1 — 0..* | |
| 8 | Workspace ◆ Goal | 1 — 0..* | |
| 8a | Workspace ◆ RetirementScenario | 1 — 0..* | Only saved scenarios persist (RF-24.8). |
| 8b | RetirementScenario **is based on** EconomicScenario | 0..* RetirementScenario — 1 EconomicScenario | RB-30. |
| 8c | User **prefers** EconomicScenario | 0..* User — 1 EconomicScenario | Default preselection (RF-24.13). |
| 9 | Category **classifies** Entry | 1 Category — 0..* Entry; each Entry has exactly 1 Category | Kind must match: income source ↔ income, expense category ↔ expense. |
| 10 | Category **types** Asset | 1 — 0..*; each Asset has exactly 1 investment type | |
| 11 | Category **types** Liability | 1 — 0..*; each Liability has exactly 1 liability type | |
| 12 | Category **is limited by** Budget | 1 expense category — 0..* Budget (one per start month) | RB-21. |
| 13 | RecurringSeries **generates** Entry | 1 series — 1..* Entry; each Entry belongs to 0..1 series | RB-16. |
| 14 | Asset ◆ InvestmentMovement | 1 — 0..* | RB-08, RB-10. |
| 15 | Asset ◆ AssetValuation | 1 — 1..* | At least the opening valuation (RB-09). |
| 16 | Liability ◆ LiabilityPayment | 1 — 0..* | RB-11. |
| 17 | Liability ◆ LiabilityBalanceSnapshot | 1 — 1..* | At least the opening snapshot (RB-11). |
| 18 | LiabilityPayment **records interest as** Entry | 1 payment — 0..1 Entry | Entry exists only when interest > 0 (RB-12). |
| 19 | Goal **is measured by** Asset | 1 Goal — 0..* Asset; each Asset belongs to 0..1 Goal | RB-22. |
| 20 | Money **is converted with** ExchangeRate | dependency | RB-14, RB-15. |

## 3. Diagram (view)

Exported image: [`uml/domain-v1.png`](uml/domain-v1.png).

```mermaid
classDiagram
    direction LR
    class User {
        email
        language
        theme
        requestPasswordReset()
    }
    class Workspace {
        type
        baseCurrency
        openingCashBalance: Money
        openingDate
        cashBalance(date) Money
        availableToInvest() Money
        netWorth(date) Money
    }
    class Category {
        name
        kind
        archived
        position
        icon
        color
        archive()
        moveRecordsTo(category)
    }
    class Entry {
        kind
        amount: Money
        date
        description
        rateStatus
        isScheduled() bool
    }
    class RecurringSeries {
        active
        generateUntil(month)
        stop()
    }
    class Asset {
        name
        currency
        currentValue() Money
        contribute(amount, date)
        redeem(amount, date)
        revalue(value, date)
    }
    class InvestmentMovement {
        kind
        amount: Money
        date
        confirmedAboveAvailable
    }
    class AssetValuation {
        date
        value: Money
        reason
    }
    class Liability {
        name
        currency
        startDate
        settled
        outstandingBalance() Money
        pay(principal, interest, date)
        rebalance(balance, date)
    }
    class LiabilityPayment {
        date
        principal: Money
        interest: Money
    }
    class LiabilityBalanceSnapshot {
        date
        balance: Money
        reason
    }
    class Budget {
        monthlyLimit: Money
        validFrom
        spent(month) Money
        usage(month)
    }
    class Goal {
        name
        targetAmount: Money
        deadline
        status
        progress()
        suggestedMonthlyContribution() Money
    }
    class RetirementScenario {
        name
        mode
        initialAmount: Money
        monthlyContribution: Money
        annualReturn
        annualInflation
        taxRate
        incomeMode
        project()
        monthlyIncome() Money
        requiredContribution() Money
    }
    class EconomicScenario {
        code
        resultCurrency
        inflationSource
        realReturn
        taxRate
        source
        referenceDate
        inflation()
        annualReturn()
    }
    class ExchangeRate {
        currency
        date
        sellingRate
    }
    class Money {
        <<value object>>
        amount
        currency
    }

    User "1" -- "1" Workspace : owns
    Workspace "1" *-- "0..*" Category
    Workspace "1" *-- "0..*" Entry
    Workspace "1" *-- "0..*" RecurringSeries
    Workspace "1" *-- "0..*" Asset
    Workspace "1" *-- "0..*" Liability
    Workspace "1" *-- "0..*" Budget
    Workspace "1" *-- "0..*" Goal
    Workspace "1" *-- "0..*" RetirementScenario
    RetirementScenario "0..*" -- "1" EconomicScenario : based on
    User "0..*" -- "1" EconomicScenario : prefers
    Category "1" -- "0..*" Entry : classifies
    Category "1" -- "0..*" Asset : types
    Category "1" -- "0..*" Liability : types
    Category "1" -- "0..*" Budget : limited by
    RecurringSeries "0..1" -- "1..*" Entry : generates
    Asset "1" *-- "0..*" InvestmentMovement
    Asset "1" *-- "1..*" AssetValuation
    Liability "1" *-- "0..*" LiabilityPayment
    Liability "1" *-- "1..*" LiabilityBalanceSnapshot
    LiabilityPayment "1" -- "0..1" Entry : interest
    Goal "0..1" -- "0..*" Asset : measured by
    Money ..> ExchangeRate : converted with
```

## 4. Business rules in the model

| Rule | Where it lives |
|------|----------------|
| RB-01, RB-02 | Money (positive amounts, 2 decimals, allowed currencies); Asset and Liability enforce their own currency on movements, valuations, payments and snapshots. |
| RB-03 | Workspace owns every record; every query is scoped by workspace. |
| RB-04, RB-05, RB-06, RB-24 | Category (unique name per kind, archive instead of delete, move only within kind, order and appearance). |
| RB-07, RB-08, RB-13, RB-20 | Workspace.cashBalance(), availableToInvest(), netWorth(); opening cash balance. |
| RB-09, RB-10 | Asset.contribute(), redeem(), revalue() create AssetValuation records. |
| RB-11, RB-12 | Liability.pay(), rebalance() create snapshots; interest creates one Entry. |
| RB-14, RB-15 | ExchangeRate lookup with previous-business-day fallback; Entry and InvestmentMovement keep appliedRate and rateStatus. |
| RB-16 | RecurringSeries.generateUntil(). |
| RB-17 | Entry.isScheduled(); balances consider dates up to *t*. |
| RB-18 | Savings rate computed over a Period from Entry and InvestmentMovement. |
| RB-19 | User.requestPasswordReset(). |
| RB-21 | Budget.spent(), usage(). |
| RB-22, RB-23 | Goal.progress(), suggestedMonthlyContribution(); an Asset belongs to at most one Goal. |
| RB-25 to RB-29 | RetirementScenario.project(), monthlyIncome(), requiredContribution(); initial amount defaults to the sum of Asset current values. |
| RB-30 | EconomicScenario.inflation(), annualReturn() supply the default parameters; Custom is user-defined. |

## 5. Traceability: requirement → class → backlog

Tests reference clause IDs (e.g. `test_rf_09_3_contribution_above_available_requires_confirmation`);
they are added in Phase 4 with each slice.

| Requirements | Rules | Classes | Issue |
|--------------|-------|---------|-------|
| RF-01, RF-20 | RB-03, RB-19 | User, Workspace | [#36](https://github.com/EricToshioGoya/Finance-admin/issues/36) S1 |
| RF-02, RF-03, RF-04 | RB-04, RB-05, RB-06, RB-24 | Category | [#37](https://github.com/EricToshioGoya/Finance-admin/issues/37) S2 |
| RF-05, RF-06 | RB-01, RB-02, RB-17 | Entry, Category, Money | [#38](https://github.com/EricToshioGoya/Finance-admin/issues/38) S3 |
| RF-07 | RB-16 | RecurringSeries, Entry | [#39](https://github.com/EricToshioGoya/Finance-admin/issues/39) S4 |
| RF-21 | RB-07, RB-20 | Workspace, Entry | [#40](https://github.com/EricToshioGoya/Finance-admin/issues/40) S5 |
| RF-08, RF-09, RF-10, RF-11 | RB-08, RB-09, RB-10 | Asset, InvestmentMovement, AssetValuation | [#41](https://github.com/EricToshioGoya/Finance-admin/issues/41) S6 |
| RF-18 | RB-11, RB-12, RB-13 | Liability, LiabilityPayment, LiabilityBalanceSnapshot, Entry | [#16](https://github.com/EricToshioGoya/Finance-admin/issues/16) S7 |
| RF-13 | RB-14, RB-15 | Money, ExchangeRate | [#42](https://github.com/EricToshioGoya/Finance-admin/issues/42) S8 |
| RF-12 | RB-13 | Workspace, Asset, Liability | [#43](https://github.com/EricToshioGoya/Finance-admin/issues/43) S9 |
| RF-14, RF-15, RF-16 | RB-18 | Period, Entry, InvestmentMovement | [#44](https://github.com/EricToshioGoya/Finance-admin/issues/44) S10 |
| RF-17 | — | User | [#45](https://github.com/EricToshioGoya/Finance-admin/issues/45) S11 |
| RF-19 | — | User | [#17](https://github.com/EricToshioGoya/Finance-admin/issues/17) S12 |
| RF-22 | RB-21 | Budget, Category, Entry | [#7](https://github.com/EricToshioGoya/Finance-admin/issues/7) S14 |
| RF-23 | RB-22, RB-23 | Goal, Asset | [#8](https://github.com/EricToshioGoya/Finance-admin/issues/8) S15 |
| RF-24 | RB-25 to RB-30 | RetirementScenario, EconomicScenario, Workspace, Asset | [#49](https://github.com/EricToshioGoya/Finance-admin/issues/49) S16 |
| RNF-07 | — | — | [#29](https://github.com/EricToshioGoya/Finance-admin/issues/29) S13 |
| RNF-01 | — | — | [#46](https://github.com/EricToshioGoya/Finance-admin/issues/46) |
| RNF-03, RNF-04 | — | — | [#47](https://github.com/EricToshioGoya/Finance-admin/issues/47) |

## 6. Quality checklist (week 3)

| Check | Status |
|-------|--------|
| Each class has one clear responsibility | ✔ Section 1 |
| Critical relationships have multiplicity | ✔ Section 2 |
| Business rules appear as constraints or operations | ✔ Section 4 |
| Nothing technical in the domain (no controller, table, screen) | ✔ |
| Diagram fits one page and covers only the alpha | ✔ Personal mode only |

## Glossary

Vocabulary used in code, docs and UI. pt-BR terms are the interface translations.

| Term (en-US) | pt-BR | Definition |
|--------------|-------|------------|
| Workspace | Espaço | Financial space that owns all records of a user (Personal in the alpha). |
| Base currency | Moeda base | Currency in which consolidated values are shown (BRL, USD or EUR). |
| Entry | Lançamento | An income or an expense. |
| Income source | Fonte de renda | Category kind for income (e.g. Salary). |
| Expense category | Categoria de gasto | Category kind for expenses (e.g. Food). |
| Investment type | Tipo de investimento | Category kind for assets (e.g. Stocks). |
| Liability type | Tipo de dívida | Category kind for liabilities (e.g. Mortgage). |
| Archived category | Categoria arquivada | Category hidden from new records but kept on existing ones. |
| Scheduled entry | Lançamento agendado | Entry dated after today. |
| Recurring series | Série recorrente | Entries repeated monthly until stopped. |
| Asset | Ativo | An investment position, e.g. "CDB Bank X". |
| Contribution | Aporte | Money moved from the cash balance into an asset. |
| Redemption | Resgate | Money moved from an asset back to the cash balance. |
| Valuation | Avaliação | Value of an asset on a date. |
| Current value | Valor atual | Latest valuation of an asset. |
| Liability | Dívida | A debt such as a mortgage or loan. |
| Outstanding balance | Saldo devedor | Amount still owed on a liability. |
| Principal | Amortização | Part of a payment that reduces the outstanding balance. |
| Interest | Juros | Part of a payment that is a cost; recorded as an expense. |
| Settled | Quitada | Liability with zero outstanding balance. |
| Opening cash balance | Saldo inicial | Cash the user had before using the system. |
| Cash balance | Saldo em conta | Money not invested, per RB-07. |
| Available to invest | Disponível para investir | Cash balance today (RB-08). |
| Net worth | Patrimônio líquido | Cash balance + assets − liabilities (RB-13). |
| Budget | Orçamento | Monthly spending limit of an expense category. |
| Goal | Meta | Financial target measured by linked assets. |
| Savings rate | Taxa de poupança | Contributions ÷ income of a period (RB-18). |
| PTAX | PTAX | Official exchange rate published by the Central Bank of Brazil. |
| Pending rate | Câmbio pendente | Record whose exchange rate could not be obtained yet (RB-15). |
| Period | Período | A month or a range of months. |
| Retirement scenario | Cenário de aposentadoria | A saved retirement simulation (projection or goal). |
| Free spending | Gasto livre | Accumulated amount after income tax and inflation, in today's money (RB-26). |
| Inflation loss | Perda inflacionária | Purchasing power lost to inflation until retirement (RB-26). |
| Real net return | Retorno real líquido | Return after income tax and inflation (RB-27). |
| Economic scenario | Cenário econômico | Set of economic assumptions for retirement simulations: Brazil (São Paulo), USA or Custom (RB-30). |
| Perpetual income | Renda perpétua | Monthly income that preserves the capital in real terms (RB-27). |
