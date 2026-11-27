# Themes

A theme is a directory under `assets/themes/<name>/`, containing `theme.css` and `theme.json`. The generator discovers these directories; no registry code needs changing. It copies the selected theme and the complete vendor bundle into each deck. Only Signal is included in this first version.

## Signal

Inspired by the composition and pacing of [Vercel's SHIP SF Opening Keynote](https://www.youtube.com/watch?v=mocT5tlLKG0), interpreted through original geometry rather than copied slides or branding. The reference was sampled visually, not fully watched. Black canvases, isolated objects and sparse comparison layouts informed this theme; photography, glows and 3D renders were deliberately excluded per the original design brief.

- Canvas: 1600 × 900. Use roughly 100 px safe margins and a consistent alignment grid. The browser scales the canvas; do not reflow a keynote into a mobile webpage.
- Colors: ink `#111216`, warm paper `#f1f0e9`, blue `#2463eb`. On dark slides use lighter blue `#759bff` for text; the solid blue is primarily a shape fill. Light slides use darker blue text.
- Type: vendored JetBrains Mono regular/medium for headlines, code, numerals and labels; Geist regular/medium for supporting prose. Use mostly regular weight. Other weights are not shipped.
- Scale: headline 76–132 px, supporting prose 32 px, diagram labels 28–30 px, secondary captions 20 px. Do not use caption sizes for essential explanations.
- Visuals: flat geometric objects, thin rules, clean connectors, original vector diagrams. One dominant idea and clear hierarchy per slide. Avoid decorative gradients, stock photos and generic iconography.
- Rhythm: alternate title posters, isolated objects, systems, detail views, light interludes, large numerals and quiet conclusions. A connected scene may keep its layout for continuity; do not force a new layout on every animation state.
- Motion: 750 ms Auto-Animate, ease out. Match semantically persistent objects explicitly. Fade between unrelated scenes. Avoid perpetual motion, bouncing, or animation that makes the presenter wait unnecessarily.

The eight-slide demo shows one possible narrative, not a fixed deck length. Its code is illustrative and its zero refers specifically to network dependencies during viewing.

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
