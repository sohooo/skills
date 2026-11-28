# Authoring and verification

## Framework reference

Use the [offline documentation index](revealjs/INDEX.md) for the complete English upstream manual. It includes configuration defaults, API methods, plugin development, and animation examples. The documentation snapshot and runtime have separate pins; check their version notes when applying newer features. Documentation stays with the skill and is not copied into generated decks.

## Output anatomy

`index.html` contains the actual slides and speaker notes. `deck.css` holds deck-specific compositions. `deck.js` initializes reveal.js after local fonts load. `deck-config.js` contains theme defaults. `themes/` and `vendor/` contain all runtime assets. `PRESENTING.txt` gives presenter instructions.

Edit the HTML directly; no build step is needed. Use semantic headings, readable DOM text and descriptive labels for diagrams. Mark purely decorative geometry `aria-hidden="true"`. Add notes with `<aside class="notes">`; include source URLs there when supplied material requires attribution. Source hyperlinks may be online, but loading the deck must never depend on them.

## Connected scenes

```html
<section data-auto-animate data-auto-animate-id="system" aria-label="One component">
  <div class="positioned node active" data-id="engine"
       style="left:680px;top:330px;width:240px;height:240px">engine</div>
  <aside class="notes">Explain the component before expanding the system.</aside>
</section>
<section data-auto-animate data-auto-animate-id="system" aria-label="Component detail">
  <div class="positioned node detail" data-id="engine"
       style="left:100px;top:275px;width:1400px;height:440px">engine</div>
</section>
```

Keep matching `data-id` values on the same kind of element across adjacent scenes. A `data-id` may recur across slides but must be unique within each slide. Use regular HTML `id` only for globally unique anchors. An animation group (`data-auto-animate-id`) prevents unrelated scenes from matching accidentally.

Morph-style motion here means object position, size and supported CSS properties. It is not arbitrary path morphing. For diagrams, animate HTML wrappers or simple SVG groups and check the actual transition. Prefer deterministic states to a custom animation engine.

Fragments reveal a smaller point without changing the scene:

```html
<span class="fragment" data-fragment-index="0">First reveal</span>
<span class="fragment" data-fragment-index="1">Second reveal</span>
```

Do not nest important information only in animation. Every reveal must remain readable when reduced motion is on and in print. The runtime respects the OS reduced-motion preference, including changes during a presentation.

## Data-driven brand components

Use [data-motion.md](data-motion.md) for count-up metrics and the annual timeline. These are bundled declarative components driven by slide entry, with final static states for accessibility and print. Do not combine their visibility with fragment triggers.

## Offline constraints

- Use classic scripts, local CSS and local WOFF2 fonts; avoid ES module imports, fetch-based slide loaders and external Markdown for direct-file compatibility.
- Use inline SVG/CSS for simple diagrams. Bundle any real images or videos in a local `media/` folder. Avoid remote `<iframe>`, external SVG references, CDN scripts and font services.
- The speaker notes plugin is enabled over HTTP, disabled for `file://`, because a separate window needs a usable origin. Notes remain editable in the HTML. Localhost does not require internet.
- The skill bundles only reveal core and notes; no runtime syntax highlighter, charting, math or icon packages are required. Use escaped code with semantic spans for a small example. If a deck truly needs another library, vendor it and its license first.
- `vendor/manifest.json` records original archive URLs, versions, archive hashes and hashes of the files actually shipped. The marked and fitty entries retain licenses for code bundled upstream; their versions reflect the corresponding declared upstream dependency releases, not a claim that the minified bundle exposes exact dependency versions.
- Upgrading dependencies is an explicit maintenance operation. Download a pinned release, preserve licenses, regenerate checksums, then rerun browser and offline checks. Normal deck generation never updates dependencies.

## Verification

Run `scripts/validate_deck.py OUTPUT`. It checks HTML/CSS resource references, file existence, escaping the deck directory, duplicate identifiers and vendor checksums. It is not an HTML sanitizer, JavaScript network analyzer, or visual validator. Data URLs are permitted. Source hyperlinks are not fetched. Dynamic scripts and imported SVG content require browser review.

Then verify observable behavior in an available browser:

1. Inspect every slide at a consistent widescreen size. Check overflow, heading wraps, geometry, labels, alignment and contrast. Inspect code after every reveal.
2. Advance with keyboard and controls. Reverse through the detail scene and fragment states. Test overview and a direct slide URL. Confirm fonts have loaded before judging layout.
3. Start from a fresh cache/context with external requests blocked where the tooling allows. Verify all fonts, scripts and media still load. Inspect resource URLs and errors; distinguish this evidence from a true offline/network-disabled test.
4. Open `index.html` directly where permitted; separately test localhost speaker notes. If tooling blocks file URLs, report direct-file opening as unverified rather than bypassing that restriction.
5. Check reduced-motion behavior where emulation or user settings are available. Inspect the runtime/CSS fallback when not; label that as static verification.
6. Open `?print-pdf` through localhost, verify every slide and fragment is visible, and use browser print with background graphics, landscape and no browser headers/footers. The print view shows one page per slide; it cannot preserve motion.
7. Move or copy the entire folder to a different path and validate it again. No output reference should point into the installed skill.

Record only checks actually run. A successful static validator does not prove offline behavior, animation quality or print pagination. Save a contact sheet for review if screenshot tools are available; keep previews outside the portable runtime folder.
