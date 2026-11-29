# Signal demo review

Checked on 2026-11-27. Eight slides; slide 4 has two code reveals.

## Completed

- All eight slides inspected in the browser at 1280 × 720; screenshots in `previews/`.
- Forward controls, keyboard backward navigation, reverse fragment state, overview and direct slide links exercised.
- Local stylesheets and scripts confirmed; font loading completed; no browser console warnings/errors observed.
- Print view generated eight pages. Every slide has a 1600 × 900 content canvas; positioned content stayed inside those bounds; both fragments were visible. Actual PDF export was not performed.
- Generator and validator passed six standard-library behavioral tests, including relocation of the installed skill and generated output, refusing overwrite, rejecting external/missing assets, duplicate scene IDs and corrupted vendor files.
- Skill-creator validator and JavaScript syntax check passed.

## Limits of this environment

The browser tool blocks `file://` navigation, so direct-file viewing was not exercised. Network-disabled/empty-cache and reduced-motion emulation were unavailable; offline behavior is supported by bundled resources and static reference/checksum checks, not a claimed network-disabled browser run. The speaker popup could not be inspected in the embedded browser. Verify those modes in a normal browser before relying on them for a live presentation.

The browser preview uses a localhost server. It is optional for normal viewing, and required for the separate speaker-notes window. The runtime uses classic scripts and no external slide fetches to support direct-file use.

## Data-motion addition (2026-11-28)

The demo now has ten slides, including a count-up metrics composition and a year-review timeline before the closing. The earlier contact sheet covers the original eight-slide design; `count-up-preview.jpg` and `year-timeline-preview.jpg` show the additions. Figures and milestones are explicitly fictional.

Browser review confirmed final counter formatting, intermediate date-driven event visibility, the completed year, and no console warnings/errors. The event headings were reduced slightly after inspecting spacing. Deterministic runtime checks (`node tests/test_deck_motion.cjs`) cover 900 ms completion, leap-day scheduling, January/December endpoints, replay, pauses and static print/reduced-motion states. The deck validator, skill validator and 20 Python collection tests pass. OS motion preference and physical printing were not exercised for this addition.

## Dense monthly atlas (2026-11-28)

The demo now contains 22 slides. Slides 10–21 add a twelve-step year atlas generated from `year-atlas.json`, which contains 30 fictional title/subtitle events. `year-atlas-preview.jpg` shows December with all 30 entries visible. The first dense-layout review exposed a row-spacing issue; panel heights and subtitle sizing were adjusted before the final screenshot.

Browser checks visited every month in reverse and verified the exact month-end dates and accumulated visible-item totals (January: 3, February: 6, March: 9, April: 12, May: 15, June: 18, July: 20, August: 22, September: 24, October: 26, November: 28, December: 30). Forward stepping from January to February also passed. No console errors or warnings appeared. Both continuous and monthly JSON-to-deck generation paths passed offline-resource validation. The 23 Python tests and deterministic JavaScript motion checks pass, including leap-year monthly endpoints and reduced-motion completed-month behavior. Continuous atlas mode shares the tested timeline runtime but was not separately visually reviewed; physical printing and OS reduced-motion settings were not exercised.


## Paired Folio and Blueprint themes (2026-11-29)

All ten slides across the two five-slide demos were inspected at 1280 × 720, including typography, connected diagrams/code, count-up metrics and completed year timelines. Screenshots are in `paired-previews/`. Generated decks pass resource validation after relocation and include their own themes, runtime and fonts.

The collection now has 39 passing Python tests, including matching palette tokens, text contrast of at least 4.5:1 on themed tile surfaces, and theme portability. Existing JavaScript motion and detail-view checks pass. Skill validators pass. Browser review used localhost; direct-file viewing, network-disabled mode, physical printing and OS reduced-motion settings were not separately exercised for these themes.
