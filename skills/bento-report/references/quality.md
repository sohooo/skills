# Quality, revisions and delivery

Normal generation remains offline and standard-library-only. Browser preflight is an optional authoring tool: it needs a modern browser and a local HTTP server, not Playwright, npm, a cloud service or a model API. Python, the browser and the agent itself are environment prerequisites.

## Measured visual preflight

```sh
python3 scripts/quality.py preflight ARTIFACT ./review --width 1280 --height 720
python3 -m http.server 8000 --bind 127.0.0.1 --directory ./review
```

Use a deck directory or a self-contained SVG/HTML file as `ARTIFACT`. Open the review's `index.html` on localhost, choose **Run checks**, then **Save findings**. The helper copies the artifact into a new review directory; it does not edit the original. New destinations are required. Standalone HTML inputs must already embed their dependencies; pass a directory with `index.html` for a multi-file deck.

The browser waits for fonts, visits deck slides and fragments, and checks text-box overflow, canvas overflow, clipped text, possible text collisions, small type at the chosen viewport and loaded external resources. A deck that fails to initialize cannot receive a pass. Source hashes bind findings to the exact reviewed artifact. A modified artifact needs a new preflight.

Errors require correction. Warnings require judgment: intentional overlapping text or secondary captions below 12 px can be acceptable, but essential evidence must remain readable. Inspect the actual output and intended delivery size. Do not automatically shrink type, omit facts or suppress warnings to get a green result. `measured-pass` means the implemented geometry checks found no issues; it does not certify factual accuracy, contrast, editorial quality, all animation states or accessibility. Timed yearly timelines need separate review of their later states. Loaded-resource inspection is not a network-disabled test. Print and OS motion preference checks are separate.

## Delivery bundle

```sh
python3 scripts/quality.py package ARTIFACT ./delivery.zip \
  --source EDITABLE_SOURCE --preview preview.jpg --qa preflight.json \
  --destination screen
```

The ZIP includes the complete artifact, editable source, preview, optional preflight record, checksum inventory, opening instructions and a delivery record with verification limits. It refuses overwrites, source symlinks and stale preflight records. Omit `--qa` only when no browser measurement was possible; the bundle records `unverified` instead of implying success.

Use `--destination email` with a PNG/JPEG preview; email rendering of SVG is not assumed. Use `--destination print` with a reviewed printable deliverable. That label does not create a PDF or certify page breaks. Review the actual PDF or print destination when it matters; never present a preset as a completed export.

## Editorial quality gate

Review the whole deck as a contact sheet or the report at its final reading size. Can a reader identify the finding, evidence, scope and next action? Does motion explain a relationship? Remove redundant labels, decorative competition and repeated claims. Keep one short flagship as the starting point; use component catalogs only to select patterns.

For realistic agent evaluations in the collection repository, see `evaluations/README.md`. Those tasks and their rubrics are development tools; installed skills do not depend on that repository folder. Separate structural tests from independent editorial evaluation, and do not claim unrun checks.

## Recurring report revisions

```sh
python3 scripts/revise_report.py previous.svg next-source.json prepared.json --review changes.json
```

The previous input can be report JSON or a generated SVG with embedded metadata. The candidate is curated new-period JSON. Stable card IDs preserve omitted explicit grids, roles, variants and labels. Theme and delivery settings are retained unless the candidate explicitly changes them. SVG input preserves the resolved previous layout and theme. The renderer also accepts source-level `theme`; `--theme` overrides it.

Inspect added/removed cards, field changes, altered comparison scopes and unchanged claims or source references in a new period. These are review prompts, not automatic declarations of stale facts. The helper never invents a baseline, rolls dates forward, computes a new metric or silently keeps a removed card. Render and validate the prepared data after review; more content can require a deliberate layout change.

## Data contracts

The structural contracts are [report.schema.json](schemas/report.schema.json) and [theme.schema.json](schemas/theme.schema.json). They support editor completion and external JSON Schema validation. Runtime semantic checks additionally enforce dates, finite values, chart reconciliation, sources and layout.

`schema_version: 1` is current. Omitted versions are legacy v1; unknown versions are rejected. Preserve stable IDs and metric definitions. Additional authoring metadata is allowed; this is not a closed schema or a promise that every additional key changes rendering. Future breaking changes require an explicit migration rather than silently reinterpreting saved reports.
