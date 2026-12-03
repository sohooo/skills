#!/usr/bin/env python3
"""Maintenance only: extract advances from vendored fonts (fonttools + brotli).
Normal report generation reads the resulting JSON with the standard library.
"""
import hashlib
import json
from pathlib import Path
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parents[1] / 'assets/fonts'
result = {}
for path in sorted(root.rglob('*.woff2')):
    relative = path.relative_to(root).as_posix()
    font = TTFont(path)
    units = font['head'].unitsPerEm
    cmap = font.getBestCmap()
    result[relative] = {
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'advances': {str(code): round(font['hmtx'][glyph][0] / units, 6) for code, glyph in cmap.items()},
        'fallback': 1.0,
    }
(root / 'metrics.json').write_text(json.dumps(result, separators=(',', ':')) + '\n')
