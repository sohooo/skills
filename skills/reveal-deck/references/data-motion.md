# Signature data motion

These components ship in every generated deck's `deck.js`; Signal supplies their styling. They use local classic JavaScript and no additional dependencies. Copy the updated runtime and theme into an older deck to enable them, preserving any custom runtime changes.

## Count-up figures

Use for a small number of meaningful headline metrics, with units and context outside the animated digits. Preserve the real final value in the HTML as a static fallback.

```html
<div data-count-to="128" style="font-size:240px">128</div>
<div data-count-to="96.5" data-count-decimals="1" data-count-suffix="%"
     style="font-size:100px">96.5%</div>
```

`data-count-to` is a plain finite number (no thousands separators). Optional `data-count-decimals` is an integer from 0 to 6; `data-count-prefix` and `data-count-suffix` add units. Formatting uses English grouping and decimal separators. Every counter eases out from zero to its exact formatted target in **900 ms**, independent of magnitude. Do not adjust duration per metric. Digits use the vendored coding font and tabular numerals. Allocate enough space for the final formatted value; the renderer does not resize the text.

Counters start on slide entry and replay on re-entry. Place them directly in the slide composition, not inside fragments: their trigger is slide entry, not fragment visibility. Screen readers receive the stable final value instead of announcing every intermediate frame.

## Calendar-driven year review

Use one year timeline per slide, with a few significant dated events. Choose the year from the source material (normally the preceding calendar year), not the demo's fixed year. The bar sits near the bottom of Signal's 1600 × 900 canvas. Reserve the area above it for event content.

```html
<section aria-label="2025 in review">
  <h2 class="positioned" style="left:100px;top:165px">A year taking shape.</h2>
  <div data-year-timeline="2025" data-year-duration="12000">
    <div class="year-events">
      <article class="year-event" data-event-date="2025-05-06">
        <time datetime="2025-05-06">06.05. / Launch</time>
        <h3>The toolkit goes live.</h3>
        <p>A short, sourced description.</p>
      </article>
      <!-- Add up to four concise events; chronological DOM order is recommended. -->
    </div>
    <div class="year-rail" aria-label="2025, January 1 through December 31">
      <div class="year-labels">
        <span>1.1.2025</span><span class="year-current" aria-hidden="true">31.12.</span><span>31.12.2025</span>
      </div>
      <div class="year-bar" aria-hidden="true"><div class="year-bar-fill"></div></div>
    </div>
  </div>
</section>
```

The default traversal lasts **12,000 ms**. `data-year-duration` can change the total duration in milliseconds when narration needs a different pace. The bar advances linearly from January 1 to December 31, while the large label shows the current date. Each `data-event-date` must be a valid ISO calendar date in the specified year. Events appear on the first rendered frame reaching that date and remain visible. Multiple events on one date appear together. UTC calendar arithmetic handles leap years and avoids daylight-saving shifts. The four-column layout is editorial; column position is not a proportional date axis. Put longer descriptions in speaker notes or another slide.

Do not add Reveal's `fragment` class to date-driven events. Keep all events visible in the source HTML; the runtime handles hiding during playback. Invalid dates or durations warn in the console and leave the source content visible. Review console warnings during authoring.

## Playback and verification

Both components replay when revisiting their slide and stop updating when leaving it. Hidden tabs, Reveal overview and Reveal pause suspend the animation clock. Reduced-motion mode, `?print-pdf`, and browser print show final values, a full bar, and every event immediately. Motion never advances to the next slide automatically. Changing the motion preference restarts or completes the current scene as appropriate.

The demo's slides 8–9 demonstrate these components using explicitly fictional 2025 data. Check early/middle/end dates, re-entry, final figure widths, and print output. Run `node tests/test_deck_motion.cjs` from this repository for deterministic timing, leap-day, pause, replay and static-mode checks; this test requires Node only for development, not for authoring or viewing decks.

## Dense year atlas: 30 items and monthly stepping

Use the additional **year atlas** composition for many short milestones. Twelve labeled panels form a six-column, two-row calendar; each entry shows its day, title and subtitle. The lower rail labels all twelve months at their true calendar positions. Panel headings and day labels make the date association explicit; panel columns are grouped months, not a day-proportional chart. The current monthly step has a blue panel header.

Author one JSON source rather than maintaining twelve copies by hand:

```json
{
  "year": 2025,
  "title": "A year of forward motion",
  "eyebrow": "Product and engineering",
  "note": "Source: the supplied release ledger.",
  "events": [
    {"date": "2025-01-15", "title": "Shared workspace", "subtitle": "One home for every team"},
    {"date": "2025-12-22", "title": "Next year roadmap", "subtitle": "Turn insights into plans"}
  ]
}
```

```sh
python3 /path/to/reveal-deck/scripts/build_year_review.py year.json year-slides.html
python3 /path/to/reveal-deck/scripts/create_deck.py ./year-review --slides year-slides.html
```

The helper produces twelve standard Reveal sections, January through December, with `data-transition="none"` so unchanged objects stay visually fixed. Each contains the same complete event markup and uses `data-year-through="1"` through `"12"`. The timeline starts at the previous month's end, animates to this month's last day in **1,600 ms**, then waits. January begins at 1.1. Events fade in when their date is reached, earlier events stay visible, and future events remain hidden. December ends at 31.12. with everything shown. Use normal Reveal **Right/Space** to advance and **Left** to replay the previous month; direct slide links work without playing earlier months. Advancing early skips to the next month's starting state, including all prior events. An empty month still advances its calendar segment.

Use `--mode continuous` to produce one slide traversing the same atlas in **18 seconds**. Change `data-year-duration` in generated markup to adjust narration pace. The dense demo is `examples/year-atlas.json`, with 30 explicitly fictional entries, demonstrated in slides 10–21 of the Signal deck. Existing four-event and count-up demos remain available.

Keep titles to 22 characters and subtitles to 28; the helper rejects longer text. This composition supports up to **three items per month** (36 total capacity). For an uneven year with more than three events in a month, summarize related entries or use a separate detail slide; do not silently omit events or shrink the entire atlas. Character limits are guardrails, not typography guarantees: inspect wrapping, especially wide words, and keep entries to one title line and at most two subtitle lines. Content remains native editable HTML. The helper escapes supplied text, validates dates/year and refuses to overwrite an existing output file.

Reduced motion and printing show the completed state of each monthly step, including all earlier events; the December page is the complete overview. Continuous mode shows the complete year in these static contexts. Month views do not need fragments or per-slide scripts. To update a previously generated atlas, regenerate its fragment from the JSON and replace the relevant sections together.
