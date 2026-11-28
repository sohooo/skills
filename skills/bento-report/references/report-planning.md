# Choose visuals before rendering

## Establish the reporting job

Ask a concise, consolidated question about any missing context: **Is this a weekly delivery update, monthly product/engineering summary, or quarterly leadership review; who will read it, and what should they decide or understand?** Also establish the exact period and intended destination (screen, email image, print) if these affect the layout. Reuse answers already provided; do not re-ask known context. If the user delegates the choice, state the assumptions and proceed. Avoid interrogating the user about every styling detail.

Read the supplied material before selecting charts. Prepare a short inventory of:

- Facts and source locators, reporting cutoff, owners, upcoming dates, and unresolved contradictions.
- Numeric observations with units, denominators, dates and compatible periods. Distinguish percentage points from relative percentage change.
- Baselines, targets, expected-by-date values and direction of improvement explicitly supported by the source. Do not interpolate a delivery plan or infer project health from task completion.
- Missing values (`null`), inconsistent scopes, changed denominators, estimates and unverified claims.

Then tell the user which visuals you recommend and why, plus important data gaps. Example: “For this monthly product update, I recommend adoption trends, planned/delivered bars, a health matrix and a rollout timeline. There is no dated adoption history, so I will use a current-value tile instead of a sparkline.” Do this **before writing the report JSON/rendering**. This is a recommendation checkpoint, not an automatic approval gate: proceed with the recommended plan unless the user requested approval or required data is still missing. Ask a targeted follow-up for material ambiguity; continue independent source analysis while waiting.

## Cadence recipes

| Report | Main question | Preferred visuals |
| --- | --- | --- |
| Weekly | What moved; what is blocked; who acts next? | `summary`, `delivery`, `health`, `risks`, compact `metric`, tasks |
| Monthly | Are results improving and what changed? | `trend`, `target`, `comparison`, `workflow`, milestone timeline, project baseline markers |
| Quarterly | Did intended outcomes materialize; what changes next? | `scorecard`, `target`, `comparison`, date-scaled `roadmap`, `risks`; `waterfall` only with reconciled contributors |

Use `heatmap` when a genuine repeated row-by-period matrix exists, such as weekly issue counts per team. Counts of resolved issues measure activity, not necessarily quality or productivity. A workflow diagram explains a feature benefit; it is not evidence of a numeric time saving without measurements.

## Recurring reports and hierarchy

Choose one dominant finding. Put a two-to-four-fact summary strip at the top, then the supporting evidence and actions. Keep card IDs, metric definitions, units, chart domains and key tile positions stable across reporting periods. Compare the same populations and equal-duration periods. If scope changes, label it and avoid a misleading delta or previous-progress marker.

Use compact metrics for supporting facts, standard trends for useful history, and expanded trends only when they deserve visual priority. Keep charts quiet enough to read: vivid surfaces distinguish roles in Orchard; Signal uses grayscale, marker shapes and line styles. Do not add ornamental motion to factual marks.

The complete samples are intentionally component-rich review fixtures. Real weekly reports should usually be shorter. Prefer another page to shrinking captions or making a long dashboard the default. Render both the actual output and the intended preview size; a technically fitting label can still be unreadable in an email thumbnail.

## Examples

- [Monthly product/engineering source](../examples/monthly-status.json): delivery, adoption history with a missing month, project health, workflow improvement, prior-progress markers, weekly activity, decisions and next milestones.
- [Quarterly leadership source](../examples/quarterly-review.json): outcome summary, targets, before/after cycle time, objective scorecard, reconciled backlog waterfall, date-scaled roadmap and a compact decision metric.

Both are fictional. Each has Orchard and Signal SVGs named with the corresponding theme suffix. Dates, scales, definitions and factual caveats belong in the real report, not only in this guide.
