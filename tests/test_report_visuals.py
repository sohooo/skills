"""Reporting chart semantics and generated SVG invariants."""
import copy
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]/'skills/bento-report'
sys.path.insert(0,str(ROOT/'scripts'))
from render_report import render
NS={'s':'http://www.w3.org/2000/svg'}

class VisualTests(unittest.TestCase):
    def setUp(self):
        self.month=json.loads((ROOT/'examples/monthly-status.json').read_text())
        self.quarter=json.loads((ROOT/'examples/quarterly-review.json').read_text())
    def isolate(self,data,kind):
        data=copy.deepcopy(data);data['cards']=[next(c for c in data['cards'] if c['type']==kind)];data['cards'][0]['grid'][0:2]=[0,0];return data
    def test_samples_preserve_facts_and_signal_grayscale(self):
        for data in [self.month,self.quarter]:
            for theme in ['orchard','signal']:
                root=ET.fromstring(render(data,theme))
                self.assertEqual(json.loads(root.find('s:metadata',NS).text)['report'],data)
                self.assertEqual(len(root.findall('.//s:g[@data-card-box]',NS)),len(data['cards']))
                self.assertIsNone(root.find('.//s:script',NS));self.assertIsNone(root.find('.//s:foreignObject',NS))
                if theme=='signal':
                    for node in root.iter():
                        for key in ('fill','stroke','stop-color'):
                            v=node.get(key,'')
                            if len(v)==7 and v.startswith('#'):self.assertEqual(v[1:3],v[3:5]);self.assertEqual(v[3:5],v[5:7])
    def test_missing_trend_samples_break_the_path(self):
        data=self.isolate(self.month,'trend');root=ET.fromstring(render(data,'signal'))
        self.assertEqual(len(root.findall('.//s:polyline',NS)),2)
        text=' '.join(root.itertext());self.assertIn('+9 pp vs October',text);self.assertIn('84 %',text)
        data['cards'][0]['series'][-1]['value']=83
        with self.assertRaisesRegex(ValueError,'Last sample'):render(data,'signal')
    def test_target_scale_and_lower_is_better(self):
        data=self.isolate(self.quarter,'target');c=data['cards'][0]
        c.update(actual=6,target=5,direction='down',domain=[0,14],unit='days');c.pop('baseline');c.pop('expected')
        self.assertIn('Target not met',render(data,'signal'))
        c['actual']=4;self.assertIn('Target met',render(data,'signal'))
        c['actual']=15
        with self.assertRaisesRegex(ValueError,'outside target domain'):render(data,'signal')
    def test_waterfall_requires_reconciliation(self):
        data=self.isolate(self.quarter,'waterfall');data['cards'][0]['end']+=1
        with self.assertRaisesRegex(ValueError,'reconcile'):render(data,'signal')
    def test_calendar_lane_geometry_is_proportional(self):
        data=self.isolate(self.quarter,'roadmap');root=ET.fromstring(render(data,'signal'))
        lanes=[r for r in root.findall('.//s:rect',NS) if r.get('height')=='14']
        self.assertEqual(len(lanes),3)
        # Jan 1–Feb 15 = 45 days; Jan 20–Mar 12 = 51 days.
        self.assertAlmostEqual(float(lanes[0].get('width'))/float(lanes[1].get('width')),45/51)
        data['cards'][0]['items'][0]['milestones'][0]['date']='2028-01-01'
        with self.assertRaisesRegex(ValueError,'Milestone outside'):render(data,'signal')
    def test_delivery_and_missing_heatmap_values(self):
        data=self.isolate(self.month,'delivery');self.assertIn('Carryover',render(data,'signal'))
        data['cards'][0]['delivered']=31
        with self.assertRaisesRegex(ValueError,'cannot exceed'):render(data,'signal')
        data=self.isolate(self.month,'heatmap');text=' '.join(ET.fromstring(render(data,'signal')).itertext())
        self.assertIn('—',text);self.assertIn('0',text)
        data['cards'][0]['rows'][0]['values'][0]=None;render(data,'signal')
    def test_compact_metric_and_stable_domain(self):
        data=self.isolate(self.month,'metric');data['cards'][0].update(grid=[0,0,6,2],context='Three teams',label='Contributing teams');render(data,'signal')
        data=self.isolate(self.month,'trend');data['cards'][0]['domain']=[0,50]
        with self.assertRaisesRegex(ValueError,'domain'):render(data,'signal')
    def test_project_baseline_and_health_validation(self):
        data=self.isolate(self.month,'projects');data['cards'][0]['items'][0]['previous_done']=99
        with self.assertRaisesRegex(ValueError,'previous_done'):render(data,'signal')
        data=self.isolate(self.month,'health');data['cards'][0]['items'][0]['schedule']='green'
        with self.assertRaisesRegex(ValueError,'health'):render(data,'signal')
