# Reporting visuals and data contracts

All components use the existing card envelope (`id`, `type`, `title`, `grid`, `sources`). Geometry is SVG-native, fonts are embedded, and no chart library or network request is needed. Numeric fields must be finite JSON numbers, not formatted strings. Arrays remain in authored order except the existing milestone timeline, which sorts dates. Start with the sample JSONs; spans below are starting points, not capacity promises.

| Type | Recommended use | Typical span |
| --- | --- | --- |
| `trend` | Current KPI, previous-period delta and date-proportional history | 6 × 4; compact 6 × 3 |
| `target` | Actual vs target, with baseline/expected-by-date markers | 6 × 3–4 |
| `comparison` | Same metric measured before and after a change | 6 × 3–4 |
| `health` | Schedule, scope and quality assessed independently | 12 × 3 for two projects |
| `delivery` | Commitments, delivered commitments, carryover, unplanned delivery | 6 × 3–4 |
| `roadmap` | Parallel workstreams on a real calendar scale | 12 × 4 |
| `risks` | Risks and decisions with impact, owner, action and deadline | 6 × 4 for two items |
| `scorecard` | Several outcomes with their own units and targets | 6 × 6 for two objectives |
| `summary` | Two to four facts that orient an executive reader | 12 × 2; taller for long detail |
| `workflow` | SVG before/after process illustration for a feature | 8 × 4 |
| `heatmap` | Repeated observations across teams, services or periods | 6 × 4 for 3 × 4 cells |
| `waterfall` | Explain a net change through additive contributors | 6 × 4 for five bars |

## Trend

Required: `current`, `previous`, `previous_period`, `unit`, `direction` (`up`, `down`, `neutral`), and `series: [{date, value}]`. Dates must be unique, increasing ISO dates. The last sample must equal `current`. Set absent observations to `null`; gaps break the line instead of becoming zeros. Points are positioned by actual elapsed calendar days. Each observed point has a title with its date/value.

Optional `domain: [min, max]` fixes the scale across reports and must include every observation. Otherwise the range follows the observations, expanding flat series by ±1; the range is printed explicitly. Optional `delta_unit` labels the **absolute subtraction** `current - previous`, e.g. `%` values use `delta_unit: "pp"`. It does not calculate relative percentage change. Improvement is based on the supplied direction, never inferred from “up.” Use `neutral` for metrics without a good/bad direction.

`variant` can be `compact`, `standard` (default) or `expanded`. This changes headline size and chart height, preserving dates, delta and scale labels. The same variants are available for the original `metric` component; a compact metric can fit a 6 × 2 tile with concise copy. Other components reject nonstandard variants.

## Target and scorecard

A target requires `actual`, `target`, `unit`, `direction` (`up` or `down`) and `domain: [min,max]`. Optional `baseline` is drawn as a circle; `expected` is a dashed marker and requires an ISO `as_of` date. Every numeric marker must fit the explicit domain. The solid marker is the target; the filled bar ends at the actual value. The printed domain makes nonzero scales explicit. “Target met” compares the actual against the target using the chosen direction; it does not assert schedule health.

`scorecard` takes `items`, each containing `label` plus the target fields; `baseline` is required in each objective. Do not average objectives with different units into an unsupported “overall percent complete.” Add a trend tile if historical observations matter; a baseline alone is not a trend.

## Comparison

Required: numeric `before`, `after`; `unit`; `before_label`, `after_label`; `before_period`, `after_period`. Displays two headline values and their signed absolute difference. Use matching definitions, populations and aggregation methods. For qualitative changes, use `workflow` rather than forcing words into numeric fields.

## Health

`items: [{label, schedule, scope, quality, owner, milestone}]`. Health fields accept `on-track`, `at-risk`, `off-track`, `unknown`. Each state has a word and a distinguishable mark (filled circle, diamond, cross, dashed circle), including in Signal. Write a concise dated next milestone. Assess states from source evidence; completion counts do not automatically establish delivery health.

## Delivery

Required nonnegative integer counts: `planned`, `delivered`, `unplanned`, plus `unit`. `delivered` counts completed **original commitments only**, never more than `planned`. `unplanned` counts additional completed work. Carryover is calculated as `planned - delivered`. Total completed is `delivered + unplanned`; keep that definition consistent in summary tiles. All bars share a zero-based scale. Do not mix effort points and item counts.

## Roadmap

`start`, `end`, `as_of` are ISO dates defining the displayed window and cutoff. `items: [{label, start, end, milestones?: [{date,label}]}]` defines workstreams. Lane dates must be within the window; milestones must be within their lane. Bars and diamonds use calendar-proportional positions. A dashed vertical line marks `as_of`; it may be a reporting cutoff rather than today's date. Every lane lists its start/end and milestone dates explicitly. Durations are elapsed time between endpoints; same-day events have a minimum visible bar width.

Unlike the original `timeline`, which uses equal ordinal spacing for narrative milestones, this component is suitable for comparing actual intervals and overlapping work.

## Risks and decisions

`items: [{kind, impact, label, action, owner, due}]`. `kind` is `risk` or `decision`; `impact` is `high`, `medium`, `low`; `due` is an ISO date. Supply the intended action, not only a problem description. Order rows by attention needed. Impact alone is not a probability-weighted risk score; the renderer does not invent one or silently rank items.

## Summary and workflow

`summary` accepts one to four `items: [{label,value,detail}]`, all text. Aim for short headline values and grounded detail. Values are curated facts, not auto-aggregations. Reconcile them with the evidence tiles (for example, 24 committed + 3 unplanned = 27 delivered).

`workflow` takes `before` and `after`, each two to four short step labels, plus an `outcome` sentence. It renders editable boxes and connectors. Use it as a visual feature spotlight; describe the measured or qualitative benefit without asserting an unsupported numeric saving. Steps can be consolidated only if their meaning survives.

## Heatmap and waterfall

`heatmap`: `unit`, numeric `domain`, `columns: [label]`, `rows: [{label, values: [number|null]}]`. Every row must match the columns and numeric observations must fit the domain. Intensity increases with value. Exact values stay printed; `—` means missing and zero is explicitly `0`. Grayscale works without a red/green scale. Use a stable domain across recurring reports.

`waterfall`: `start`, `end`, `start_label`, `end_label`, `unit`, `changes: [{label,value}]`. Changes are signed additive values. The renderer rejects totals that do not reconcile within floating-point tolerance. Start/end bars anchor at zero; intermediate bars connect cumulative positions. Signed labels and connectors explain increases and decreases without relying on color. Use only with a genuine additive breakdown, not independent percentages.

## Refinements to existing components

- `projects.items[]` can include `previous_done` and `previous_period`. A vertical marker shows the prior count against the **same current total**. Omit the marker if scope or denominator changed; explain that change separately.
- `timeline.items[]` can include `new: true`, adding a visible `NEW` label. Define the comparison period in the report. “New” means newly reported, not necessarily completed.
- `metric.variant` adjusts headline scale for compact, standard and expanded roles. It never hides supporting context.
- Stable chart domains, recurring card IDs and retained layouts are authoring conventions, documented in [report-planning.md](report-planning.md). They are not guessed by the renderer.
