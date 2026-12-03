---
name: reveal-deck
description: Create or edit offline reveal.js presentations from supplied content, with vendored fonts, reusable themes, and connected scene animations. Use for HTML slide decks and technology keynotes, not PowerPoint or Google Slides output.
---

# Reveal deck

Produce a portable, editable HTML deck using this skill's vendored reveal.js runtime and theme assets. The default theme is **Signal**. **Folio** (warm editorial) and **Blueprint** (technical navy/cyan) are coordinated with the same-named bento-report themes. Resolve all paths relative to this SKILL.md; do not assume the skill lives in the project being edited.

## Workflow

1. Read the supplied content and identify its audience, purpose, duration and important evidence. Infer reasonable defaults where possible. Preserve factual meaning, sources, units and uncertainty; do not invent metrics to fill layouts.
2. Storyboard before writing slide markup: one dominant idea per slide, an appropriate composition, and any objects shared with adjacent slides. Put supporting detail into speaker notes. Respect a requested review checkpoint; otherwise proceed through generation and review.
3. Read [art-direction.md](references/art-direction.md) for theme composition, narrative motion and the concise flagship. Read [authoring.md](references/authoring.md) for the markup, motion and offline constraints. Read [themes.md](references/themes.md) when choosing or extending a theme. Start with `examples/flagship-slides.html` for a six-slide story; use `examples/signal-demo/index.html` as a component catalog, not a mandatory narrative.
4. Generate a new deck with the helper below, then author its `index.html` and `deck.css`. For an existing deck, inspect it first and edit in place without overwriting custom content or replacing its theme unnecessarily.
5. Run the validator and review every slide in a browser, including intermediate reveals and backward navigation. Check text fit, contrast, visual rhythm and object continuity. Correct observed issues. See the verification checklist in authoring.md; clearly distinguish static checks from browser tests actually performed.
6. Deliver the whole output directory (or a ZIP of it), a link to its `index.html`, and a compact visual preview when available. Explain how to open it and disclose any unverified behavior. Never deliver just the HTML when it depends on sibling assets.

## Brand components

For headline metrics and annual activity reviews, read [data-motion.md](references/data-motion.md). The bundled runtime supports fixed 900 ms count-up figures and a date-driven year progress bar that reveals events on their calendar dates. For up to 30 short milestones, the same reference documents a dense month-panel atlas and `build_year_review.py`, which generates either twelve monthly steps or one continuous scene from a single JSON event list. Reduced-motion and print show completed states; the Signal demo includes working examples.

## Offline framework documentation

The [local reveal.js documentation index](references/revealjs/INDEX.md) contains the complete English upstream Markdown page set, code examples and API/configuration references. Consult it before browsing for framework details; read only the pages needed for the current task. It also records the pinned source revision and compatibility boundaries with the bundled runtime.

For common questions: [configuration](references/revealjs/pages/config.md), [Auto-Animate](references/revealjs/pages/auto-animate.md), [API](references/revealjs/pages/api.md), [plugins](references/revealjs/pages/plugins.md), and [PDF export](references/revealjs/pages/pdf-export.md). These are reference material, not permission to install packages or introduce online dependencies. Only core and notes are bundled; other documented integrations need their own local assets before use.

## Generate

Python 3.9+ and its standard library are sufficient. No npm install, bundler or network access is needed.

```sh
python3 /path/to/reveal-deck/scripts/create_deck.py ./presentation \
  --title 'Presentation title' --theme signal
python3 /path/to/reveal-deck/scripts/validate_deck.py ./presentation
```

`--slides /path/to/slides.html` accepts a trusted HTML fragment consisting of slide `<section>` elements. It is an authoring input, not a sanitizer for arbitrary third-party HTML. Escape code and plain text when converting source content into markup. The generator refuses to overwrite an existing destination.

The resulting `index.html` uses local classic scripts and embedded slide content. Open it directly for presenting. For the separate speaker-notes window, serve the output folder on localhost and press **S**:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory ./presentation
```

## Essential constraints

- Keep scripts, styles, fonts and media inside the output folder, with relative paths. Do not introduce CDNs, remote embeds, runtime fetching, external Markdown or absolute filesystem dependencies.
- Preserve the vendor licenses and manifest. Do not modify upstream runtime files to fix theme or layout problems.
- Use `data-auto-animate` and stable `data-id` values for connected scenes. Repeated objects should support the explanation, not decorate unrelated slides.
- Keep long detail in notes; avoid shrinking text to squeeze prose into a fixed layout. Allow necessary evidence to take multiple slides.
- Follow the chosen theme while varying composition. Signal's visual guidance is in themes.md; other themes may establish different rules.
- Offline viewing and offline generation of an already-authored deck require no downloads. The agent/model itself and optional QA tools are environment prerequisites, not bundled applications.

## Quality and brand reference

Read [quality.md](references/quality.md) for browser preflight, revision safeguards, versioned contracts and delivery bundles. Inspect the selected theme’s self-contained `assets/brand/<theme>.html` for typography, palette, major components and interaction specimens before creating a new visual direction. These sheets are visual references, not mandatory report layouts.
