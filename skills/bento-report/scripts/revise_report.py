#!/usr/bin/env python3
"""Prepare a recurring edition and review changes without inventing new facts."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from contract import check


def read_previous(path):
    if path.suffix.lower()=='.svg':
        meta=ET.parse(path).getroot().find('{http://www.w3.org/2000/svg}metadata')
        data=json.loads(meta.text);report=data['report'];report['theme']=data['theme'];return report
    return json.loads(path.read_text())


def changes(before,after,path=''):
    if isinstance(before,dict) and isinstance(after,dict):
        result=[]
        for key in sorted(before.keys()|after.keys()):result+=changes(before.get(key),after.get(key),path+'/'+key)
        return result
    if before!=after:return [{'path':path,'before':before,'after':after}]
    return []


def revise(previous,candidate):
    check(previous);check(candidate)
    result=deepcopy(candidate);result['schema_version']=1
    for key in ('theme','preset','motion','reading_view'):
        if key not in result and key in previous:result[key]=deepcopy(previous[key])
    old={c['id']:c for c in previous['cards']};new={c['id']:c for c in result['cards']}
    if len(old)!=len(previous['cards']) or len(new)!=len(result['cards']):raise ValueError('Revision requires unique stable card IDs')
    warnings=[];preserved=[];diff=[]
    for id,card in new.items():
        if id not in old:continue
        for field in ('grid','role','eyebrow','variant'):
            if field not in card and field in old[id]:card[field]=deepcopy(old[id][field]);preserved.append(id+'/'+field)
        diff+=changes(old[id],card,'cards/'+id)
        for field in ('unit','domain','scope','label'):
            if old[id].get(field)!=card.get(field):warnings.append({'card':id,'code':'comparison-scope','message':field+' changed; verify comparability before showing a delta.'})
        if previous['period']!=result['period']:
            for field in ('body','context','current','value','items','series'):
                if field in card and card[field]==old[id].get(field):warnings.append({'card':id,'code':'carry-forward','message':field+' is unchanged in the new period; verify against current evidence.'})
    if previous.get('sources')==result.get('sources') and previous['period']!=result['period']:
        warnings.append({'code':'stale-sources','message':'Source ledger is unchanged; confirm it covers the new period.'})
    review={'schema_version':1,'from_period':previous['period'],'to_period':result['period'],'added':sorted(new.keys()-old.keys()),'removed':sorted(old.keys()-new.keys()),'preserved_layout':preserved,'changes':diff,'warnings':warnings,'status':'requires-editorial-review','note':'No claims or baselines were inferred. Validate and review the prepared report before delivery.'}
    return result,review


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('previous',type=Path);p.add_argument('candidate',type=Path);p.add_argument('output',type=Path);p.add_argument('--review',type=Path,required=True);a=p.parse_args()
    try:
        if a.output.resolve()==a.review.resolve() or a.output.exists() or a.review.exists():raise ValueError('Use two distinct new output paths')
        report,review=revise(read_previous(a.previous),json.loads(a.candidate.read_text()))
        for path,data in [(a.output,report),(a.review,review)]:
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x') as f:json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n')
    except (ValueError,KeyError,TypeError,OSError,ET.ParseError) as error:p.exit(1,'Error: '+str(error)+'\n')
    print(a.output);print(a.review)

if __name__=='__main__':main()
