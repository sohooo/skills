"""Bento SVG behavior, data safety and independent portability."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

SKILL=Path(__file__).resolve().parents[1]/'skills/bento-report'
sys.path.insert(0,str(SKILL/'scripts'))
from render_report import render
SVG={'s':'http://www.w3.org/2000/svg'}


class BentoTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((SKILL/'examples/monthly-report.json').read_text())

    def test_both_themes_are_self_contained_and_preserve_sources(self):
        for theme in ('orchard','signal'):
            with self.subTest(theme=theme):
                root=ET.fromstring(render(self.data,theme))
                self.assertEqual(len(root.findall('.//s:g[@data-card-box]',SVG)),8)
                self.assertIsNone(root.find('.//s:foreignObject',SVG))
                self.assertIsNone(root.find('.//s:script',SVG))
                self.assertIn('data:font/woff2;base64,',root.find('.//s:style',SVG).text)
                meta=json.loads(root.find('s:metadata',SVG).text)
                self.assertEqual(meta['report'],self.data)
                self.assertIn('OPEN FONT LICENSE',meta['embedded_font']['license'].upper())
                for node in root.iter():
                    self.assertFalse(any(k.endswith('href') or k=='src' for k in node.attrib))

    def test_signal_palette_is_monochrome(self):
        root=ET.fromstring(render(self.data,'signal'))
        for node in root.iter():
            for key in ('fill','stroke','stop-color'):
                value=node.get(key,'')
                if value.startswith('#'):
                    rgb=value[1:]
                    if len(rgb)==3: rgb=''.join(c*2 for c in rgb)
                    self.assertEqual(rgb[:2],rgb[2:4])
                    self.assertEqual(rgb[:2],rgb[4:6])

    def test_static_mode_preserves_content_and_disables_animated_elements(self):
        animated=ET.fromstring(render(self.data,'orchard'))
        data=copy.deepcopy(self.data);data['motion']='off'
        static=ET.fromstring(render(data,'orchard'))
        self.assertTrue(animated.findall('.//s:g[@class="ambient-wave"]',SVG))
        self.assertFalse([g for g in static.findall('.//s:g[@class]',SVG) if g.get('class').startswith('ambient-')])
        self.assertEqual([e.text for e in animated.findall('.//s:tspan',SVG)],
                         [e.text for e in static.findall('.//s:tspan',SVG)])
        css=''.join(e.text for e in animated.findall('.//s:style',SVG))
        self.assertIn('prefers-reduced-motion: reduce',css)
        self.assertIn('@media print',css)
        for g in animated.findall('.//s:g[@class]',SVG):
            self.assertFalse(g.findall('.//s:text',SVG))

    def test_xml_escaping_and_control_character_rejection(self):
        self.data['cards'][0]['title']='R&D <Preview>'
        root=ET.fromstring(render(self.data,'orchard'))
        self.assertIn('R&D <Preview>', ''.join(root.itertext()))
        self.data['title']='Invalid\x00title'
        with self.assertRaises(ValueError): render(self.data,'orchard')

    def test_bad_layout_and_inconsistent_data_fail(self):
        changes=[
            lambda d:d['cards'][1].update(grid=[0,0,4,3]),
            lambda d:d['cards'][0].update(sources=['missing']),
            lambda d:d['cards'][2]['items'][0].update(done=13,total=12),
            lambda d:d['cards'][2]['items'][0].update(done=1.5),
            lambda d:d['cards'][3]['items'][0].update(date='2026-02-30'),
            lambda d:d['cards'][5]['rows'][0].append('extra cell'),
        ]
        for change in changes:
            data=copy.deepcopy(self.data);change(data)
            with self.assertRaises(ValueError): render(data,'signal')

    def test_overflow_fails_instead_of_dropping_content(self):
        self.data['cards'][-1]['body']='This content must remain visible. '*80
        with self.assertRaisesRegex(ValueError,'lines|overflows'): render(self.data,'signal')

    def test_timeline_sorting_and_progress_proportion(self):
        timeline=self.data['cards'][3]
        timeline['items'].reverse()
        root=ET.fromstring(render(self.data,'signal'))
        group=root.find('.//s:g[@id="card-timeline"]',SVG)
        dates=[t.get('data-date') for t in group.findall('.//s:g[@data-date]',SVG)]
        self.assertEqual(len(dates),4)
        self.assertEqual(dates,sorted(dates))
        project=root.find('.//s:g[@id="card-projects"]',SVG)
        bars=[r for r in project.findall('s:rect',SVG) if r.attrib['height']=='4']
        self.assertAlmostEqual(float(bars[3].attrib['width'])/float(bars[2].attrib['width']),.75)

    def test_copied_skill_runs_without_sibling_skill_and_preserves_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);installed=root/'isolated'
            shutil.copytree(SKILL,installed,ignore=shutil.ignore_patterns('__pycache__','examples'))
            data=root/'input.json';data.write_text(json.dumps(self.data))
            output=root/'report.svg'
            command=[sys.executable,str(installed/'scripts/render_report.py'),str(data),str(output),'--theme','signal']
            first=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(first.returncode,0,first.stderr)
            content=output.read_bytes()
            second=subprocess.run(command,capture_output=True,text=True)
            self.assertNotEqual(second.returncode,0)
            self.assertEqual(output.read_bytes(),content)

    def test_horizontal_timeline_preserves_dates_and_details(self):
        data=copy.deepcopy(self.data)
        card=data['cards'][3]
        card['layout']='horizontal';card['grid']=[0,0,12,3]
        for item in card['items']: item['detail']='Milestone detail'
        data['cards']=[card]
        root=ET.fromstring(render(data,'orchard'))
        self.assertEqual(len(root.findall('.//s:g[@data-date]',SVG)),4)
        self.assertEqual(sum(t.text=='Milestone detail' for t in root.findall('.//s:tspan',SVG)),4)
        self.assertTrue(root.findall('.//s:g[@class="timeline-track"]/s:line',SVG))

    def test_timeline_arrow_extends_beyond_markers_and_fades_at_tail(self):
        for layout in ('vertical','horizontal'):
            data=copy.deepcopy(self.data);card=data['cards'][3]
            card['layout']=layout
            if layout=='horizontal': card['grid']=[0,0,12,3]
            data['cards']=[card]
            root=ET.fromstring(render(data,'signal'))
            track=root.find('.//s:g[@class="timeline-track"]',SVG)
            line=track.find('s:line',SVG)
            axis='x' if layout=='horizontal' else 'y'
            positions=[float(g.find('s:circle',SVG).get('c'+axis)) for g in root.findall('.//s:g[@data-date]',SVG)]
            self.assertLess(float(line.get(axis+'1')),min(positions))
            self.assertGreater(float(line.get(axis+'2')),max(positions))
            self.assertEqual(track.find('.//s:stop',SVG).get('stop-opacity'),'0')
            self.assertIsNotNone(track.find('s:path[@class="timeline-arrowhead"]',SVG))
