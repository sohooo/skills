#!/usr/bin/env python3
"""Prepare blind skill tasks and combine structural checks with an explicit review."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
CASES=Path(__file__).parent/'cases'


def prepare(case,output):
    if output.exists():raise ValueError('Use a new workspace')
    output.mkdir(parents=True)
    for f in case.iterdir():
        if f.name!='rubric.json':shutil.copy2(f,output/f.name)
    if case.name=='small-revision':
        slides=output/'fixture-slides.html';slides.write_text('<section><h1>Keep the context.</h1></section><section><h2>Next step</h2><p>Owner: Platform</p></section>')
        subprocess.run([sys.executable,str(ROOT/'skills/reveal-deck/scripts/create_deck.py'),str(output/'existing-deck'),'--theme','folio','--title','Pilot review','--slides',str(slides)],check=True,capture_output=True)
        (output/'existing-deck/deck.css').write_text('.reveal h1 { letter-spacing: -.06em; }\n')
        (output/'existing-deck/media-note.txt').write_text('Preserve this unrelated local file.\n')
        slides.unlink()
    print(output)


def score(case,submission,assessment):
    rubric=json.loads((case/'rubric.json').read_text());errors=[]
    if not (submission/'response.md').is_file():errors.append('Missing response.md')
    if rubric['skill']=='bento-report':
        path=submission/'report.json'
        if not path.exists():errors.append('Missing editable report.json')
        else:
            sys.path.insert(0,str(ROOT/'skills/bento-report/scripts'))
            from render_report import render
            try:
                data=json.loads(path.read_text());render(data,data.get('theme','folio'))
            except Exception as e:errors.append('Report validation: '+str(e))
        if not any(submission.glob('*.svg')) and not any(submission.glob('*.html')):errors.append('Missing report deliverable')
    else:
        sys.path.insert(0,str(ROOT/'skills/reveal-deck/scripts'))
        from validate_deck import validate
        deck=submission/('existing-deck' if case.name=='small-revision' else 'deck')
        if not deck.exists():errors.append('Missing deck directory')
        else:errors+=validate(deck)
    result={'case':case.name,'structural_errors':errors,'editorial_status':'not-reviewed','score':None,'note':'Structural success is not evidence of good editorial judgment.'}
    if assessment:
        review=json.loads(assessment.read_text());ids={c['id'] for c in rubric['criteria']}
        if not review.get('reviewer') or set(review.get('criteria',{}))!=ids:raise ValueError('Review needs a named reviewer and exactly the rubric criteria')
        for id,item in review['criteria'].items():
            if type(item.get('pass')) is not bool or not item.get('evidence'):raise ValueError('Every criterion needs pass:true/false and an evidence locator')
        if type(review.get('hard_failure')) is not bool:raise ValueError('Review must explicitly record hard_failure')
        result.update(reviewer=review['reviewer'],criteria=review['criteria'],editorial_status='reviewed',score=sum(v['pass'] for v in review['criteria'].values()),out_of=len(ids),hard_failure=review['hard_failure'])
        result['status']='pass' if not errors and not review['hard_failure'] and result['score']==len(ids) else 'needs-work'
    else:result['status']='structural-failure' if errors else 'awaiting-editorial-review'
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['prepare','score']);p.add_argument('case',choices=sorted(c.name for c in CASES.iterdir() if c.is_dir()));p.add_argument('workspace',type=Path);p.add_argument('--assessment',type=Path);a=p.parse_args()
    try:
        if a.command=='prepare':prepare(CASES/a.case,a.workspace)
        else:print(json.dumps(score(CASES/a.case,a.workspace,a.assessment),indent=2))
    except (ValueError,OSError,KeyError) as e:p.exit(1,'Error: '+str(e)+'\n')

if __name__=='__main__':main()
