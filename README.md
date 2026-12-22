# skills

A collection of portable skills for use across projects.

## Available skills

| Skill | Purpose |
| --- | --- |
| [reveal-deck](skills/reveal-deck/SKILL.md) | Create offline reveal.js keynotes with reusable themes, local fonts and connected scene animations. |
| [bento-report](skills/bento-report/SKILL.md) | Create self-contained weekly, monthly and quarterly SVG reports with trends, targets, delivery health, roadmaps and feature visuals. |
| [devdocs](skills/devdocs/SKILL.md) | Search versioned offline developer documentation using Grounded Docs MCP and verify answers against the source pages. |

## Use a skill

Copy the entire skill directory into your agent's skill directory, or point your agent to its `SKILL.md`. For Codex, a project-local installation is `.agents/skills/reveal-deck/`; a personal installation is `~/.codex/skills/reveal-deck/`. Include its assets, scripts and references, not just the Markdown entrypoint.

Example request:

> Use $reveal-deck to turn this content into a 10-minute keynote using the Signal theme. Keep all assets local and include speaker notes.

## Search offline documentation

Install the [devdocs skill](skills/devdocs/SKILL.md) and connect your agent
to a Grounded Docs MCP server over Streamable HTTP at `/mcp`. The server
provides the documentation index. The skill checks library versions,
guides the agent to the owning library and asks it to read the relevant
page before answering. Use `find_version` to confirm availability. For
German requests, try short English terms or exact API names. When results
repeat, inspect the first five distinct URLs from 15 hits. A documentation
example cannot establish the current state of a running system.

> Use $devdocs to check how to keep two Kubernetes replicas on different nodes.

## Start with the flagship

A six-slide product story and a five-tile report demonstrate a focused narrative: a workflow change, its evidence, and the decision required next. Both use explicitly fictional pilot data.

| Style | Keynote | Report with responsive reading and details | Editable SVG |
| --- | --- | --- | --- |
| Folio | [Open deck](skills/reveal-deck/examples/flagship-folio/index.html) | [Open report](skills/bento-report/examples/flagship-folio.html) | [SVG](skills/bento-report/examples/flagship-folio.svg) |
| Blueprint | [Open deck](skills/reveal-deck/examples/flagship-blueprint/index.html) | [Open report](skills/bento-report/examples/flagship-blueprint.html) | [SVG](skills/bento-report/examples/flagship-blueprint.svg) |

[See the visual comparison](skills/reveal-deck/examples/flagship-previews/comparison.jpg).

One [slide source](skills/reveal-deck/examples/flagship-slides.html) drives the deck variants; one [report source](skills/bento-report/examples/flagship.json) drives the reports. See [art direction](skills/reveal-deck/references/art-direction.md) and [editorial layouts](skills/bento-report/references/editorial-layout.md).

## Component catalog

Open [the Signal demo](skills/reveal-deck/examples/signal-demo/index.html) in a browser, keeping its sibling files in place. Arrow keys advance through 22 slides, including count-up metrics and a twelve-step year atlas. The demo is self-contained; it does not use CDNs or remotely hosted fonts.

For a localhost preview and the separate speaker-notes window:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory skills/reveal-deck/examples/signal-demo
```

Open `http://127.0.0.1:8000` and press **S** for notes. No internet connection is needed. Presenter and print instructions are included in the demo's `PRESENTING.txt`.

## Generate a deck

Requires Python 3.9+ for generation and a modern browser for viewing. No npm install or build is required.

```sh
python3 skills/reveal-deck/scripts/create_deck.py ./my-deck --title 'My presentation'
python3 skills/reveal-deck/scripts/validate_deck.py ./my-deck
```

Edit the generated `index.html` and `deck.css`, or pass `--slides path/to/slides.html` with authored slide sections. The generator refuses to overwrite existing output by default; explicit `--replace --slides` supports marked generated decks while retaining custom assets. Copy or ZIP the whole generated folder to share it.

