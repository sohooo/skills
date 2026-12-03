#!/usr/bin/env python3
"""Build the theme component sampler from one maintained template."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def slides(theme):
    config=json.loads((ROOT/f'assets/themes/{theme}/theme.json').read_text())
    return (ROOT/'examples/theme-slides.html').read_text().replace('@@THEME_LABEL@@',config['label']).replace('@@THEME@@',theme).replace('@@LIGHT_BACKGROUND@@',config['lightBackground'])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);p.add_argument('--theme',choices=['folio','blueprint','signal'],default='folio');p.add_argument('--replace',action='store_true');a=p.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        source=Path(directory)/'slides.html';source.write_text(slides(a.theme))
        command=[sys.executable,str(ROOT/'scripts/create_deck.py'),str(a.output),'--theme',a.theme,'--title',a.theme.title()+' theme sampler','--slides',str(source)]
        if a.replace:command.append('--replace')
        subprocess.run(command,check=True)

if __name__=='__main__':main()
