# ADR-0001: Modular monolith with layered modules

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

The alpha has eight cohesive areas (identity, categories, ledger, investments, liabilities,
planning, fx, reporting), one developer and a free-hosting constraint. Business rules must be
testable without a database (RNF-09) and the Business mode will reuse most of the domain.

## Options considered

1. **Microservices** — independent deploys; but network calls, distributed transactions and
   operational cost far beyond a solo alpha.
2. **Single unstructured application** — fastest start; rules leak into routes, tests need the
   database, Business mode becomes a rewrite.
3. **Modular monolith** with `domain / application / infrastructure / api` layers per module —
   one deploy, clear boundaries, domain testable in isolation.

## Decision

Option 3. Modules talk only through application services; the domain layer has no framework
or I/O imports.

## Consequences

- Easier: unit tests of every RB without I/O; one transaction per use case; one deploy.
- Harder: discipline to respect boundaries — enforced with an import-linter contract in CI.
- A module can still be extracted later if one ever needs independent scaling.
