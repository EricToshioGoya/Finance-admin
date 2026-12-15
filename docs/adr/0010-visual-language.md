# ADR-0010: Card-based visual language

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

The product owner chose a visual reference: a personal finance dashboard with white rounded
cards on a light gray background, KPI cards with pastel icon tiles, an indigo accent, a header
with a brand tile and a dark-theme button. The first screens used a plain style that does not
match it. The dashboard (S10), budgets (S14) and goals (S15) will need the same building blocks.
The interface must stay clean (constitution rule 9), accessible (RNF-05, WCAG 2.1 AA in both
themes) and work under a CSP without inline styles or external hosts (SEC-10).

## Options considered

1. **Keep the plain style** and adapt it screen by screen. No upfront cost, but each screen
   would solve the same problems differently.
2. **A component library** (e.g. a ready-made dashboard kit). Fast to start, but it adds a large
   dependency and its own look, and its contrast and CSP behavior must be audited.
3. **Own tokens and a few shared components on Tailwind.** The reference is reproduced with CSS
   variables and five small components; no new runtime dependency besides a self-hosted font.

## Decision

Option 3. The tokens, components and rules are described in
[03-ui-guidelines.md](../03-ui-guidelines.md). The Inter font is bundled from npm
(`@fontsource-variable/inter`), so the CSP keeps `default-src 'self'`.

## Consequences

- Easier: new screens reuse `Card`, `StatCard`, `PageHeader`, `SegmentedTabs` and the control
  style; the dashboard charts get a ready frame.
- Harder: color choices must keep AA contrast in both themes; the axe checks in the end-to-end
  suite guard this.
- The visual reference is a style, not content: a card appears only when it shows real data.
