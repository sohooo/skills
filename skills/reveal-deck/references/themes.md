# Themes

A theme is a directory under `assets/themes/<name>/`, containing `theme.css` and `theme.json`. The generator discovers these directories; no registry code needs changing. It copies the selected theme and the complete vendor bundle into each deck. Included themes are Signal, Folio and Blueprint. Folio and Blueprint have matching bento-report styles with the same names and base palette tokens.

## Signal

Inspired by the composition and pacing of [Vercel's SHIP SF Opening Keynote](https://www.youtube.com/watch?v=mocT5tlLKG0), interpreted through original geometry rather than copied slides or branding. The reference was sampled visually, not fully watched. Black canvases, isolated objects and sparse comparison layouts informed this theme; photography, glows and 3D renders were deliberately excluded per the original design brief.

- Canvas: 1600 × 900. Use roughly 100 px safe margins and a consistent alignment grid. The browser scales the canvas; do not reflow a keynote into a mobile webpage.
- Colors: ink `#111216`, warm paper `#f1f0e9`, blue `#2463eb`. On dark slides use lighter blue `#759bff` for text; the solid blue is primarily a shape fill. Light slides use darker blue text.
- Type: vendored JetBrains Mono regular/medium for headlines, code, numerals and labels; Geist regular/medium for supporting prose. Use mostly regular weight. Other weights are not shipped.
- Scale: headline 76–132 px, supporting prose 32 px, diagram labels 28–30 px, secondary captions 20 px. Do not use caption sizes for essential explanations.
- Visuals: flat geometric objects, thin rules, clean connectors, original vector diagrams. One dominant idea and clear hierarchy per slide. Avoid decorative gradients, stock photos and generic iconography.
- Rhythm: alternate title posters, isolated objects, systems, detail views, light interludes, large numerals and quiet conclusions. A connected scene may keep its layout for continuity; do not force a new layout on every animation state.
- Motion: 750 ms Auto-Animate, ease out. Match semantically persistent objects explicitly. Fade between unrelated scenes. Avoid perpetual motion, bouncing, or animation that makes the presenter wait unnecessarily.

The Signal demo shows one possible narrative, not a fixed deck length. Its code is illustrative and its zero refers specifically to network dependencies during viewing.

## Theme contract

`theme.json` contains:

```json
{
  "name": "signal",
  "label": "Signal",
  "description": "Short visual description",
  "width": 1600,
  "height": 900,
  "background": "#111216",
  "lightBackground": "#f1f0e9",
  "autoAnimateDuration": 0.75,
  "autoAnimateEasing": "cubic-bezier(0.22, 1, 0.36, 1)",
  "fonts": ["JetBrains Mono", "Geist"]
}
```

The runtime uses canvas, fonts and animation settings. Background fields describe the palette; apply background colors in CSS and `data-background-color` in slide markup. Theme CSS must set `body.reveal-viewport` explicitly because reveal.js has its own viewport background rule.

Preserve the starter's shared class meanings (`positioned`, `eyebrow`, `caption`, `muted`, `accent`, `node`, `connector`, `light`) if the new theme should style existing compositions. Theme-specific compositions can introduce additional classes. Swapping CSS alone cannot guarantee that every custom composition fits a different font or canvas: review and adapt the content when switching themes.

Keep deck-specific changes in `deck.css`. To add a reusable theme, create its directory, vendor any new fonts with licenses and checksums, add its guidance here, and verify a generated example. Do not create unused theme variants in advance.


## Folio — warm editorial

Choose `--theme folio` for strategy, research, product narratives and leadership updates that benefit from a calmer paper-like setting. Ivory `#f6f1e8`, charcoal `#292620` and terracotta `#a34127` match the Folio bento palette. Geist headlines and body copy provide an editorial voice; JetBrains Mono remains on labels, code and animated numerals. Fine warm rules, modest 8 px corners and the circular `.brand-mark` distinguish this family. Keep surfaces flat and give evidence generous whitespace.

The default canvas is light. `.light` is a slightly brighter paper interlude (`data-background-color="#fffdf8"`), not an automatic inversion. For a dark contrast scene, use `.contrast` and an explicit `data-background-color="#292620"`; inspect any custom diagrams against that background. `examples/folio-demo/` includes five portable demonstration slides.

## Blueprint — technical drawing board

Choose `--theme blueprint` for engineering, architecture, infrastructure and technical roadmap communication. Navy `#091b2d`, pale ink `#e4f4ff` and cyan `#72e0ef` match the Blueprint bento palette. JetBrains Mono leads headlines, prose, code and figures. Fine construction grids, sharp 3 px corners and outlined rectangular marks make it visibly distinct from monochrome Signal. Limit grids to `.brand-frame` or intentional diagram surfaces; do not put dense patterns behind charts or small labels.

For light interludes use `.light` with `data-background-color="#e4f4ff"`; this switches text to dark navy. `examples/blueprint-demo/` demonstrates opening typography, Auto-Animate, code, count-up metrics and a timed year review.

## Coordinating formats

Use the same theme name for the deck and bento report. Their shared `background`, `surface`, `ink`, `muted`, `line` and `accent` values are tested for agreement (`theme.json` records the deck's `brand` palette). Composition remains format-specific: a report uses denser tiles while a keynote uses large, sparse scenes. Both skills retain their own theme and font assets; neither depends on the other's installation.

The new CSS files retain all existing component classes, including yearly timelines and dense atlases. Shared rules live in `assets/themes/components.css`; update them once and regenerate outputs. Each generated deck includes its own local copy. The five-slide sampler uses one `examples/theme-slides.html` template; generate a variant with `build_theme_demo.py OUTPUT --theme NAME`. Swapping a theme never rewrites hardcoded colors in authored slide markup; adjust those to the new theme's documented palette.
