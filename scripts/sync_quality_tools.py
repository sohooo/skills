#!/usr/bin/env python3
"""Maintain independent skill copies of the optional quality tools."""
import argparse
from pathlib import Path
import shutil

root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
for name in ('bento-report','reveal-deck'):
 for source,relative in [('quality.py','scripts/quality.py'),('preflight.html','assets/quality/preflight.html'),('preflight.js','assets/quality/preflight.js')]:
  src=root/'tooling/quality'/source;dst=root/'skills'/name/relative
  if a.check:
   if not dst.exists() or dst.read_bytes()!=src.read_bytes():raise SystemExit('Out of sync: '+str(dst))
  else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
print('Quality tool copies match.' if a.check else 'Quality tool copies refreshed.')
