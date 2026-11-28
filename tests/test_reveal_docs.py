"""Offline documentation completeness, link conversion, and reproducibility."""
import io
import json
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'skills/reveal-deck'
sys.path.insert(0, str(SKILL / 'scripts'))
from vendor_docs import import_archive, reading_copy, verify


class DocumentationTests(unittest.TestCase):
    def test_snapshot_integrity_and_navigation_coverage(self):
        root = SKILL / 'references/revealjs'
        self.assertEqual(verify(root), [])
        navigation = json.loads((root / 'upstream/navigation.json').read_text())
        from urllib.parse import urlsplit
        for section in navigation['sections']:
            for item in section['items']:
                url = urlsplit(item['url'])
                if not url.netloc and not url.query:
                    self.assertTrue((root / 'pages' / ((url.path.strip('/') or 'index') + '.md')).is_file(), item['url'])

    def test_reading_copy_preserves_code_and_rewrites_prose_links(self):
        code = '```html\n<a href="/api/">Example</a>\n```\n'
        source = '---\ntitle: Example\n---\n[API](/api/#methods)\n' + code
        result = reading_copy(source, 'example.md', 'a' * 40, {'api.md'})
        self.assertIn('[API](api.md#methods)', result)
        self.assertIn(code, result)
        self.assertNotIn('title: Example', result)

    def test_local_markdown_links_resolve(self):
        root = SKILL / 'references/revealjs'
        for page in [root / 'INDEX.md', *(root / 'pages').glob('*.md')]:
            text = re.sub(r'(?ms)^(`{3,}|~{3,}).*?^\1\s*$', '', page.read_text())
            for target in re.findall(r'\]\(([^\s)]+)', text):
                if ':' in target or target.startswith('#'):
                    continue
                self.assertFalse(target.startswith('/'), (page, target))
                self.assertTrue((page.parent / target.split('#')[0]).is_file(), (page, target))

    def test_import_is_reproducible_preserves_sources_and_refuses_overwrite(self):
        revision = 'a' * 40
        source = b'---\ntitle: Home\n---\n# Home\n\n[Config](/config/)\n'
        with tempfile.TemporaryDirectory() as temporary:
            tmp = Path(temporary)
            archive = tmp / 'docs.tar.gz'
            files = {
                'package.json': b'{"license":"MIT"}',
                'src/index.md': source,
                'src/config.md': b'---\ntitle: Config\n---\n# Config\n',
                'src/_data/navigation.json': b'{"sections":[{"items":[{"url":"/config/"}]}]}',
                'src/llms.txt.njk': b'# Docs',
                'src/_includes/demo.html': b'<section>Example</section>',
            }
            with tarfile.open(archive, 'w:gz') as tar:
                for name, data in files.items():
                    info = tarfile.TarInfo('revealjs.com-' + revision + '/' + name)
                    info.size = len(data)
                    tar.addfile(info, io.BytesIO(data))
            for name in ('a', 'b'):
                self.assertEqual(import_archive(archive, tmp / name, revision, '6.0.2'), 2)
                self.assertEqual(verify(tmp / name), [])
                self.assertEqual((tmp / name / 'upstream/index.md').read_bytes(), source)
            self.assertEqual((tmp / 'a/manifest.json').read_bytes(), (tmp / 'b/manifest.json').read_bytes())
            with self.assertRaises(ValueError):
                import_archive(archive, tmp / 'a', revision, '6.0.2')
            (tmp / 'a/pages/config.md').write_text('changed')
            self.assertTrue(verify(tmp / 'a'))
