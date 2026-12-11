# Roadmap

Releases and the ideas assigned to each. All items below were approved by the product owner;
the order inside each release is decided when the release is planned.

## How ideas flow

1. A new idea becomes a GitHub issue labeled `idea` (problem, proposal, release).
2. The product owner approves it and assigns a release below.
3. Approved ideas follow the normal workflow: EARS spec → plan → tasks → `feature/<id>-…` branch → PR.

## Alpha — Personal mode (in progress)

Scope defined in [01-vision.md § 6](01-vision.md#6-scope-of-the-alpha): income, expenses,
editable categories, investments guided by the available-to-invest amount, redemptions,
net worth, BRL/USD/EUR, dashboard with 5 charts, savings rate, pt-BR/en-US.

Added to the alpha from the idea backlog:

| Idea | Issue |
|------|-------|
| Budgets per category with alerts | [#7](https://github.com/EricToshioGoya/Finance-admin/issues/7) |
| Financial goals (e.g. emergency fund) | [#8](https://github.com/EricToshioGoya/Finance-admin/issues/8) |
| Retirement planner (projection and goal) | [#49](https://github.com/EricToshioGoya/Finance-admin/issues/49) |
| Liabilities (loans and financing) | [#16](https://github.com/EricToshioGoya/Finance-admin/issues/16) |
| Dark mode | [#17](https://github.com/EricToshioGoya/Finance-admin/issues/17) |
| Observability (structured logs, metrics, health check) | [#29](https://github.com/EricToshioGoya/Finance-admin/issues/29) |

## Beta

### Product

| Idea | Issue |
|------|-------|
| Month-over-month comparison | [#18](https://github.com/EricToshioGoya/Finance-admin/issues/18) |
| Free tags across categories | [#19](https://github.com/EricToshioGoya/Finance-admin/issues/19) |
| Guided onboarding | [#20](https://github.com/EricToshioGoya/Finance-admin/issues/20) |

### Investments

| Idea | Issue |
|------|-------|
| Portfolio return (XIRR / TWR) | [#21](https://github.com/EricToshioGoya/Finance-admin/issues/21) |
| Benchmark against CDI and IPCA | [#22](https://github.com/EricToshioGoya/Finance-admin/issues/22) |
| Target allocation and rebalancing | [#23](https://github.com/EricToshioGoya/Finance-admin/issues/23) |

### Data

| Idea | Issue |
|------|-------|
| Statement import (CSV / OFX) | [#9](https://github.com/EricToshioGoya/Finance-admin/issues/9) |
| Report export | [#10](https://github.com/EricToshioGoya/Finance-admin/issues/10) |
| Anomalous spending detection (ML) | [#26](https://github.com/EricToshioGoya/Finance-admin/issues/26) |

### Engineering and security

| Idea | Issue |
|------|-------|
| Audit log | [#30](https://github.com/EricToshioGoya/Finance-admin/issues/30) |
| Two-factor authentication (TOTP) | [#31](https://github.com/EricToshioGoya/Finance-admin/issues/31) |
| LGPD: account data export and deletion | [#32](https://github.com/EricToshioGoya/Finance-admin/issues/32) |

## After the alpha — Business mode (scope pending)

| Idea | Issue |
|------|-------|
| Business mode | [#13](https://github.com/EricToshioGoya/Finance-admin/issues/13) |

## Future

| Idea | Issue |
|------|-------|
| Market quotes and automatic profitability | [#11](https://github.com/EricToshioGoya/Finance-admin/issues/11) |
| Net worth projection (compound interest and scenarios) | [#12](https://github.com/EricToshioGoya/Finance-admin/issues/12) |
| Monte Carlo simulation (financial independence) | [#24](https://github.com/EricToshioGoya/Finance-admin/issues/24) |
| Portfolio risk metrics — depends on #11 | [#25](https://github.com/EricToshioGoya/Finance-admin/issues/25) |
| Next-month expense forecast | [#27](https://github.com/EricToshioGoya/Finance-admin/issues/27) |
| Automatic categorization (ML) — depends on #9 | [#28](https://github.com/EricToshioGoya/Finance-admin/issues/28) |