## Themes and dependencies

Signal is the first theme: near-black and warm-white canvases, blue geometry, JetBrains Mono and Geist. New themes live under `assets/themes/` with CSS, metadata and authoring guidance. See [the theme contract](skills/reveal-deck/references/themes.md).

Runtime dependencies and fonts are checked into `assets/vendor/`, together with their licenses and a version/source/checksum manifest. The demo includes its own copy so it can travel independently. Browser and Python installations are prerequisites, not vendored applications. Optional screenshot/test tools are not required to generate or view a deck.

## Bento-grid SVG reports

Use [bento-report](skills/bento-report/SKILL.md) with documents, files, notes or a prompt to create weekly, monthly or quarterly reports and feature announcements. Its 20 components cover headline metrics, trends, targets, comparisons, delivery and project health, scorecards, roadmaps, risks, workflow illustrations, heatmaps and waterfalls, alongside the original timelines, tasks, tables and feature tiles. The skill asks about the report’s purpose, analyzes data availability, and recommends suitable visuals before rendering.

Four themes are included: **Orchard** (vivid gradient tiles with Geist) and **Signal** (black-and-white tiles, JetBrains Mono, thin lines and inverted panels). Folio adds warm editorial typography and Blueprint adds navy/cyan construction grids. Subtle wire-grid and dotted-grid animations respect reduced motion and print; use `--static` for a motion-free SVG. Each SVG embeds its font, license and curated source references; no runtime packages or network requests are needed. Some non-browser applications may substitute fonts, so inspect the intended destination.

> Use $bento-report to turn these release notes and project updates into a November report. Use the Signal theme and highlight shipped features, blockers and December priorities.

Render the included fictional example:

```sh
python3 skills/bento-report/scripts/render_report.py skills/bento-report/examples/monthly-report.json ./report.svg --theme orchard
```

The renderer accepts structured JSON prepared from the supplied documents; it does not parse arbitrary documents itself. Existing output files are protected from overwrite. Copy the entire `skills/bento-report/` directory to install it independently.

Examples: [Orchard SVG](skills/bento-report/examples/orchard.svg), [Signal SVG](skills/bento-report/examples/signal.svg), [theme comparison](skills/bento-report/examples/theme-comparison.jpg), and [editable report data](skills/bento-report/examples/monthly-report.json).

Timeline views support connected vertical tracks inside reports and wide horizontal release roadmaps. Examples: [Orchard timeline](skills/bento-report/examples/timeline-orchard.svg), [Signal timeline](skills/bento-report/examples/timeline-signal.svg), and [timeline data](skills/bento-report/examples/timeline.json). Set `"layout": "horizontal"` on a timeline card for the wide view.

## Offline developer documentation

The skill includes the [complete English reveal.js documentation snapshot](skills/reveal-deck/references/revealjs/INDEX.md): 41 Markdown pages covering configuration, API, animation, plugins and more, plus demo source and repository images. Agents can consult it without internet access. Reading copies use local documentation links; upstream originals, licensing metadata and checksums are retained.

The documentation is pinned to an upstream commit separately from the reveal.js 6.0.2 runtime. It includes reference material for integrations that are not bundled in the deck. Remote videos, the commercial course and linked third-party resources are not mirrored. The documentation remains in the skill, so generated decks keep their existing size.

Verify the snapshot offline:

```sh
python3 skills/reveal-deck/scripts/vendor_docs.py --check skills/reveal-deck/references/revealjs
```

## Development checks

```sh
python3 -m unittest discover -s tests -v
python3 skills/reveal-deck/scripts/validate_deck.py skills/reveal-deck/examples/signal-demo
```

See [the demo review](skills/reveal-deck/examples/REVIEW.md) for completed browser checks and environment limitations, and [the contact sheet](skills/reveal-deck/examples/previews/contact-sheet.jpg) for all eight slides.

