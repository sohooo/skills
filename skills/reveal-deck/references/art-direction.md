# Art direction and narrative motion

Start with a claim, its evidence, the scope/caveat and the audience's next step. Give each slide one job. Decide what to remove before adding another visual. Supporting detail belongs in notes or a companion report.

The six-slide `examples/flagship-slides.html` is the short narrative starting point. `signal-demo` remains the component catalog, including the twelve monthly atlas states. Do not reproduce that length for every keynote.

## Theme composition

- **Signal:** sparse posters, isolated objects and strong shifts in scale. Use contrast and silence between dense explanations.
- **Folio:** editorial asymmetry, marginal labels, warm rules and oversized evidence. The poster and result scenes use different alignments from the technical family.
- **Blueprint:** systems, fine annotation rails and overview-to-detail explanations. Confine construction grids to intentional illustration surfaces.

The shared `scene`, `poster`, `system`, `result`, `adoption`, and `decision` classes are working narrative compositions, not mandatory slide types. `examples/flagship-slides.html` demonstrates their markup. Add deck-specific compositions in `deck.css`; do not force unrelated material into a demo layout.

## Motion vocabulary

Choose a transition because it explains a relationship:

- **Focus:** keep the system visible while emphasizing its relevant part.
- **Transform:** preserve object identity while showing a changed mechanism.
- **Accumulate:** reveal dated evidence progressively; use the existing year timeline when dates matter.
- **Resolve:** connect the evidence to a conclusion and an explicit next step.

The flagship preserves Draft → Review → Publish across two scenes, expands the changed review stage, then uses one count-up for the primary result. Its adoption numbers stay static to give the audience a pause. Avoid animating every metric or adding ambient motion behind factual marks. Reduced motion, backward navigation and print must retain the meaning.

## One source, portable variants

```sh
python3 scripts/build_showcase.py ./showcase --theme folio
```

`build_showcase.py` renders the maintained flagship fragment with the selected theme. The theme can alter composition without duplicating the narrative. Each output remains independently portable with local fonts and runtime.

`assets/themes/components.css` owns shared components and semantic `--accent` / `--accent-text` tokens. Theme files hold identity overrides. The generator copies the shared stylesheet and selected theme into every deck; there is no cross-skill runtime dependency. Older exported decks keep their own copies until explicitly updated.

## Intentional regeneration

`create_deck.py --replace --slides slides.html OUTPUT` regenerates a deck marked by the current generator. It validates the new output before swapping directories, retains `deck.css` and custom files, and saves the preceding HTML as `index.previous.html`. It replaces the authored entrypoint, runtime and selected theme; it does not merge HTML edits. Keep custom composition edits in `deck.css` and keep the source fragment under version control. Symlink targets/content are refused. Unmarked older decks should be edited in place or generated into a new directory.
