# Styles and composition

## Orchard — product/editorial

Apple-inspired principles: generous rounded tiles, deliberate whitespace, a few oversized statistics and a clear visual anchor. This is an original visual system, not a copy of an Apple asset or a branded template.

- Pale lavender canvas, 30 px corners, deliberate contrasts between vivid and quiet tiles.
- Vendored Geist regular; large type communicates hierarchy without heavy weights.
- Violet-to-magenta hero, lime metric, peach timeline, lavender tasks, midnight table, blue feature and amber decision tiles. Gradients and low-opacity geometric patterns distinguish roles; the white project tile provides a quiet visual rest.
- Use concise benefit-led headings and plain supporting copy. A feature report can give most of the grid to a single feature, with smaller supporting metrics and a rollout timeline.

## Signal — coding/engineering

Matches the reveal-deck Signal palette and type choices while adapting them to denser reports.

- Black canvas `#080808`, dark tiles, thin gray borders, 2 px corners. Use inverted white metric and feature tiles to break the rhythm.
- Vendored JetBrains Mono regular and an entirely grayscale palette. Status labels and task counts carry meaning; no colored status indicators are required.
- Restrained uppercase labels, explicit dates/counts, status words, understated progress bars, dotted grids and wire meshes.
- Avoid terminal-window decorations, fake command prompts, neon glow or decorative code. The content should feel technical because it is precise.

## Grid and hierarchy

The default canvas is 1440 px wide, with 48 px side margins and 12 columns. Gaps are 16 px; row units are 116 px. Grid coordinates refer to zero-based columns and rows. A card `[0, 0, 8, 3]` starts at the upper left, spans eight columns and three rows. Canvas height grows with the bottommost card; no fixed page limit clips content.

Use different spans (8/4, 6/6, 5/7) and heights to establish hierarchy. Align related tiles and keep the reading order roughly left-to-right, top-to-bottom. The examples collectively exercise all twenty components for inspection; ordinary reports should use only those that serve the material. For a shorter feature announcement, try a large feature tile, one metric, a release timeline and a compact availability table.

Typography defaults: 48 px page title, 28–32 px card title, 72–112 px metric, 18–22 px prose, 13–16 px supporting labels. Never turn critical evidence into small decorative labels. Long titles may need a wider card. The renderer intentionally leaves breathing room; do not fill every empty area.

## Decorative motion

Default `motion: "subtle"` enables a 14-second, 7 px wire-grid drift and a 10-second dotted-grid opacity pulse. Only decorative, aria-hidden groups animate. Headlines, numbers, progress bars and factual content remain stationary. All artwork has a readable static state; gradients and motifs are clipped to tile boundaries.

Use `motion: "off"` in report JSON or `--static` on the renderer to disable motion. CSS also disables animation for `prefers-reduced-motion: reduce` and print. Animation support varies by SVG viewer; preview motion in a browser, and keep static exports useful.

## Extending themes

Theme JSON lives in `assets/themes/`. Clone a theme into a new named JSON and change its palette, radius and font metadata. The renderer discovers themes by filename. Preserve the required fields in the existing examples. A `tiles` object maps component types to token overrides (`surface`, `ink`, `muted`, `accent`, `line`, status colors). Optional `gradient` is a list of color stops, and `motif` is `wave`, `dots`, `rings`, or `grid`. These overrides change the treatment without changing the data. Component-specific treatments take precedence over the older generic `tone` hint. New fonts must be local WOFF2 files with their license and checksums in `assets/fonts/manifest.json`; no downloads during rendering.

Text wrapping uses bundled font advance metrics with conservative headroom, so changing fonts still requires visual review. Do not assume the same amount of text will fit every typeface. Custom layouts should retain the grid and whitespace principles without being constrained to the example composition.

## Reporting charts and recurring editions

New chart tiles use quieter tonal surfaces in Orchard so exact values and markers stay legible; the summary strip anchors the page with a deeper gradient. Signal remains entirely grayscale, using inverse summary/comparison tiles and explicit marker shapes. Use semantic labels alongside every visual state. Feature changes can use the native `workflow` before/after illustration.

Keep metric definitions, domains, card IDs and key positions stable between editions. Use `metric` and `trend` variants (`compact`, `standard`, `expanded`) to control prominence without omitting context. The renderer does not remember earlier reports: supply prior values explicitly and compare only equivalent scopes. See [report-planning.md](report-planning.md) for cadence-specific compositions.


## Folio — coordinated editorial style

Use `--theme folio` for leadership summaries, research and considered product updates. Ivory backgrounds, charcoal text, terracotta accents, warm rules and 8 px tile corners match the Folio deck. Geist is embedded locally. Summary/hero tiles invert to charcoal; metric/comparison tiles use warm sand; risks use a pale terracotta surface. Flat colors and clear typography carry hierarchy without decorative motion.

## Blueprint — coordinated technical style

Use `--theme blueprint` for engineering delivery, architecture and infrastructure reporting. Navy surfaces, cyan accents, pale text and embedded JetBrains Mono match the Blueprint deck. Cyan metric/comparison tiles interrupt the dark rhythm. Low-opacity construction grids appear only on selected feature/summary/timeline surfaces; chart data stays distinguishable from decoration. Status words and distinct marker shapes still carry meaning beyond color. The `grid` motif is stationary and purely decorative.

## Choosing a coordinated family

Folio and Blueprint are available by the same name in both skills, with matching base palette tokens and vendored typography. Choose Folio for a warm editorial voice and Blueprint for an explicitly technical voice. Signal retains its existing mostly black-and-white report styling; Orchard remains the vivid product-report option. Existing defaults are unchanged.

Both new report themes support all twenty components and the interactive detail viewer. Compare `examples/quarterly-review-folio.svg` and `quarterly-review-blueprint.svg` using the same source data, or explore `interactive-folio.html` and `interactive-blueprint.html`. The paired deck demonstrations live in reveal-deck's examples folder in this repository, but are not required to install or use this skill independently.
