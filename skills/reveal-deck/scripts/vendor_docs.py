#!/usr/bin/env python3
"""Import or verify an offline revealjs.com Markdown snapshot; no network code.

Import a pinned official GitHub source tarball into a NEW directory. Preserve
original source bytes, produce locally linked reading copies, and hash every file.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
from urllib.parse import urlsplit


def digest(data):
    return hashlib.sha256(data).hexdigest()


def local_url(url, pages):
    parsed = urlsplit(url)
    if parsed.netloc and parsed.netloc not in ('revealjs.com', 'www.revealjs.com'):
        return url
    if parsed.scheme and parsed.scheme not in ('https', 'http'):
        return url
    if not parsed.netloc and not url.startswith('/'):
        return url
    slug = parsed.path.strip('/') or 'index'
    if slug + '.md' in pages and not parsed.query:
        return slug + '.md' + ('#' + parsed.fragment if parsed.fragment else '')
    if parsed.path.startswith('/images/'):
        return '..' + parsed.path
    # Live demo routes are online references, not broken local paths.
    return url if parsed.netloc else 'https://revealjs.com' + url


def reading_copy(source, filename, revision, pages):
    text = re.sub(r'\A---\n.*?\n---\n', '', source, count=1, flags=re.S).lstrip('\n')
    text = text.replace('{% raw %}\n', '').replace('{% endraw %}\n', '')
    lines = []
    fence = None
    for line in text.splitlines(keepends=True):
        marker = re.match(r'^\s*(`{3,}|~{3,})', line)
        if marker:
            if fence is None:
                fence = marker[1]
            elif marker[1][0] == fence[0] and len(marker[1]) >= len(fence):
                fence = None
            lines.append(line)
            continue
        if fence is None:
            line = re.sub(r'(\]\()([^\s)]+)', lambda m: m[1] + local_url(m[2], pages), line)
            line = re.sub(r'((?:href|src)=[\'\"])([^\'\"]+)', lambda m: m[1] + local_url(m[2], pages), line)
        lines.append(line)
    return ('> Offline reading copy. [Index](../INDEX.md) · '
            f'[Original source](../upstream/{filename}) · '
            f'[Upstream revision](https://github.com/reveal/revealjs.com/blob/{revision}/src/{filename})\n\n'
            + ''.join(lines))


def import_archive(archive, output, revision, runtime):
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('Use a full 40-character commit SHA')
    if output.exists():
        raise ValueError('Output must not exist; generate elsewhere and review before replacing a snapshot')
    with tarfile.open(archive) as tar:
        members = [m for m in tar.getmembers() if m.isfile()]
        top = {PurePosixPath(m.name).parts[0] for m in members}
        if len(top) != 1 or not next(iter(top)).endswith('-' + revision):
            raise ValueError('Archive root does not match the requested commit')
        files = {}
        for m in members:
            path = PurePosixPath(m.name)
            if '..' in path.parts or path.is_absolute():
                raise ValueError('Unsafe archive path')
            files[str(PurePosixPath(*path.parts[1:]))] = tar.extractfile(m).read()
    package = json.loads(files['package.json'])
    if package.get('license') != 'MIT':
        raise ValueError('Unexpected upstream license; review before importing')
    pages = {PurePosixPath(p).name: data for p, data in files.items()
             if p.startswith('src/') and len(PurePosixPath(p).parts) == 2 and p.endswith('.md')}
    if not pages:
        raise ValueError('No English Markdown documentation pages found')
    generated = {}
    for name, data in sorted(pages.items()):
        generated['upstream/' + name] = data
        generated['pages/' + name] = reading_copy(data.decode(), name, revision, pages).encode()
    for name, data in files.items():
        if name.startswith('images/'):
            generated[name] = data
    for name in ('package.json', 'src/_data/navigation.json', 'src/llms.txt.njk', 'src/_includes/demo.html'):
        generated['upstream/' + PurePosixPath(name).name] = files[name]
    # Make the full demo source readable without a live site or executable embeds.
    generated['pages/demo.md'] = ('# Official demonstration source\n\n'
        '> Reference markup, not a standalone runnable deck. '
        '[Index](../INDEX.md) · [Original](../upstream/demo.html)\n\n'
        '````html\n' + files['src/_includes/demo.html'].decode() + '\n````\n').encode()
    navigation = json.loads(files['src/_data/navigation.json'])
    missing = []
    for section in navigation['sections']:
        for item in section['items']:
            url = urlsplit(item['url'])
            slug = url.path.strip('/') or 'index'
            if not url.netloc and not url.query and slug + '.md' not in pages:
                missing.append(item['url'])
    if missing:
        raise ValueError('Navigation pages missing from archive: ' + ', '.join(missing))
    license_text = (Path(__file__).resolve().parents[1] / 'assets/vendor/reveal/LICENSE').read_text()
    generated['LICENSE.txt'] = (
        'Documentation: Hakim El Hattab and contributors.\n'
        'The documentation repository declares MIT in package.json, preserved in upstream/.\n'
        'No standalone LICENSE file is present in this documentation revision.\n'
        'The following MIT notice is reproduced from the same author\'s bundled reveal.js runtime;\n'
        'it is not represented as a file supplied by the documentation repository.\n\n' + license_text).encode()
    titles = {}
    for name, data in pages.items():
        match = re.search(r'^title:\s*(.+)$', data.decode(), re.M)
        titles[name] = match[1].strip('"\'') if match else name[:-3]
    index = f'''# Offline reveal.js developer documentation

Complete English Markdown page set from the [official documentation repository](https://github.com/reveal/revealjs.com/tree/{revision}), pinned to `{revision}`. Includes {len(pages)} upstream pages, the full demonstration source, and repository images. This is documentation to read, not a runnable mirror of the website.

## Start here

- [Markup](pages/markup.md), [layout](pages/layout.md), [configuration](pages/config.md)
- [Auto-Animate](pages/auto-animate.md), [fragments](pages/fragments.md), [transitions](pages/transitions.md)
- [API](pages/api.md), [events](pages/events.md), [initialization](pages/initialization.md)
- [Plugins](pages/plugins.md), [plugin development](pages/creating-plugins.md)
- [Speaker view](pages/speaker-view.md), [PDF export](pages/pdf-export.md)

Read only the pages relevant to the current task. Search locally, for example:

```sh
rg -n 'data-auto-animate|autoAnimateDuration' pages/
rg -n 'pdfSeparateFragments|showNotes' pages/
```

## Version and offline boundaries

The bundled runtime is **reveal.js {runtime}**. The documentation site tracks development independently; this commit is an exact documentation snapshot, not a release-tagged {runtime} manual. Verify version badges, option behavior and plugin availability against the vendored runtime when needed.

The skill ships core and speaker notes only. Documentation for other plugins, React, math, multiplex, npm installation and remote media describes upstream capabilities, not additional installed dependencies. Follow the skill's offline constraints when using those examples; never copy a remote dependency into a deck without vendoring it first.

All English Markdown pages in the source archive are included, including the home and course landing pages for completeness. Translations, the commercial video course, linked third-party manuals/wiki/release history, remote images/videos, and executable website demos are outside this snapshot. No network access is needed to read the prose or code. Some embedded illustrations remain online references; the live demos are available as source markup.

## Provenance and maintenance

- `upstream/` preserves the original page bytes, navigation, package license declaration, agent index and demo source.
- `pages/` removes site frontmatter and Nunjucks raw delimiters and rewrites documentation links and local image paths outside code fences. Prose, tables and examples are retained; upstream HTML examples remain source HTML inside Markdown.
- Code fences are unchanged. Internal documentation hyperlinks resolve to local pages. Live demo query URLs and third-party URLs remain online references. Website-specific heading attributes and fragments are retained; anchor rendering may vary between Markdown viewers.
- `images/` contains all images shipped in the documentation repository, unchanged.
- `manifest.json` records the commit, archive SHA-256, source inventory and per-file checksums.
- [License and attribution](LICENSE.txt); upstream declares MIT in [package.json](upstream/package.json).

Verify this snapshot without network access:

```sh
python3 ../../scripts/vendor_docs.py --check .
```

To update, download an official source archive pinned to a full commit SHA, then import into a new directory and review the diff. Never fetch documentation during ordinary authoring:

```sh
python3 /path/to/reveal-deck/scripts/vendor_docs.py \\
  --archive /path/to/revealjs.com-COMMIT.tar.gz \\
  --revision COMMIT --runtime-version {runtime} --output /tmp/revealjs-docs-next
```

## All pages

'''
    for name in sorted(pages):
        index += f'- [{titles[name]}](pages/{name})\n'
    index += '- [Official demo markup](pages/demo.md)\n'
    generated['INDEX.md'] = index.encode()
    manifest = {
        'repository': 'https://github.com/reveal/revealjs.com',
        'revision': revision,
        'archive_url': f'https://codeload.github.com/reveal/revealjs.com/tar.gz/{revision}',
        'archive_sha256': digest(archive.read_bytes()),
        'runtime_version': runtime,
        'license': 'MIT (declared in upstream/package.json)',
        'english_source_pages': sorted(pages),
        'sha256': {name: digest(data) for name, data in sorted(generated.items())}
    }
    generated['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    for name, data in generated.items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return len(pages)


def verify(root):
    manifest = json.loads((root / 'manifest.json').read_text())
    errors = []
    for name, expected in manifest['sha256'].items():
        target = root / name
        if not target.is_file() or digest(target.read_bytes()) != expected:
            errors.append('Checksum mismatch: ' + name)
    actual = {p.name for p in (root / 'upstream').glob('*.md')}
    if actual != set(manifest['english_source_pages']):
        errors.append('Upstream page inventory mismatch')
    for name in manifest['english_source_pages']:
        if not (root / 'pages' / name).is_file():
            errors.append('Missing reading copy: ' + name)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', type=Path, help='Verify an existing snapshot offline')
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--revision')
    parser.add_argument('--runtime-version', default='6.0.2')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.check:
        errors = verify(args.check)
        if errors:
            parser.exit(1, '\n'.join(errors) + '\n')
        print('PASS: documentation inventory and all snapshot checksums')
    else:
        if not all((args.archive, args.revision, args.output)):
            parser.error('Import requires --archive, --revision and --output')
        try:
            count = import_archive(args.archive, args.output, args.revision, args.runtime_version)
        except ValueError as error:
            parser.error(str(error))
        print(f'Imported {count} English Markdown pages into {args.output}')


if __name__ == '__main__':
    main()
