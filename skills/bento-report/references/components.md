# Report data and components

The renderer takes curated UTF-8 JSON. Extraction from PDF, Word, Markdown, spreadsheets or other documents is the agent's task, using the tools available in the current environment. Preserve a simple JSON file alongside the SVG so the report can be regenerated.

## Report envelope

```json
{
  "title": "November product update",
  "period": "November 2026",
  "edition": "Product & engineering",
  "summary": "A one-line synthesis grounded in the supplied material.",
  "demo": false,
  "motion": "subtle",
  "footer": "Prepared from the November release notes and project tracker.",
  "sources": [
    {"id": "release-notes", "label": "November release notes", "locator": "Workspace section"}
  ],
  "cards": []
}
```

`title`, `period`, `summary` and a nonempty `cards` list are required. Source IDs are unique. Every card requires `id`, `type`, `title`, `grid` and nonempty `sources`. Card IDs are unique lowercase identifiers (`project-pulse`); grid is `[column, row, columnSpan, rowSpan]`, within 12 columns, minimum span three. Cards may not overlap. Optional `eyebrow` replaces the type label. Themes now provide distinct treatments by component; the legacy `tone` field remains accepted, but component-specific theme treatments take precedence. `motion` is `subtle` (default) or `off`.

Keep `summary` to one line at report width. Dates used in timelines are ISO `YYYY-MM-DD`; task due text can be a date or explicit wording such as “Not scheduled.” Do not silently change the reporting period to fit available data.

## Component catalog

For trends, target bars, comparisons, health matrices, delivery, roadmaps, risks, scorecards, summary strips, workflow illustrations, heatmaps and waterfalls, see [report-visuals.md](report-visuals.md). Choose the visual after analyzing data availability with [report-planning.md](report-planning.md).

| Type | Data fields | Useful default span | Purpose |
| --- | --- | --- | --- |
| `hero` | `body`, `stats: [{value, label}]` (1–4) | 8 × 3 | Overall stats and the month's central result |
| `metric` | `value`, `label`, optional `context` | 4 × 3 | One large number; put denominator/baseline in context |
| `timeline` | `items: [{date, label, detail?}]`, `layout: "vertical"` or `"horizontal"` | 6 × 3 / 12 × 3 | Connected milestones with prominent dates and optional captions |
| `tasks` | `items: [{label, status, owner?, due?}]` | 5 × 3 | Actions, ownership and priorities |
| `projects` | `items: [{label, status, done, total}]` | 6 × 3 | Per-project task counts and computed progress bars |
| `table` | `columns`, `rows`, optional `widths` | 7 × 3 | Condensed release ledger, comparisons or status inventory |
| `feature` | `body`, optional `highlights: [text]` | 8 × 3 | New feature, user benefit and availability |
| `callout` | `body`, optional `footer` | 4 × 3 | Decision, risk, dependency or next step |

Spans are starting points, not capacity guarantees. Long text, extra rows or detailed timeline entries require more rows or a wider tile. No component silently discards content.

## Semantics

- Supported task/project statuses: `done`, `active`, `blocked`, `planned`. Rendered labels are Done, In progress, Blocked and Planned. Use both words and color so meaning survives grayscale and color-vision differences.
- Project `done` and `total` are integer task counts, with `0 <= done <= total` and `total > 0`. Bars reflect completed-task count, not effort, elapsed time or business value. Use a callout or table for projects without a meaningful denominator.
- Hero/metric `value` is display text such as `12`, `84%` or `€24k`. The renderer does not infer or calculate KPI claims; the agent must substantiate them. Avoid unlabelled positive/negative deltas.
- Table rows must have exactly one cell per column. `widths` gives positive relative weights; `[3, 2, 2]` gives the first column more room. Cells wrap without truncation. A dense ledger should go to an appendix rather than become unreadable.
- Sources apply to each card's facts. Use multiple IDs where needed. Derived facts should be explained in the source ledger (inputs and calculation). Metadata preserves the curated report but does not substitute for source review.
- Feature highlights are optional supporting details, not a requirement to turn every tile into a bullet list. For more visual feature storytelling, author a native SVG illustration with the same tokens rather than embedding a stock image.

See [the complete example](../examples/monthly-report.json) for all eight components with explicitly fictional data.

## Timeline layouts

The default vertical view uses large day numbers, month/year captions and a connected track. The horizontal view uses a full-width track with dates above and milestone descriptions below. Set `"layout": "horizontal"` on a timeline card; start with `[0, 0, 12, 3]` for four short milestones. Both sort by ISO date and highlight the last chronological marker with a subtle ring. The ring indicates the end of the sequence, not completion or today's date.

Spacing is ordinal, not proportional to elapsed time. No milestone is silently dropped; longer details or more events require a wider/taller card or multiple timeline views. Dates and captions remain stationary while any background dots animate.

See [the wide timeline example](../examples/timeline.json), rendered in both themes as `timeline-orchard.svg` and `timeline-signal.svg`.

Timeline tracks extend before the earliest milestone with a transparent fading tail and beyond the final milestone with an arrowhead. This applies to both vertical and horizontal layouts; the arrow indicates chronological direction, not a forecast.

## Optional detail content

Any card may include a `details` object for click-to-expand context in the optional HTML viewer. See [interactive-details.md](interactive-details.md) for its schema, rendering flag and accessibility behavior. Plain SVG output remains static and has no clickable indicator.
