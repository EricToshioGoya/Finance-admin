# ADR-0006: Frontend stack: React SPA with Tailwind and Recharts

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

The interface must be clean (RNF-05), bilingual with instant switching (RF-17), themeable
(RF-19), responsive (RNF-06) and chart-heavy (RF-14, RF-24.4).

## Options considered

1. **Server-rendered templates** — simple; poor fit for dynamic charts and instant language switch.
2. **Next.js** — SSR features not needed; adds a Node server to host.
3. **React + TypeScript + Vite SPA** with Tailwind, Recharts, TanStack Query, React Router and
   react-i18next — static hosting, typed API client generated from OpenAPI.

## Decision

Option 3, approved in the project plan. The backend sends error codes; all sentences live in
`en-US.json` and `pt-BR.json`.

## Consequences

- Easier: static deploy, charts, theme via CSS variables, i18n key check in CI (RNF-10).
- Harder: SEO is irrelevant here; initial bundle must be kept small (code splitting per feature).
