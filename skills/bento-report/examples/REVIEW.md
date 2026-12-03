# Example review

Both themes were reviewed in a browser on 2026-11-28 at their native 1440 × 1852 canvas. The demo JSON is explicitly fictional and exercises all eight component types.

- Full-report screenshots were inspected for hierarchy, spacing, wrapping and bottom-of-page content.
- Embedded fonts finished loading in both themes. Browser-measured text widths/heights stayed within the planned text boxes.
- Ten behavioral tests verify standalone skill relocation, protected output files, XML escaping, invalid data/overlap/overflow rejection, chronology, progress ratios, source retention and self-contained font/license embedding.
- The skill-creator validator passed. The full collection's 20 tests passed.

The SVGs contain native editable text and geometry, with no script or external resource references. Network-disabled mode and non-browser application imports were not tested. Embedded WOFF2 support varies outside browsers; use the provided screenshots as previews and inspect the intended editor before relying on identical typography.

## Vivid theme revision

Orchard now uses distinct gradient and solid tile palettes. Signal uses grayscale only, with inverted white tiles, dotted fields and curved wire grids. Larger metric typography and tile-specific treatments were visually reviewed. Text bounds remained within their planned rectangles.

Browser-computed transforms and opacity were sampled at two times, confirming the decorative mesh drift and dot pulse are running. The static renderer mode preserves all visible text and produces no animated element classes. Reduced-motion and print CSS are covered by static checks; actual OS reduced-motion emulation was not available.

## Timeline revision

Connected vertical timelines replace the plain milestone rows. A full-width horizontal variant includes explicit dates and detail captions; both themes have dedicated examples. Horizontal timelines and the integrated vertical views were visually inspected. Tests verify chronological order, caption retention and the presence of a connected track. Timeline spacing is ordinal, not an elapsed-time scale.

Both timeline layouts now have an extended fading tail and a forward arrowhead beyond the final marker. All four SVG examples and browser previews were refreshed and inspected. A regression test verifies both extensions, the transparent gradient start and the arrowhead in each layout.


## Reporting component expansion (2026-11-28)

Two new fictional datasets demonstrate monthly product/engineering status and quarterly leadership review, each rendered in Orchard and Signal. Together they exercise all twelve new components, previous-period project markers, new milestone labels, and compact metrics. The summary strip was tightened and quarterly whitespace refined after visual inspection. `reporting-comparison.jpg` pairs the monthly Orchard and quarterly Signal examples; full-resolution previews exist for all four SVGs.

All four browser renders loaded their embedded fonts. Browser-measured text widths stayed within the planned data boxes, and saved full-page screenshots were inspected for layout and chart readability. The 31 Python collection tests pass, including eight new chart tests for missing-series gaps, target direction/domain, calendar-proportional lanes, waterfall reconciliation, delivery counts, missing heatmap values, prior-progress constraints, compact rendering and grayscale preservation. The skill validator passes. Physical printing, email/office SVG imports and network-disabled browser mode were not exercised in this revision; these samples require no external resources.

## Interactive detail zoom (2026-11-28)

The optional HTML viewer was reviewed in Orchard and Signal using `interactive-report.json`. Browser checks confirmed mouse and Enter activation, a nonidentity transform during opening, Escape and backdrop dismissal, restored focus and scroll locking, and the full-width layout for wide workflow tiles. No console warnings or errors appeared in the reviewed interaction. Screenshots show the adoption and workflow detail states.

All 36 Python collection tests pass, including five detail-view tests for self-contained output, isolated SVG IDs, escaped user text, static SVG separation, source validation, static-mode flags and overwrite protection. The skill validator and JavaScript syntax check pass. Reduced-motion, no-JavaScript fallback and print rules were inspected in source; OS preference changes, physical printing, mobile viewport behavior and direct file opening were not separately exercised in this revision.


## Detail-view responsive refinement (2026-11-28)

Browser checks at 390 × 844 exposed a retained-scroll-position bug between tiles. The viewer now resets both scroll axes on each open; replaying the scenario verified a zero scroll offset. The close button measures 44 px. The new footer scrolls to the remaining content and changes to an end-of-details state. At 320 × 740, the wide Signal workflow preview supports keyboard horizontal scrolling without creating horizontal overflow in the surrounding detail panel. The browser viewport was restored to its original size after testing, and desktop screenshots were refreshed. `interactive-mobile-preview.jpg` records the narrow Orchard view.

All 36 Python tests and the new dependency-free JavaScript viewer regression checks pass. The runtime checks cover reduced/static motion paths without an OS preference change. Actual no-JavaScript browsing, physical printing and assistive-technology sessions remain untested.


## Paired Folio and Blueprint themes (2026-11-29)

The quarterly SVGs and adoption detail views were inspected in both themes. Embedded fonts loaded and measured SVG text widths stayed within planned boxes. Full-page report and detail previews are saved beside the examples. Both themes render all four component fixtures and self-contained interactive HTML.

The collection now has 39 passing Python tests, including matching palette tokens, text contrast of at least 4.5:1 on themed tile surfaces, and theme portability. Existing JavaScript motion and detail-view checks pass. Skill validators pass. Browser review used localhost; direct-file viewing, network-disabled mode, physical printing and OS reduced-motion settings were not separately exercised for these themes.


## Editorial and authoring refinement (2026-11-29)

The five-tile flagship was reviewed in Folio and Blueprint. Roles distinguish the decision from evidence, context and actions. The focused adoption panel exposes a cohort breakdown instead of duplicating the chart. The Folio mobile reading view and its decision panel were inspected at 390 × 844; the browser viewport was restored afterward. Blueprint desktop reading mode was exercised with both the label and keyboard Space. Fonts loaded, and the final Folio report had no page-level horizontal overflow. Screenshots are stored beside the examples.

All 46 Python tests pass, including content-aware placement, preserved explicit grids, all component fixtures across four themes, font-width differences, escaped reading/detail content, safe report replacement, and preservation of deck customization/title/theme during regeneration. JavaScript motion and detail-view checks pass, including focus restoration when resizing switches the visible report view. Both skill validators pass. New and existing deck resource validators pass. Direct-file browsing, network-disabled mode, physical printing and OS reduced-motion changes were not exercised in this revision. Print and reduced-motion rules were reviewed in source and applicable runtime paths checked deterministically.


## Reliability and brand identity review (2026-12-03)

All 52 Python tests and the three JavaScript suites pass. Shared quality tools and generated brand sheets match their canonical sources. Four identity sheets have saved visual previews; the final review confirmed the Orchard components and corrected dark text on Blueprint's cyan metric tile.

Browser preflight visited all six Folio flagship deck states with no findings. The Folio report returned eight small-caption warnings at a 1280 px viewport, so its QA record remains `review-needed`. A deliberately clipped heading correctly produced an error. Artifact-bound delivery packages were generated for both examples. These checks do not certify factual correctness, physical print output, direct-file browsing, network-disabled operation or OS reduced-motion behavior. The evaluation harness is ready for independent runs; no live-agent benchmark result is claimed.
