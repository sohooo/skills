---
name: bento-report
description: Turn supplied documents, files, notes, or a prompt into an editable bento-grid SVG for monthly reports, feature highlights, and project updates. Supports weekly, monthly and quarterly updates with KPI trends, target charts, scorecards, roadmaps, delivery health, and light or dark coding themes.
---

# Bento report

Create an information-rich, self-contained SVG from the user's material. Timelines support both compact vertical tracks and wide horizontal milestone views. Use the **Orchard** theme for vivid gradient tiles or **Signal** for mostly black-and-white technical reports with coding typography. For a coordinated deck and report, use **Folio** (warm editorial) or **Blueprint** (technical navy/cyan). This skill is independently portable; fonts and scripts are included here.

## From material to report

1. Ask about any missing report context: cadence (weekly/monthly/quarterly), audience, exact period, and the decision or understanding the report should support. Reuse information already provided. Read [report-planning.md](references/report-planning.md) for the discovery questions and cadence recipes. Then read the supplied documents/files and prompt with the available file or connector tools. Follow any destination or scope the user specifies. Extract the reporting period, audience, significant developments, metrics with units/denominators, dates, tasks, owners and project states. If a format cannot be read, identify the missing content rather than inventing it. The renderer accepts curated JSON, not arbitrary document formats.
2. Build a concise source ledger: source ID, human-readable document label and section/page/date locator. Resolve contradictory claims against timestamps and scope; flag unresolved differences. Use facts actually present, and label estimates. Separate completed work, work in progress and future plans. Do not infer a percentage from prose such as “almost done.”
3. Before implementing the report, summarize the data you found and recommend the visuals that fit it, explaining why and flagging missing baselines, targets or history. Ask targeted follow-ups for material gaps; do not invent chart data. Proceed after stating the recommendation unless the user requested a review/approval checkpoint. Plan the hierarchy: one dominant hero or feature, a few supporting tiles, and explicit risks/next steps where relevant. Choose components that fit the material; a report need not contain every component. Consolidate repetitive updates. Preserve essential detail with a larger tile or another report page instead of shrinking or silently truncating text.
4. Read [editorial-layout.md](references/editorial-layout.md) for roles, content-aware layout, destination presets and responsive reading. Start from the concise `examples/flagship.json` when its reporting job fits; the larger samples are component catalogs. Read [components.md](references/components.md) for the base JSON contract and [report-visuals.md](references/report-visuals.md) for reporting chart schemas and recommended use and [styles.md](references/styles.md) for composition and theme choices. Create a report JSON using `examples/monthly-status.json` for monthly product updates, `examples/quarterly-review.json` for leadership reviews, or `examples/monthly-report.json` for the original component sampler. Attach declared source IDs to each card. Demo data is explicitly fictional; do not reuse its numbers in real work.
5. Render the selected theme. Inspect the actual SVG in a browser, including the bottom of long reports. Check wrapping, units, source coverage, progress bars, dates, readability and alignment. Follow [verification.md](references/verification.md). Fix the source JSON and regenerate to a new path or use explicit `--replace`; do not bypass overflow errors by reducing essential text to caption size.
6. Deliver the final SVG plus the structured JSON for edits. Show a rendered preview when supported. Embed font license text in the SVG so the file can travel by itself. Explain any compatibility or validation limits that affect the intended destination.

## Render

Python 3.9+ standard library only; no install, build or network access is needed.

```sh
python3 /path/to/bento-report/scripts/render_report.py report.json report.svg --theme orchard
python3 /path/to/bento-report/scripts/render_report.py report.json report-signal.svg --theme signal
```

Use `--static` (or `"motion": "off"` in the JSON) for a motion-free SVG. Decorative mesh and dot animations are subtle by default and respect reduced-motion and print preferences. Facts and text never animate.

The renderer refuses to overwrite files. It validates grid overlap, source references, table shape, dates and task counts. It wraps text using bundled font advance metrics with conservative headroom and rejects vertical overflow. Browser review is still required for exact glyph metrics and target-viewer compatibility.

## Interactive details

For clickable fields that expand smoothly into additional context, read [interactive-details.md](references/interactive-details.md). Add a `details` object to selected cards and render with `--interactive` to a self-contained `.html` file. The viewer adds visible expand indicators, keyboard controls, focus restoration and reduced-motion support. Keep the primary finding and essential caveats visible in the base report.

## Output constraints

- Use SVG-native rectangles, lines, paths and editable text. No screenshot of a report, HTML `foreignObject`, external images/fonts or network dependencies. Standalone SVGs contain no JavaScript; the optional HTML detail viewer embeds its local interaction script.
- Fonts are embedded as WOFF2 data URLs. Modern browsers support this; some illustration, email and office applications substitute fonts. Inspect the intended target. Keep the original text SVG; supply a PNG preview or an explicitly requested outlined variant if another tool is available. Do not claim universal font compatibility.
- SVG metadata contains the curated report JSON, source labels/locators, and embedded font license. Use appropriate source descriptions; do not put credentials, private URLs or unnecessary filesystem paths into metadata. Do not embed entire source documents.
- Use status words as well as colors. Show progress only from meaningful counts with a stated denominator. Percentage changes require a baseline and comparable periods; absent data means unknown, not zero.
- Let the user's content and visual direction override default copy and layout. Add a custom SVG component when it materially improves the report, while maintaining the same source, typography and offline requirements.

## Quality and brand reference

Read [quality.md](references/quality.md) for browser preflight, revision safeguards, versioned contracts and delivery bundles. Inspect the selected theme’s self-contained `assets/brand/<theme>.html` for typography, palette, major components and interaction specimens before creating a new visual direction. These sheets are visual references, not mandatory report layouts.