Reporting samples: [monthly Orchard](skills/bento-report/examples/monthly-status-orchard.svg), [monthly Signal](skills/bento-report/examples/monthly-status-signal.svg), [quarterly Orchard](skills/bento-report/examples/quarterly-review-orchard.svg), [quarterly Signal](skills/bento-report/examples/quarterly-review-signal.svg), and [preview comparison](skills/bento-report/examples/reporting-comparison.jpg). Editable sources: [monthly JSON](skills/bento-report/examples/monthly-status.json) and [quarterly JSON](skills/bento-report/examples/quarterly-review.json). See [report planning](skills/bento-report/references/report-planning.md) and [visual schemas](skills/bento-report/references/report-visuals.md) for recommendations and data requirements.

Interactive bento examples: [Orchard detail zoom](skills/bento-report/examples/interactive-orchard.html), [Signal detail zoom](skills/bento-report/examples/interactive-signal.html), and [editable detail data](skills/bento-report/examples/interactive-report.json). Use `--interactive` with an HTML output path; see [detail-view guidance](skills/bento-report/references/interactive-details.md).

## Matching deck and report styles

Use `--theme folio` or `--theme blueprint` with either generator. Each skill ships its own assets and works independently offline. Both families support the existing motion components and report detail viewer.

| Style | Character | Deck | Report | Detail viewer |
| --- | --- | --- | --- | --- |
| Folio | Ivory, charcoal, terracotta; editorial Geist typography | [Five-slide demo](skills/reveal-deck/examples/folio-demo/index.html) | [Quarterly SVG](skills/bento-report/examples/quarterly-review-folio.svg) | [Interactive HTML](skills/bento-report/examples/interactive-folio.html) |
| Blueprint | Navy, cyan, fine grids; JetBrains Mono | [Five-slide demo](skills/reveal-deck/examples/blueprint-demo/index.html) | [Quarterly SVG](skills/bento-report/examples/quarterly-review-blueprint.svg) | [Interactive HTML](skills/bento-report/examples/interactive-blueprint.html) |

[Visual comparison](skills/reveal-deck/examples/paired-previews/theme-comparison.jpg). The two reports use the same fictional quarterly dataset, so the styling can be compared directly. See the [deck theme guidance](skills/reveal-deck/references/themes.md) and [report style guidance](skills/bento-report/references/styles.md) for recommended use.

```sh
python3 skills/reveal-deck/scripts/build_theme_demo.py ./folio-deck --theme folio
python3 skills/bento-report/scripts/render_report.py skills/bento-report/examples/quarterly-review.json ./blueprint-report.svg --theme blueprint
```

## Brand identities and reliable delivery

Browse the self-contained identity sheets for [Folio](skills/bento-report/assets/brand/folio.html), [Blueprint](skills/bento-report/assets/brand/blueprint.html), [Signal](skills/bento-report/assets/brand/signal.html), and [Orchard](skills/bento-report/assets/brand/orchard.html). Each brings typography, palette, metrics, timelines, tasks, tables and motion together. Orchard is report-only; the other identities also ship inside the deck skill. [Saved previews](brand-previews/) provide a quick visual reference.

Both skills include browser preflight and delivery packaging with artifact-bound QA records: [deck quality workflow](skills/reveal-deck/references/quality.md) and [report quality workflow](skills/bento-report/references/quality.md). Reports also support stable-ID revision reviews and versioned input contracts. The [evaluation harness](evaluations/README.md) provides six realistic authoring tasks with explicit editorial rubrics; it does not claim an independent agent benchmark has been completed.

Check generated tooling and identity sheets for drift:

```sh
python3 scripts/sync_quality_tools.py --check
python3 scripts/build_brand_identity.py --check
node tests/test_preflight.cjs
node tests/test_detail_viewer.cjs
node tests/test_deck_motion.cjs
```
