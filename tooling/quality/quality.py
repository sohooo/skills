#!/usr/bin/env python3
"""Optional offline QA and delivery helper. Standard library only."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

SKILL=Path(__file__).resolve().parents[1]


def digest(path):
    path=Path(path)
    if path.is_file():return hashlib.sha256(path.read_bytes()).hexdigest()
    h=hashlib.sha256()
    for f in sorted(path.rglob('*')):
        if f.is_symlink():raise ValueError('Artifact contains a symlink: '+str(f))
        if f.is_file():h.update(f.relative_to(path).as_posix().encode()+b'\0'+f.read_bytes()+b'\0')
    return h.hexdigest()


def copy_artifact(source,target):
    if source.is_symlink():raise ValueError('Artifact must not be a symlink')
    if source.is_dir():
        digest(source)
        shutil.copytree(source,target)
        if not (target/'index.html').exists():raise ValueError('Deck directory needs index.html')
        return 'artifact/index.html'
    target.mkdir();shutil.copy2(source,target/source.name)
    return 'artifact/'+source.name


def preflight(source,output,width,height):
    if source.is_dir() and output.resolve().is_relative_to(source.resolve()):raise ValueError('Review output must be outside the artifact')
    output.parent.mkdir(parents=True,exist_ok=True)
    if output.exists():raise ValueError('Review output exists; choose a new directory')
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        temp=Path(temp);entry=copy_artifact(source,temp/'artifact')
        assets=SKILL/'assets/quality'
        page=(assets/'preflight.html').read_text().replace('@@WIDTH@@',str(width)).replace('@@HEIGHT@@',str(height)).replace('@@ENTRY@@',escape(entry,quote=True)).replace('@@INPUT@@',json.dumps({'sha256':digest(source)}))
        (temp/'index.html').write_text(page);shutil.copy2(assets/'preflight.js',temp/'preflight.js')
        shutil.copytree(temp,output)
    print(output/'index.html')
    print('Serve this review directory on localhost; open index.html and choose Run checks.')


def package(source,output,editable,preview,qa,destination):
    if output.exists():raise ValueError('Package already exists')
    if source.is_dir() and output.resolve().is_relative_to(source.resolve()):raise ValueError('Package must be outside the artifact')
    if not editable or not editable.is_file():raise ValueError('Provide the editable source with --source')
    artifact_hash=digest(source)
    record={'schema_version':1,'artifact_sha256':artifact_hash,'destination':destination,'verification':'unverified','limitations':[]}
    if qa:
        review=json.loads(qa.read_text())
        if review.get('artifact_sha256')!=artifact_hash:raise ValueError('Preflight is stale or belongs to another artifact; rerun it')
        record['verification']=review.get('status','unverified')
        record['limitations']=review.get('limitations',[])
    else:record['limitations'].append('No browser preflight supplied.')
    if destination=='email' and not preview:raise ValueError('Email delivery requires a PNG or JPEG preview')
    if preview and preview.suffix.lower() not in ('.png','.jpg','.jpeg'):raise ValueError('Preview must be PNG or JPEG')
    if destination=='print':record['limitations'].append('Print pagination and physical output need destination review; this bundle does not certify them.')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        temp=Path(temp);copy_artifact(source,temp/'artifact')
        (temp/'source').mkdir();shutil.copy2(editable,temp/'source'/editable.name)
        if preview:shutil.copy2(preview,temp/('preview'+preview.suffix.lower()))
        if qa:shutil.copy2(qa,temp/'preflight.json')
        (temp/'delivery.json').write_text(json.dumps(record,indent=2)+'\n')
        (temp/'OPEN.txt').write_text('Open the HTML or SVG in artifact/. Keep all sibling files together.\nEditable source is in source/. Verification status and limitations are in delivery.json.\nNo network dependencies are added by this package helper.\n')
        hashes={p.relative_to(temp).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(temp.rglob('*')) if p.is_file()}
        (temp/'checksums.json').write_text(json.dumps(hashes,indent=2)+'\n')
        with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED) as archive:
            for f in sorted(temp.rglob('*')):
                if f.is_file():archive.write(f,f.relative_to(temp))
    print(output)


def main():
    parser=argparse.ArgumentParser(description=__doc__);commands=parser.add_subparsers(dest='command',required=True)
    p=commands.add_parser('preflight');p.add_argument('artifact',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--width',type=int,default=1280);p.add_argument('--height',type=int,default=720)
    p=commands.add_parser('package');p.add_argument('artifact',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--source',type=Path,required=True);p.add_argument('--preview',type=Path);p.add_argument('--qa',type=Path);p.add_argument('--destination',choices=['screen','email','print'],default='screen')
    a=parser.parse_args()
    try:
        if not a.artifact.exists():raise ValueError('Artifact does not exist')
        if a.command=='preflight':
            if not 320<=a.width<=3840 or not 240<=a.height<=2160:raise ValueError('Use a realistic viewport: width 320–3840, height 240–2160')
            preflight(a.artifact,a.output,a.width,a.height)
        else:package(a.artifact,a.output,a.source,a.preview,a.qa,a.destination)
    except (ValueError,OSError,KeyError) as error:parser.exit(1,'Error: '+str(error)+'\n')

if __name__=='__main__':main()
