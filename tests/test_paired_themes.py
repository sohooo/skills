"""Coordinated palette, contrast and offline theme portability."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
BENTO=ROOT/'skills/bento-report';DECK=ROOT/'skills/reveal-deck'
sys.path.insert(0,str(BENTO/'scripts'));sys.path.insert(0,str(DECK/'scripts'))
from render_report import render
from render_interactive import render_html
from validate_deck import validate
from build_theme_demo import slides

def luminance(hex):
    rgb=[int(hex[i:i+2],16)/255 for i in (1,3,5)]
    rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    return sum(a*b for a,b in zip(rgb,[.2126,.7152,.0722]))

class PairedThemeTests(unittest.TestCase):
    def test_shared_palette_and_readable_text(self):
        for name in ['folio','blueprint']:
            deck=json.loads((DECK/f'assets/themes/{name}/theme.json').read_text())
            report=json.loads((BENTO/f'assets/themes/{name}.json').read_text())
            for key,value in deck['brand'].items():self.assertEqual(report[key],value)
            for override in [{}]+list(report['tiles'].values()):
                tile={**report,**override}
                for color in ['ink','muted','accent']:
                    a,b=sorted([luminance(tile[color]),luminance(tile['surface'])])
                    self.assertGreaterEqual((b+.05)/(a+.05),4.5,(name,color,override))
    def test_both_report_modes_and_all_component_fixtures_render(self):
        for name in ['folio','blueprint']:
            for fixture in ['monthly-report','monthly-status','quarterly-review','interactive-report']:
                data=json.loads((BENTO/f'examples/{fixture}.json').read_text())
                svg=render(data,name)
                self.assertIn('data:font/woff2;base64,',svg)
                if fixture=='interactive-report':
                    html=render_html(data,name,svg)
                    self.assertIn('View details',html)
                    self.assertNotIn('<script src=',html)
    def test_generated_decks_work_after_relocation(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ['folio','blueprint']:
                out=root/name
                fragment=root/(name+'.html');fragment.write_text(slides(name))
                result=subprocess.run([sys.executable,str(DECK/'scripts/create_deck.py'),str(out),'--theme',name,'--slides',str(fragment)],capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                moved=root/(name+' moved');out.rename(moved)
                self.assertEqual(validate(moved),[])
                self.assertFalse((moved/'themes/signal').exists())
