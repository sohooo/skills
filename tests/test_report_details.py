"""Portable interactive reports, escaping and static SVG separation."""
import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]/'skills/bento-report'
sys.path.insert(0,str(ROOT/'scripts'))
from render_report import render
from render_interactive import render_html

class Markup(HTMLParser):
    def __init__(self,text):
        super().__init__();self.tags=[];self.ids=[];self.external=[];self.buttons=[];self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs);self.tags.append(tag)
        if 'id' in attrs:self.ids.append(attrs['id'])
        if tag=='button':self.buttons.append(attrs)
        for key in ['src','href']:
            if key in attrs:self.external.append(attrs[key])

class DetailTests(unittest.TestCase):
    def setUp(self):self.data=json.loads((ROOT/'examples/interactive-report.json').read_text())
    def test_viewer_is_self_contained_and_ids_are_isolated(self):
        for theme in ['orchard','signal']:
            html=render_html(self.data,theme,render(self.data,theme));doc=Markup(html)
            self.assertEqual(doc.tags.count('dialog'),1);self.assertEqual(doc.tags.count('template'),3)
            self.assertEqual(doc.tags.count('script'),1);self.assertEqual(doc.external,[])
            self.assertEqual(len(doc.ids),len(set(doc.ids)))
            triggers=[x for x in doc.buttons if x.get('class')=='detail-trigger']
            self.assertEqual(len(triggers),3)
            self.assertTrue(all(b['aria-haspopup']=='dialog' and b['aria-expanded']=='false' for b in triggers))
            self.assertIn('data:font/woff2;base64,',html)
    def test_supplied_details_are_text_not_html(self):
        data=copy.deepcopy(self.data);data['cards'][1]['details']['body']='</script><img src="https://bad.invalid/x" onerror="alert(1)">'
        data['cards'][1]['details']['title']='<script>bad()</script>'
        html=render_html(data,'signal',render(data,'signal'));doc=Markup(html)
        self.assertEqual(doc.tags.count('script'),1);self.assertNotIn('img',doc.tags);self.assertEqual(doc.external,[])
        self.assertIn('&lt;script&gt;bad()',html)
    def test_plain_svg_has_no_click_affordance_or_script(self):
        svg=render(self.data,'orchard');doc=Markup(svg)
        self.assertEqual(doc.buttons,[]);self.assertNotIn('script',doc.tags);self.assertNotIn('dialog',doc.tags)
    def test_detail_validation(self):
        for details in [{}, {'body':'text','sources':['missing']},{'body':'text','items':[{'value':'3'}]}]:
            data=copy.deepcopy(self.data);data['cards'][1]['details']=details
            with self.assertRaises(ValueError):render(data,'signal')
    def test_cli_static_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.html'
            command=[sys.executable,str(ROOT/'scripts/render_report.py'),str(ROOT/'examples/interactive-report.json'),str(output),'--interactive','--static']
            first=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(first.returncode,0,first.stderr)
            text=output.read_text();self.assertIn('data-motion="off"',text)
            second=subprocess.run(command,capture_output=True,text=True)
            self.assertNotEqual(second.returncode,0);self.assertEqual(output.read_text(),text)
