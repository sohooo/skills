# skills

A collection of portable skills for use across projects.

## Available skills

| Skill | Purpose |
| --- | --- |
| [reveal-deck](skills/reveal-deck/SKILL.md) | Create offline reveal.js keynotes with reusable themes, local fonts and connected scene animations. |

## Use a skill

Copy the entire skill directory into your agent's skill directory, or point your agent to its `SKILL.md`. For Codex, a project-local installation is `.agents/skills/reveal-deck/`; a personal installation is `~/.codex/skills/reveal-deck/`. Include its assets, scripts and references, not just the Markdown entrypoint.

Example request:

> Use $reveal-deck to turn this content into a 10-minute keynote using the Signal theme. Keep all assets local and include speaker notes.

## Try the demo

Open [the Signal demo](skills/reveal-deck/examples/signal-demo/index.html) in a browser, keeping its sibling files in place. Arrow keys advance through eight slides and two code reveals. The demo is self-contained; it does not use CDNs or remotely hosted fonts.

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

Edit the generated `index.html` and `deck.css`, or pass `--slides path/to/slides.html` with authored slide sections. The generator refuses to overwrite existing output. Copy or ZIP the whole generated folder to share it.

## Themes and dependencies

Signal is the first theme: near-black and warm-white canvases, blue geometry, JetBrains Mono and Geist. New themes live under `assets/themes/` with CSS, metadata and authoring guidance. See [the theme contract](skills/reveal-deck/references/themes.md).

Runtime dependencies and fonts are checked into `assets/vendor/`, together with their licenses and a version/source/checksum manifest. The demo includes its own copy so it can travel independently. Browser and Python installations are prerequisites, not vendored applications. Optional screenshot/test tools are not required to generate or view a deck.

## Development checks

```sh
python3 -m unittest discover -s tests -v
python3 skills/reveal-deck/scripts/validate_deck.py skills/reveal-deck/examples/signal-demo
```

See [the demo review](skills/reveal-deck/examples/REVIEW.md) for completed browser checks and environment limitations, and [the contact sheet](skills/reveal-deck/examples/previews/contact-sheet.jpg) for all eight slides.
