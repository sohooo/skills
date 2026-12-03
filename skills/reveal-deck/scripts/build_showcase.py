#!/usr/bin/env python3
"""Generate a flagship theme variant from one maintained narrative source."""
import argparse
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('output',type=Path)
p.add_argument('--theme',choices=['signal','folio','blueprint'],default='folio')
p.add_argument('--replace',action='store_true')
a=p.parse_args()
command=[sys.executable,str(root/'scripts/create_deck.py'),str(a.output),'--title','A shorter path to release','--theme',a.theme,'--slides',str(root/'examples/flagship-slides.html')]
if a.replace: command.append('--replace')
subprocess.run(command,check=True)
