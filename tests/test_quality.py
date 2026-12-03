"""Quality tools must preserve facts, reject stale evidence and stay portable."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]
BENTO=ROOT/'skills/bento-report'
sys.path.insert(0,str(BENTO/'scripts'))
from revise_report import revise
from render_report import render
from quality import digest, package, preflight

class QualityTests(unittest.TestCase):
    def setUp(self):self.data=json.loads((BENTO/'examples/flagship.json').read_text())
    def test_version_and_contextual_missing_field(self):
        self.data['schema_version']=2
        with self.assertRaisesRegex(ValueError,'schema_version'):render(self.data,'folio')
        self.data['schema_version']=1;del self.data['cards'][2]['value']
        with self.assertRaisesRegex(ValueError,"adoption.*missing value"):render(self.data,'folio')
    def test_revision_preserves_layout_and_flags_stale_claims(self):
        self.data['cards'][0]['grid']=[0,0,12,3];self.data['theme']='blueprint'
        next=json.loads(json.dumps(self.data));next['period']='December 2026';del next['theme'];del next['cards'][0]['grid'];next['cards'][2]['label']='21 of 30 teams'
        prepared,review=revise(self.data,next)
        self.assertEqual(prepared['cards'][0]['grid'],[0,0,12,3]);self.assertEqual(prepared['theme'],'blueprint')
        self.assertTrue(any(w['code']=='comparison-scope' for w in review['warnings']))
        self.assertTrue(any(w['code']=='carry-forward' for w in review['warnings']))
        self.assertNotIn('grid',next['cards'][0]);self.assertEqual(review['status'],'requires-editorial-review')
    def test_preflight_copy_and_package_hash_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=root/'report.svg';source.write_text(render(self.data,'folio'))
            editable=root/'report.json';editable.write_text(json.dumps(self.data))
            preflight(source,root/'review',1280,720)
            self.assertEqual((root/'review/artifact/report.svg').read_bytes(),source.read_bytes())
            qa=root/'qa.json';qa.write_text(json.dumps({'artifact_sha256':digest(source),'status':'review-needed','limitations':['Warnings need review.']}))
            package(source,root/'delivery.zip',editable,None,qa,'screen')
            with zipfile.ZipFile(root/'delivery.zip') as z:
                info=json.loads(z.read('delivery.json'));self.assertEqual(info['verification'],'review-needed');self.assertIn('source/report.json',z.namelist())
            source.write_text(source.read_text()+'\n')
            with self.assertRaisesRegex(ValueError,'stale'):package(source,root/'stale.zip',editable,None,qa,'screen')
            with self.assertRaisesRegex(ValueError,'preview'):package(source,root/'email.zip',editable,None,None,'email')
    def test_quality_copies_are_synchronized(self):
        result=subprocess.run([sys.executable,str(ROOT/'scripts/sync_quality_tools.py'),'--check'],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
    def test_brand_sheets_are_offline_and_match_across_skills(self):
        for name in ['folio','blueprint','signal','orchard']:
            sheet=(BENTO/f'assets/brand/{name}.html').read_text()
            self.assertIn('data:font/woff2;base64,',sheet);self.assertNotIn('<script src=',sheet)
            self.assertIn('Illustrative specimen data',sheet)
            if name!='orchard':self.assertEqual(sheet,(ROOT/f'skills/reveal-deck/assets/brand/{name}.html').read_text())
    def test_evaluation_does_not_claim_unreviewed_success(self):
        spec=importlib.util.spec_from_file_location('evaluation',ROOT/'evaluations/evaluate.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);(folder/'response.md').write_text('Test submission, not an agent evaluation.')
            (folder/'report.json').write_text(json.dumps(self.data));(folder/'report.svg').write_text(render(self.data,'folio'))
            result=module.score(ROOT/'evaluations/cases/sparse-weekly',folder,None)
            self.assertEqual(result['status'],'awaiting-editorial-review');self.assertIsNone(result['score'])
