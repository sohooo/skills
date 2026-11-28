# Verification and handoff

## Data checks

Compare the report with the supplied sources before rendering. Verify totals, denominator, date range, units and status semantics. Counts across overlapping projects must not be summed without deduplication. Never present missing data as zero. Identify illustrative examples clearly and keep them separate from real reporting.

The renderer checks overlap, component names, source IDs, ISO timeline dates, table shape, finite integer task counts, source-string XML safety, font hashes and conservative text capacity. XML escaping preserves literal `<`, `>` and `&`. SVG output has no scripts or external resource dependencies. New output paths are created exclusively to protect existing work.

## Visual checks

Open the actual SVG in a browser after local font loading completes. Review both the top and bottom of a tall report, ideally with a full-page screenshot. Inspect long table cells, narrow tiles and large values carefully. The `data-box` attributes on text record planned text rectangles; `data-card-box` on card groups records tile bounds. A DOM-capable browser can compare actual text bounds with these intended bounds, but still inspect the design visually.

No important text should be clipped, collide with another block, exceed a tile, or rely solely on color. If content does not fit, widen the card, increase its row span, shorten copy without losing facts, or split the report. Do not mask the problem with a clip path or ellipsis.

The included themes use embedded WOFF2 fonts. This is self-contained in browsers, but not a guarantee that an email client, illustration application or office suite will honor embedded webfonts. For those targets, inspect an import or provide a PNG companion rendered from the verified SVG. Outlined text can be supplied only when requested and a suitable font/vector tool is available; preserve the editable-text original.

## Deliverables

Return the SVG as the primary artifact, its JSON data for future edits, and a preview when possible. Keep previews separate from the SVG content. Include the reporting period and identify fictional data when used. Metadata contains source labels and the font license; review that metadata before sharing outside the user's intended audience. Do not commit, publish or send reports unless requested.

## Development checks

From the collection repository root:

```sh
python3 -m unittest discover -s tests -v
```

Run the skill-creator validator for changes to `SKILL.md`. Runtime generation has no dependency on these optional validation tools.


For reporting charts, verify units and comparable periods, absolute delta versus percentage-point labels, target direction, explicit chart domains, missing-value gaps, and calendar-proportional roadmap positions. Reconcile delivery totals and waterfall changes. Check prior-progress markers only use the same denominator. Validate summary facts against supporting tiles. Test Signal without relying on color to interpret health or target markers. Check both compact and expanded variants at the intended viewing size.
