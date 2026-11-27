#!/usr/bin/env python3
"""Create a standalone reveal.js deck from the vendored assets. Python 3.9+."""
import argparse
import html
import json
from pathlib import Path
import shutil
import tempfile

SKILL = Path(__file__).resolve().parents[1]
ASSETS = SKILL / 'assets'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New output directory (must not exist)')
    parser.add_argument('--title', default='Untitled presentation')
    parser.add_argument('--theme', default='signal')
    parser.add_argument('--slides', type=Path, help='Trusted HTML fragment containing slide sections')
    args = parser.parse_args()
    themes = {p.name: p for p in (ASSETS / 'themes').iterdir() if p.is_dir()}
    if args.theme not in themes:
        parser.error('Unknown theme. Available: ' + ', '.join(sorted(themes)))
    output = args.output.expanduser().absolute()
    if output.exists():
        parser.error(f'Refusing to overwrite existing path: {output}')
    source = args.slides or ASSETS / 'starter/slides.html'
    slides = source.read_text(encoding='utf-8')
    config = json.loads((themes[args.theme] / 'theme.json').read_text())
    template = (ASSETS / 'starter/index.html').read_text()
    # Insert content last, so literal template-like text in supplied HTML survives.
    rendered = template.replace('@@THEME@@', args.theme).replace('@@TITLE@@', html.escape(args.title)).replace('@@SLIDES@@', slides)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix='.reveal-deck-', dir=output.parent))
    try:
        shutil.copytree(ASSETS / 'vendor', temporary / 'vendor')
        shutil.copytree(themes[args.theme], temporary / 'themes' / args.theme)
        for name in ('deck.js', 'deck.css'):
            shutil.copy2(ASSETS / 'starter' / name, temporary / name)
        (temporary / 'index.html').write_text(rendered, encoding='utf-8')
        (temporary / 'deck-config.js').write_text('window.DECK_CONFIG = ' + json.dumps(config, indent=2) + ';\n', encoding='utf-8')
        (temporary / 'PRESENTING.txt').write_text(
            'Open index.html in a modern browser. No internet or installation required.\n'
            'Arrow keys / Space: advance. Left / Shift+Space: back. Escape: overview. F: fullscreen.\n'
            'For speaker notes: serve this directory with python3 -m http.server 8000 --bind 127.0.0.1\n'
            'Then open http://127.0.0.1:8000 and press S; allow the local speaker popup.\n'
            'For PDF: open index.html?print-pdf via the local server and print landscape,\n'
            'with background graphics enabled and browser headers/footers disabled.\n'
            'Reduced motion follows your operating-system preference.\n'
            'Edit index.html and deck.css. Keep vendor/ and themes/ beside index.html.\n', encoding='utf-8')
        from validate_deck import validate
        problems = validate(temporary)
        if problems:
            parser.error('Invalid generated deck:\n' + '\n'.join(problems))
        # Recheck before rename to avoid replacing a directory created meanwhile.
        if output.exists():
            parser.error(f'Output appeared while generating: {output}')
        temporary.rename(output)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    print(output / 'index.html')


if __name__ == '__main__':
    main()
