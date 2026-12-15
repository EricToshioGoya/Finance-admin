# Architecture Decision Records

Each ADR records one significant decision in one page: context, decision and consequences.
ADRs are immutable once accepted; a new ADR supersedes an old one.

| ADR | Title | Status |
|-----|-------|--------|
| [0001](0001-modular-monolith.md) | Modular monolith with layered modules | Accepted |
| [0002](0002-backend-stack.md) | Backend stack: Python, FastAPI, SQLAlchemy, Alembic | Accepted |
| [0003](0003-postgresql.md) | PostgreSQL as the database | Accepted |
| [0004](0004-money-representation.md) | Money as decimal value object end to end | Accepted |
| [0005](0005-authentication-sessions.md) | Server-side sessions with secure cookies | Accepted |
| [0006](0006-frontend-stack.md) | Frontend stack: React SPA with Tailwind and Recharts | Accepted |
| [0007](0007-central-bank-data.md) | Central Bank data through ports, cache and retries | Accepted |
| [0008](0008-derived-values-on-read.md) | Balances and net worth computed on read | Accepted |
| [0009](0009-deployment.md) | Deployment on free-tier managed services | Accepted |
| [0010](0010-visual-language.md) | Card-based visual language | Accepted |

Template: [0000-template.md](0000-template.md).
