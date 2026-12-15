# UI guidelines

Visual language of Finance Admin ([ADR-0010](adr/0010-visual-language.md)). It applies to every
screen and to the charts of the dashboard (S10), budgets (S14) and goals (S15).

## 1. Principles

1. **Real data only.** A card, chart or badge appears only when it shows data the API returns
   (constitution rule 9). No sample numbers, no decorative KPIs.
2. **One subject per card.** A card has a short title, an optional one-line subtitle and one
   kind of content (a KPI, a list, a chart or a form).
3. **Accessible in both themes.** Text keeps 4.5:1 contrast and icons and borders 3:1 (RNF-05).
   Color never carries meaning alone: amounts keep their sign or label, and tabs keep
   `aria-selected`.
4. **No arithmetic in the UI.** Totals and rates come from the API; the UI only formats them
   with `Intl` (constitution, frontend standards).

## 2. Tokens

Defined in `src/frontend/src/index.css` as CSS variables, redefined for `[data-theme="dark"]`,
and exposed to Tailwind as colors.

| Token | Use | Light | Dark |
|-------|-----|-------|------|
| `bg` | Page background | `#f3f5fa` | `#050608` |
| `surface` | Cards, header, dialogs | `#ffffff` | `#0f1219` |
| `subtle` | Segmented control track, hover | `#eef1f7` | `#171b25` |
| `text` | Main text | `#0f172a` | `#e7eaf3` |
| `muted` | Secondary text, labels | `#545e72` | `#a0a9bd` |
| `border` | Card and control borders | `#e3e7ef` | `#222836` |
| `accent` | Primary action, active navigation | `#4f46e5` | `#8b93f8` |
| `success` / `danger` | Income amounts / errors | `#15803d` / `#b91c1c` | `#4ade80` / `#f87171` |
| `ink` | Theme button | `#0f172a` | `#e7eaf3` |
| `shadow-card` | Card elevation | soft, two layers | darker |

Shape: cards `rounded-2xl`, controls and buttons `rounded-lg`, icon tiles `rounded-xl`.
Type: Inter (self-hosted); page titles `text-2xl font-bold`, KPI values `text-3xl font-bold
tabular-nums`, labels `text-xs font-semibold uppercase`.

## 3. Components

All in `src/frontend/src/shared/ui/`.

| Component | Purpose |
|-----------|---------|
| `Card` | Rounded panel with optional title, subtitle and action. |
| `StatCard` | KPI: label, value, optional hint and a pastel icon tile (`tones.ts`). |
| `PageHeader` | Page title, one-line description and the page's main action. |
| `SegmentedTabs` | Tabs drawn as a segmented control, keeping the ARIA tab pattern. |
| `ActionButton`, `Button`, `SecondaryButton`, `IconButton` | Main action, form submit, secondary and row actions. |
| `CONTROL` (`form.ts`) | Shared class of inputs and selects. |
| `Brand` | Gradient brand tile, product name and tagline. |

## 4. Layout

- Header: brand on the left, navigation in the middle (pills with icons, below the brand on
  phones), language flags, theme button and logout on the right.
- Content: `max-w-7xl`, page header first, then a filter card when the page has filters, then
  KPI cards in a responsive grid, then lists or charts.
- Phones: one column, full-width controls, the brand name hidden in the signed-in header.

## 5. Charts (S10 onwards)

Charts sit in a `Card` with a numbered title and a subtitle, as in the reference. Series use the
category colors of S2; income uses `success` and expenses the category colors. Every chart has a
text alternative (table or summary) for screen readers (RNF-05).
