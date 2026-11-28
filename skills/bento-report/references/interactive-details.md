# Click-to-expand detail views

Use the optional HTML viewer when the reader should explore more context behind a metric, chart, workflow or other tile. Ordinary SVG reports remain script-free. The HTML output embeds the SVG, fonts, styles, detail text and a small local script in one file; it needs no server or network connection.

## Authoring

Add `details` only to tiles with useful supporting material. Keep the primary finding visible in the report; do not hide essential caveats behind a click.

```json
{
  "details": {
    "title": "What is driving adoption?",
    "body": "The pilot reached 21 of 25 teams. This is a pilot cohort, not company-wide adoption.",
    "items": [
      {"label": "Active teams", "value": "21 / 25", "text": "84% of the pilot cohort."},
      {"label": "Next investigation", "text": "Interview the four inactive teams."}
    ],
    "sources": ["pilot-notes"]
  }
}
```

`body` is required, plain text; newlines become paragraph spacing. `title` defaults to the card title. `items` is optional; each item requires `label`, with optional string `value` and `text`. Optional `sources` extends the card's source references and must use declared source IDs. All supplied text is escaped, never interpreted as HTML. Do not embed whole source documents or sensitive internal references in details.

```sh
python3 /path/to/bento-report/scripts/render_report.py report.json report.html --theme orchard --interactive
python3 /path/to/bento-report/scripts/render_report.py report.json report.svg --theme orchard
```

Deliver HTML for the interactive experience and SVG/JSON when a portable static version is useful. SVG output retains detail data in metadata but does not display the extra prose or show a misleading clickable badge. Interactive output requires at least one detail-enabled card and an `.html`/`.htm` destination. Existing files are protected from overwrite.

## Interaction and design

Detail-enabled tiles have a visible **View details** pill with an expand icon. The entire tile is clickable. Hover or keyboard focus adds an outline. On narrow screens, the pill keeps the expand icon and its full accessible label.

Opening a tile expands from its screen position into a modal using a 540 ms eased transform; supporting prose fades in after the initial movement. The backdrop dims and blurs. Close uses a 320 ms return transition. Standard tiles show the original visual beside further detail. Tiles wider than twice their height use a full-width visual above the detail, preventing wide diagrams from becoming unreadable thumbnails. Long detail content scrolls within the modal.

Native buttons support Tab, Enter and Space. The modal receives focus and contains keyboard navigation; Escape, the close button and a backdrop click dismiss it. Focus returns to the originating tile and the report's scroll position is retained. OS reduced-motion preference, `motion: "off"`, or `--static` removes animation while preserving click-to-open behavior. Facts are never counted, interpolated or changed during zoom.

Printing the HTML includes detail appendices after the report, even when a modal is closed. With JavaScript disabled, the detail records appear below the report and inactive buttons are hidden. Inspect the intended browser/print destination; physical printing and all assistive technologies are not implied by the automated checks.

## Examples and review

`examples/interactive-report.json` contains adoption, delivery and workflow details with explicitly fictional data. Open `interactive-orchard.html` or `interactive-signal.html` in a browser. The examples are standalone files; source assets live under `assets/interactive/` for future regeneration.

Check badge placement, origin-to-modal motion, long-content scrolling, Escape and backdrop dismissal, keyboard activation, focus restoration and a wide tile. Review both themes. Keep the HTML viewer optional: email attachments and illustration editors often need the static SVG or a raster preview instead.
