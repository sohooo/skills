"""Editorial roles and destination geometry, independent of chart type."""
from copy import deepcopy

ROLES = {'lead', 'evidence', 'context', 'action'}
PRESETS = {'screen': 1440, 'email': 960, 'print': 1120}


def tile_theme(theme, card):
    tile = dict(theme)
    role = card.get('role')
    if role is None:
        tile.update(theme.get('tiles', {}).get(card['type'], {}))
    else:
        # Editorial significance supersedes the legacy component palette.
        tile.pop('gradient', None)
        tile.pop('motif', None)
        if role == 'lead':
            tile.update(theme.get('tiles', {}).get('summary', theme.get('tiles', {}).get('hero', {})))
            # Status words retain meaning on an inverted lead surface.
            for key in ('good','warning','bad'): tile[key] = tile['accent']
        elif role == 'action':
            tile.update(theme.get('tiles', {}).get('callout', {}))
        if role in ('evidence', 'context'):
            tile['motif'] = None
        if role == 'context':
            tile['surface'] = theme['background']
    return tile


def prepare(data, theme, measure):
    """Pack omitted grids in reading order; explicit placements remain untouched.

    Height is measured using the same text/chart painter as the final render.
    No text is truncated or shrunk. A failed half-width measure retries full width.
    """
    data = deepcopy(data)
    preset = data.get('preset', 'screen')
    if preset not in PRESETS:
        raise ValueError('preset must be screen, email or print')
    cards = data.get('cards', [])
    for card in cards:
        if card.get('role') is not None and card['role'] not in ROLES:
            raise ValueError('role must be lead, evidence, context or action')
    if sum(c.get('role') == 'lead' for c in cards) > 1:
        raise ValueError('Choose one lead finding per report')
    # Reserve every explicit rectangle before placing automatic cards.
    occupied = set()
    for c in cards:
        if 'grid' in c:
            x, y, w, h = c['grid']
            if any(type(v) is not int for v in (x,y,w,h)) or not (0<=x<12 and y>=0 and 3<=w<=12 and h>=1 and x+w<=12):
                raise ValueError('Invalid explicit grid')
            occupied.update((i,j) for i in range(x,x+w) for j in range(y,y+h))
    width = PRESETS[preset]
    col = (width - 96 - 11 * 16) / 12
    cursor = 0
    for c in cards:
        if 'grid' in c:
            continue
        span = 12 if preset != 'screen' or c.get('role') in ('lead','action') or c['type'] in ('summary','hero','workflow','health','roadmap','table') else 6
        try:
            bottom = measure(c, tile_theme(theme,c), col*span+16*(span-1))
        except ValueError:
            if span == 12: raise
            span = 12
            bottom = measure(c, tile_theme(theme,c), col*span+16*(span-1))
        import math
        rows = max(2, math.ceil((bottom+24+16)/132))
        row = cursor
        while True:
            found = False
            for x in range(0,13-span,span):
                cells = {(i,j) for i in range(x,x+span) for j in range(row,row+rows)}
                if not occupied.intersection(cells):
                    c['grid'] = [x,row,span,rows]
                    occupied.update(cells)
                    cursor = row
                    found = True
                    break
            if found: break
            row += 1
    return data
