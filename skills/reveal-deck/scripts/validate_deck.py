#!/usr/bin/env python3
"""Check local asset references, slide IDs and vendor integrity. Not a browser test."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


class DeckHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
        self.styles = []
        self.ids = set()
        self.errors = []
        self.sections = 0
        self.scene_ids = []
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'section':
            self.sections += 1
            self.scene_ids.append(set())
        if tag == 'style':
            self.in_style = True
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                self.errors.append('Duplicate HTML id: ' + attrs['id'])
            self.ids.add(attrs['id'])
        if 'data-id' in attrs and self.scene_ids:
            if attrs['data-id'] in self.scene_ids[-1]:
                self.errors.append('Duplicate data-id within a slide: ' + attrs['data-id'])
            self.scene_ids[-1].add(attrs['data-id'])
        for attr in ('src', 'poster', 'data-background-image', 'data-background-video', 'data-background-iframe'):
            if attrs.get(attr):
                self.refs.append(attrs[attr])
        if tag == 'link' and attrs.get('href'):
            self.refs.append(attrs['href'])
        if tag == 'object' and attrs.get('data'):
            self.refs.append(attrs['data'])
        if tag in ('use', 'image'):
            for attr in ('href', 'xlink:href'):
                if attrs.get(attr):
                    self.refs.append(attrs[attr])
        if attrs.get('srcset'):
            # Keep authoring deterministic; use src with a local asset instead.
            self.errors.append('srcset is not supported by this validator; use a local src')
        if attrs.get('style'):
            self.styles.append(attrs['style'])

    def handle_endtag(self, tag):
        if tag == 'section' and self.scene_ids:
            self.scene_ids.pop()
        if tag == 'style':
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.styles.append(data)


def css_refs(text):
    return [m.group(2) for m in re.finditer(r'url\(\s*([\'\"]?)(.*?)\1\s*\)', text, re.I)] + re.findall(r'@import\s+[\'\"]([^\'\"]+)', text, re.I)


def validate(root):
    root = root.resolve()
    problems = []
    def check_ref(ref, owner):
        parsed = urlsplit(ref)
        if ref.startswith('#') or parsed.scheme == 'data':
            return
        if parsed.scheme or parsed.netloc or parsed.path.startswith('/'):
            problems.append(f'{owner.relative_to(root)}: nonportable resource {ref}')
            return
        target = (owner.parent / unquote(parsed.path)).resolve()
        if not target.is_relative_to(root):
            problems.append(f'{owner.relative_to(root)}: resource escapes deck: {ref}')
        elif not target.is_file():
            problems.append(f'{owner.relative_to(root)}: missing resource {ref}')
    if not (root / 'index.html').is_file():
        return ['Missing index.html']
    for p in root.rglob('*'):
        if p.is_symlink():
            problems.append(f'Symlink is not portable: {p.relative_to(root)}')
        if p.suffix in ('.html', '.svg'):
            parser = DeckHTML()
            parser.feed(p.read_text(encoding='utf-8'))
            if p.name == 'index.html' and not parser.sections:
                problems.append('No slide sections found')
            problems.extend(f'{p.relative_to(root)}: {e}' for e in parser.errors)
            for ref in parser.refs + css_refs('\n'.join(parser.styles)):
                check_ref(ref, p)
        if p.suffix == '.css':
            for ref in css_refs(p.read_text(encoding='utf-8')):
                check_ref(ref, p)
    manifest_path = root / 'vendor/manifest.json'
    if not manifest_path.exists():
        problems.append('Missing vendor/manifest.json')
    else:
        manifest = json.loads(manifest_path.read_text())
        for name, expected in manifest['sha256'].items():
            path = root / 'vendor' / name
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                problems.append('Vendor checksum mismatch: ' + name)
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck', type=Path)
    args = parser.parse_args()
    problems = validate(args.deck)
    if problems:
        for problem in problems:
            print('ERROR:', problem)
        raise SystemExit(1)
    print('PASS: local references, slide IDs, and vendor checksums. Browser review still required.')


if __name__ == '__main__':
    main()
