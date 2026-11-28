from pathlib import Path
import json
import sys
import unittest
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/reveal-deck/scripts'))
from build_year_review import build

class Parser(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.steps=[]; self.dates=[]; self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if 'data-year-through' in attrs: self.steps.append(int(attrs['data-year-through']))
        if 'data-event-date' in attrs: self.dates.append(attrs['data-event-date'])

class YearReviewTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'skills/reveal-deck/examples/year-atlas.json').read_text())
    def test_month_steps_preserve_all_thirty_events(self):
        doc=Parser(build(self.data)); self.assertEqual(doc.steps,list(range(1,13)))
        self.assertEqual(len(doc.dates),360)
        for event in self.data['events']: self.assertEqual(doc.dates.count(event['date']),12)
    def test_continuous_and_escaping(self):
        self.data['events'][0]['title']='<Build & ship>'
        text=build(self.data,'continuous');doc=Parser(text)
        self.assertEqual(len(doc.dates),30);self.assertEqual(doc.steps,[])
        self.assertIn('&lt;Build &amp; ship&gt;',text)
    def test_wrong_year_and_dense_month_rejected(self):
        self.data['events'][0]['date']='2024-01-01'
        with self.assertRaises(ValueError):build(self.data)
        self.data['events'][0]['date']='2025-01-01'
        self.data['events'].append(dict(self.data['events'][0]))
        with self.assertRaises(ValueError):build(self.data)
