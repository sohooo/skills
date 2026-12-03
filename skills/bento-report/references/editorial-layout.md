# Editorial hierarchy and delivery

Choose the finding first, then its visual. A decision can lead; a metric can be supporting evidence. The source ledger and factual constraints still apply.

## Roles

Optional card `role`: `lead`, `evidence`, `context`, or `action`. Use at most one lead. Roles override component-specific tile colors, so the finding earns emphasis independently of its chart type. Without a role, existing themes behave as before. Role names do not encode project health; retain explicit status words and evidence.

- **Lead:** the main conclusion or decision. Uses the theme's strongest summary surface.
- **Evidence:** the numbers or observations supporting it. Quiet, readable surfaces.
- **Context:** explanation, scope or mechanism. Blends with the report background.
- **Action:** owner, next step and timing. Use the callout surface.

Choose a useful `eyebrow` such as “The decision” instead of exposing component names. Prefer around five to seven purposeful tiles for a concise report; this is a starting point, not a quota. Remove repeated conclusions and decorative fields before shrinking text.

## Content-aware layouts

Omit `grid` to let the renderer measure the content and pack tiles in source order. Lead/action and complex diagrams use full width; supporting cards try half width and retry full width if text constraints require it. Heights use the same painter as final output. Explicit grids are reserved first and remain unchanged. Preserve explicit positions across recurring editions when comparison matters.

Use report-level `preset` or CLI `--preset screen|email|print`:

- `screen`: 1440 px wide, supports paired evidence tiles.
- `email`: 960 px wide; automatically placed tiles stack. Generate a short summary and a raster preview for email systems that cannot display SVG. This does not guarantee every email client can embed the SVG.
- `print`: 1120 px wide; automatically placed tiles stack. For pagination, deliver interactive HTML with reading view and use browser print. A standalone SVG remains one continuous canvas.

Changing presets does not rewrite explicit grids. Remove their `grid` fields when adapting them automatically. Neither automatic placement nor a preset edits facts, truncates text or silently reduces font sizes. Long headings or excessive content can still require editing or splitting into another report.

## Font measures

`assets/fonts/metrics.json` contains glyph advances extracted from the vendored fonts. Rendering needs only Python's standard library. Fit estimates include 3% headroom and do not rely on negative tracking. They do not implement full text shaping; inspect ligatures, unsupported scripts and the destination viewer. Unknown glyphs reserve one em rather than being dropped.

When updating a font, regenerate metrics with `scripts/extract_font_metrics.py` in a maintenance environment with `fonttools` and `brotli`. Keep licenses and font checksums current. These packages are not required for normal generation.

## Reading and deeper detail

Set `reading_view: true` or use `--interactive --reading` to include a semantic HTML companion. It becomes the default below 700 px, can be selected on desktop, and prints as paginated cards. Facts, source labels, missing values and details remain available as text. Static SVG remains unchanged. Browser page breaks and physical output need review; a single very long card may still span pages.

Use `details.mode: "focus"` and a short factual `details.anchor` when repeating the complete tile would waste space. The compact anchor keeps context while the panel reveals new evidence: cohort counts, carryover reasons, owners or dependencies. Keep `mode: "visual"` (the default) when the chart itself is useful beside the explanation. Never hide a material caveat behind a click.

## Regenerate safely

The default refuses overwrites. `--replace` explicitly replaces the specified report file only after rendering succeeds, using an atomic file replacement. Keep the input JSON as the editable source; the renderer does not merge manual SVG edits. Symlink output targets are refused.

Start with `examples/flagship.json` for a concise story. The monthly, quarterly and original component fixtures remain catalogs for choosing charts, not default report lengths.
