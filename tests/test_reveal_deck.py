"""Behavioral tests for portable generation and validation; standard library only."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'skills/reveal-deck'
sys.path.insert(0, str(SKILL / 'scripts'))
from validate_deck import validate


class DeckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def generate(self, *args, skill=SKILL):
        return subprocess.run([sys.executable, str(skill / 'scripts/create_deck.py'), *map(str,args)], capture_output=True, text=True)

    def test_generation_from_relocated_skill_and_portable_output(self):
        installed = self.root / 'installed skill'
        shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns('examples', '__pycache__'))
        out = self.root / 'deck'
        result = self.generate(out, '--title', 'A < B & C', skill=installed)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('<title>A &lt; B &amp; C</title>', (out / 'index.html').read_text())
        relocated = self.root / 'new location/deck'
        relocated.parent.mkdir()
        out.rename(relocated)
        self.assertEqual(validate(relocated), [])
        self.assertNotIn(str(installed), (relocated / 'index.html').read_text())

    def test_existing_destination_is_preserved(self):
        out = self.root / 'deck'
        out.mkdir()
        marker = out / 'index.html'
        marker.write_text('user content')
        result = self.generate(out)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(marker.read_text(), 'user content')

    def test_remote_or_missing_resources_fail_without_partial_output(self):
        for ref in ('https://example.com/asset.svg', 'missing.svg', '../outside.svg'):
            with self.subTest(ref=ref):
                fragment = self.root / 'source.html'
                fragment.write_text(f'<section><img src="{ref}" alt="Example"></section>')
                out = self.root / 'deck'
                result = self.generate(out, '--slides', fragment)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(out.exists())

    def test_repeated_scene_ids_allowed_but_duplicates_within_scene_fail(self):
        fragment = self.root / 'source.html'
        fragment.write_text('<section><div data-id="x"></div></section><section><div data-id="x"></div></section>')
        out = self.root / 'deck'
        self.assertEqual(self.generate(out, '--slides', fragment).returncode, 0)
        p = out / 'index.html'
        p.write_text(p.read_text().replace('<div data-id="x"></div>', '<div data-id="x"></div><div data-id="x"></div>', 1))
        self.assertTrue(any('Duplicate data-id' in p for p in validate(out)))

    def test_vendor_corruption_is_detected(self):
        out = self.root / 'deck'
        self.assertEqual(self.generate(out).returncode, 0)
        (out / 'vendor/reveal/reveal.js').write_text('corrupted')
        self.assertTrue(any('checksum mismatch' in p for p in validate(out)))

    def test_unknown_theme_rejected(self):
        result = self.generate(self.root / 'deck', '--theme', '../vendor')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'deck').exists())


if __name__ == '__main__':
    unittest.main()
