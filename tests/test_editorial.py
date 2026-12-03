"""Editorial hierarchy, destination layouts, regeneration and real font measures."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
BENTO=ROOT/'skills/bento-report'
sys.path.insert(0,str(BENTO/'scripts'))
from render_report import render, text_width
from render_interactive import render_html
from editorial import tile_theme

class EditorialTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((BENTO/'examples/flagship.json').read_text())
        self.theme=json.loads((BENTO/'assets/themes/folio.json').read_text())
    def test_metrics_distinguish_narrow_and_wide_glyphs(self):
        self.assertGreater(text_width('WWWW',self.theme,24),text_width('iiii',self.theme,24)*2)
        mono=json.loads((BENTO/'assets/themes/signal.json').read_text())
        self.assertAlmostEqual(text_width('WWWW',mono,24),text_width('iiii',mono,24))
    def test_auto_layout_is_nonoverlapping_and_does_not_mutate_input(self):
        original=copy.deepcopy(self.data)
        for preset in ['screen','email','print']:
            self.data['preset']=preset
            svg=ET.fromstring(render(self.data,'folio'))
            metadata=json.loads(svg.find('{http://www.w3.org/2000/svg}metadata').text)
            occupied=set()
            for card in metadata['report']['cards']:
                x,y,w,h=card['grid'];cells={(i,j) for i in range(x,x+w) for j in range(y,y+h)}
                self.assertFalse(cells & occupied);occupied |= cells
                if preset!='screen':self.assertEqual(w,12)
        self.data.pop('preset')
        self.assertEqual(self.data,original)
    def test_existing_component_fixtures_pack_without_manual_grids(self):
        for fixture in ('monthly-report','monthly-status','quarterly-review'):
            data=json.loads((BENTO/f'examples/{fixture}.json').read_text())
            for card in data['cards']: card.pop('grid')
            for theme in ('folio','blueprint','signal','orchard'):
                self.assertIn('<svg',render(data,theme))

    def test_explicit_grid_and_editorial_priority(self):
        self.data['cards'][0]['grid']=[0,0,12,4]
        svg=ET.fromstring(render(self.data,'folio'))
        metadata=json.loads(svg.find('{http://www.w3.org/2000/svg}metadata').text)
        self.assertEqual(metadata['report']['cards'][0]['grid'],[0,0,12,4])
        lead=tile_theme(self.theme,{'type':'metric','role':'lead'})
        evidence=tile_theme(self.theme,{'type':'metric','role':'evidence'})
        self.assertNotEqual(lead['surface'],evidence['surface'])
        self.data['cards'][1]['role']='lead'
        with self.assertRaisesRegex(ValueError,'one lead'):render(self.data,'folio')
    def test_reading_and_focus_preserve_facts_and_escape_text(self):
        self.data['cards'][0]['details']['anchor']='<script>unsafe</script>'
        html=render_html(self.data,'folio',render(self.data,'folio'))
        self.assertIn('&lt;script&gt;unsafe&lt;/script&gt;',html)
        self.assertIn('reading-report',html)
        self.assertIn('12 / 14',html)
        self.assertNotIn('<script>unsafe',html)
        self.assertIn('focus-anchor',html)
    def test_replace_validates_before_touching_existing_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'data.json';out=Path(tmp)/'report.svg'
            source.write_text(json.dumps(self.data));out.write_text('original')
            cmd=[sys.executable,str(BENTO/'scripts/render_report.py'),str(source),str(out),'--replace']
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            good=out.read_text();source.write_text('{}')
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(out.read_text(),good)
    def test_deck_regeneration_preserves_custom_assets_and_prior_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            deck=Path(tmp)/'deck';slides=Path(tmp)/'slides.html'
            slides.write_text('<section><h1>First</h1></section>')
            cmd=[sys.executable,str(ROOT/'skills/reveal-deck/scripts/create_deck.py'),str(deck),'--slides',str(slides)]
            self.assertEqual(subprocess.run(cmd+['--theme','folio','--title','Original title'],capture_output=True).returncode,0)
            (deck/'deck.css').write_text('/* custom */')
            (deck/'custom.txt').write_text('retained')
            slides.write_text('<section><h1>Second</h1></section>')
            self.assertEqual(subprocess.run(cmd+['--replace'],capture_output=True).returncode,0)
            self.assertIn('Second',(deck/'index.html').read_text())
            self.assertIn('<title>Original title</title>',(deck/'index.html').read_text())
            self.assertIn('themes/folio/theme.css',(deck/'index.html').read_text())
            self.assertIn('First',(deck/'index.previous.html').read_text())
            self.assertEqual((deck/'deck.css').read_text(),'/* custom */')
            self.assertEqual((deck/'custom.txt').read_text(),'retained')
