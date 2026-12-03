#!/usr/bin/env python3
"""Render a structured report as a self-contained bento-grid SVG. Python 3.9+."""
import argparse
from functools import lru_cache
import os
import tempfile
import base64
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import report_visuals
from contract import check as check_contract
from editorial import PRESETS, prepare, tile_theme
from render_interactive import validate_details, render_html

SKILL = Path(__file__).resolve().parents[1]
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
TYPES = {'hero', 'metric', 'timeline', 'tasks', 'table', 'projects', 'feature', 'callout'} | report_visuals.TYPES
STATUSES = {'done': 'Done', 'active': 'In progress', 'blocked': 'Blocked', 'planned': 'Planned'}


def el(parent, tag, **attrs):
    return ET.SubElement(parent, '{' + NS + '}' + tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def number(value, label, minimum=0):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < minimum:
        raise ValueError(f'{label} must be a finite number >= {minimum}')
    return value


def validate(data):
    def check_strings(value):
        if isinstance(value, str) and re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', value):
            raise ValueError('Input contains characters forbidden by XML 1.0')
        if isinstance(value, dict):
            for key, item in value.items():
                check_strings(key); check_strings(item)
        if isinstance(value, list):
            for item in value: check_strings(item)
    check_strings(data)
    validate_details(data)
    for key in ('title', 'period', 'summary'):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f'{key} must be nonempty text')
    if data.get('motion', 'subtle') not in ('subtle', 'off'):
        raise ValueError('motion must be subtle or off')
    sources = data.get('sources', [])
    ids = [s['id'] for s in sources]
    if len(set(ids)) != len(ids):
        raise ValueError('Source IDs must be unique')
    cards = data.get('cards', [])
    if not cards:
        raise ValueError('At least one card is required')
    occupied = set()
    seen = set()
    for c in cards:
        if not re.fullmatch(r'[a-z][a-z0-9-]*', c['id']) or c['id'] in seen:
            raise ValueError('Card IDs must be unique lowercase identifiers')
        seen.add(c['id'])
        if c['type'] not in TYPES:
            raise ValueError('Unknown component: ' + c['type'])
        if not isinstance(c.get('title'), str) or not c['title'].strip():
            raise ValueError('Each card requires a title')
        x, y, w, h = c['grid']
        if any(type(n) is not int for n in (x, y, w, h)) or x < 0 or y < 0 or w < 3 or h < 1 or x + w > 12:
            raise ValueError('grid must be [column, row, columns >= 3, rows >= 1] inside 12 columns')
        cells = {(i, j) for i in range(x, x+w) for j in range(y, y+h)}
        if occupied & cells:
            raise ValueError('Overlapping card: ' + c['id'])
        occupied |= cells
        if not c.get('sources') or not set(c['sources']) <= set(ids):
            raise ValueError('Each card must reference declared sources: ' + c['id'])
        if c['type'] in ('tasks', 'projects'):
            for item in c['items']:
                if item['status'] not in STATUSES:
                    raise ValueError('Unknown status: ' + item['status'])
                if c['type'] == 'projects':
                    if type(item['done']) is not int or type(item['total']) is not int:
                        raise ValueError('Project task counts must be integers')
                    done = number(item['done'], 'done')
                    total = number(item['total'], 'total', 1)
                    if done > total:
                        raise ValueError('Project done cannot exceed total')
        if c['type'] == 'timeline':
            if c.get('layout', 'vertical') not in ('vertical', 'horizontal'):
                raise ValueError('Timeline layout must be vertical or horizontal')
            for item in c['items']:
                if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', item['date']):
                    raise ValueError('Timeline dates must be YYYY-MM-DD')
                date.fromisoformat(item['date'])
        if c['type'] == 'table':
            if not c['columns'] or any(len(row) != len(c['columns']) for row in c['rows']):
                raise ValueError('Table rows must match column count')
            if c.get('widths') and (len(c['widths']) != len(c['columns']) or any(number(v,'column width',1) < 1 for v in c['widths'])):
                raise ValueError('Table widths must match columns')
        if c['type'] == 'hero' and not 1 <= len(c['stats']) <= 4:
            raise ValueError('Hero requires 1–4 stats')
        report_visuals.validate(c)
        if c.get('variant','standard') != 'standard' and c['type'] not in ('metric','trend'):
            raise ValueError('Compact/expanded variants are supported on metric and trend')
        if c['type']=='projects':
            for item in c['items']:
                if 'previous_done' in item:
                    if type(item['previous_done']) is not int or not 0<=item['previous_done']<=item['total']:
                        raise ValueError('previous_done must be within the same task total')
                    report_visuals.required_text(item,'previous_period')
        if c.get('tone', 'normal') not in ('normal', 'accent'):
            raise ValueError('tone must be normal or accent')


@lru_cache(maxsize=1)
def font_metrics():
    return json.loads((SKILL/'assets/fonts/metrics.json').read_text())


def text_width(value, theme, size, tracking=0):
    metrics = font_metrics().get(theme.get('font_file'), {})
    advances = metrics.get('advances', {})
    # No shaping engine at runtime: retain 3% headroom and ignore negative
    # tracking for fit estimates. Unknown glyphs reserve a full em.
    return sum(advances.get(str(ord(c)), 1.0) for c in value) * size * 1.03 + max(0, tracking) * max(0, len(value)-1)


class Painter:
    def __init__(self, group, theme, width, height):
        self.group, self.t, self.width, self.height = group, theme, width, height
        self.bottom = 0

    def text(self, x, y, value, size=20, width=None, color='ink', lines=None, tracking=0):
        value = str(value)
        width = width if width is not None else self.width-x-28
        # Bundled advance metrics; browser review still checks shaping and glyph fallback.
        chunks = []
        for paragraph in value.split('\n'):
            words = paragraph.split()
            line = ''
            for word in words:
                if text_width(word, self.t, size, tracking) > width:
                    raise ValueError(f'Unbreakable text exceeds width: {word!r}; widen its card or shorten it')
                if line and text_width(line + ' ' + word, self.t, size, tracking) > width:
                    chunks.append(line); line = word
                else:
                    line = (line + ' ' + word).strip()
            chunks.append(line)
        if lines is not None and len(chunks) > lines:
            raise ValueError(f'Text needs {len(chunks)} lines, allowed {lines}: {value!r}')
        height = len(chunks) * size * 1.35
        node = el(self.group, 'text', x=x, y=y+size, fill=self.t.get(color,color), font_size=size,
                  letter_spacing=tracking, **{'data-box': f'{x} {y} {width} {height}'})
        for i, chunk in enumerate(chunks):
            span = el(node, 'tspan', x=x, dy=0 if i == 0 else size*1.35)
            span.text = chunk
        self.bottom = max(self.bottom, y+height)
        return y+height

    def rect(self, x, y, width, height, fill, radius=0, stroke='none'):
        return el(self.group, 'rect', x=x, y=y, width=width, height=height, rx=radius,
                  fill=self.t.get(fill,fill), stroke=self.t.get(stroke,stroke))

    def rule(self, x, y, width):
        el(self.group, 'line', x1=x, y1=y, x2=x+width, y2=y, stroke=self.t['line'])

    def status(self, value):
        return {'done':'good','active':'accent','blocked':'bad','planned':'muted'}[value]


def timeline_arrow(parent, identifier, color, start, end, fade_distance):
    x1,y1=start; x2,y2=end
    length=math.hypot(x2-x1,y2-y1)
    defs=el(parent,'defs')
    gradient=el(defs,'linearGradient',id=identifier,gradientUnits='userSpaceOnUse',x1=x1,y1=y1,x2=x2,y2=y2)
    el(gradient,'stop',offset='0',stop_color=color,stop_opacity='0')
    el(gradient,'stop',offset=min(fade_distance/length,.9),stop_color=color,stop_opacity='.65')
    el(gradient,'stop',offset='1',stop_color=color,stop_opacity='.65')
    el(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke='url(#'+identifier+')',stroke_width=2)
    if x1==x2:
        shape=f'M {x2-6} {y2-9} L {x2} {y2} L {x2+6} {y2-9}'
    else:
        shape=f'M {x2-9} {y2-6} L {x2} {y2} L {x2-9} {y2+6}'
    el(parent,'path',d=shape,fill='none',stroke=color,stroke_width=2,stroke_linecap='round',stroke_linejoin='round',opacity='.65',**{'class':'timeline-arrowhead'})


def draw_card(p, c):
    w, h = p.width, p.height
    label = c.get('eyebrow', c.get('role', c['type'])).upper()
    p.text(28, 24, label, 13, w-56, 'muted', 1, 1)
    compact=c.get('variant')=='compact'
    y = p.text(28, 42 if compact else 51, c['title'], 40 if c.get('role')=='lead' else 22 if compact else 32 if c['type'] in ('hero','feature') else 28, w-56, lines=2, tracking=p.t['heading_tracking']) + 18
    kind = c['type']
    if kind in report_visuals.TYPES:
        report_visuals.draw(p,c,y)
    elif kind == 'hero':
        y = p.text(28, y, c.get('body',''), 20, w-56, 'muted', 2) + 26
        gap = 24
        col = (w-56-gap*(len(c['stats'])-1))/len(c['stats'])
        for i, stat in enumerate(c['stats']):
            x = 28+i*(col+gap)
            size = min(72, col/(max(len(str(stat['value'])),1)*.64))
            if size < 28:
                raise ValueError('Hero value too long; shorten the display value and preserve units in its label')
            p.text(x,y,stat['value'],size,col,'accent',1,-1.6)
            p.text(x,y+97,stat['label'],16,col,'muted',2)
    elif kind == 'metric':
        y += 0 if compact else 14
        size = min({'compact':48,'standard':112,'expanded':144}[c.get('variant','standard')], (w-56)/(max(len(str(c['value'])),1)*.64))
        if size < 36:
            raise ValueError('Metric value is too long')
        y = p.text(28,y,c['value'],size,w-56,'accent',1,-3)+(6 if compact else 10)
        y = p.text(28,y,c['label'],16 if compact else 20,w-56,'ink',2)+(6 if compact else 14)
        if c.get('context'):
            p.text(28,y,c['context'],13 if compact else 16,w-56,'muted',3)
    elif kind == 'timeline':
        items = sorted(c['items'], key=lambda item:item['date'])
        track=el(p.group,'g',aria_hidden='true',**{'class':'timeline-track'})
        if c.get('layout','vertical') == 'horizontal':
            stride=(w-120)/max(len(items),1)
            cy=y+50
            if items:
                timeline_arrow(track,'track-fade-'+c['id'],p.t['accent'],(12,cy),(w-28,cy),64)
            for i,item in enumerate(items):
                x=64+i*stride
                marker=el(p.group,'g',**{'data-date':item['date']})
                el(marker,'title').text=item['date']+' — '+item['label']
                p.text(x,y,item['date'],14,stride-24,'muted',1)
                el(marker,'circle',cx=x+12,cy=cy,r=12,fill=p.t['surface'],stroke=p.t['accent'],stroke_width=2)
                el(marker,'circle',cx=x+12,cy=cy,r=4,fill=p.t['accent'])
                if i==len(items)-1:
                    el(marker,'circle',cx=x+12,cy=cy,r=19,fill='none',stroke=p.t['accent'],opacity='.25')
                end=p.text(x,cy+30,('NEW · ' if item.get('new') else '')+item['label'],22,stride-24,lines=3)
                if item.get('detail'):
                    p.text(x,end+9,item['detail'],15,stride-24,'muted',3)
        else:
            centers=[]
            for i,item in enumerate(items):
                cy=y+20
                centers.append(cy)
                stamp=date.fromisoformat(item['date'])
                marker=el(p.group,'g',**{'data-date':item['date']})
                el(marker,'title').text=item['date']+' — '+item['label']
                p.text(28,y,str(stamp.day).zfill(2),27,58,'accent',1,-1)
                months=('JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC')
                p.text(28,y+34,months[stamp.month-1]+' '+str(stamp.year),10,70,'muted',1,.5)
                el(marker,'circle',cx=111,cy=cy,r=8,fill=p.t['surface'],stroke=p.t['accent'],stroke_width=2)
                el(marker,'circle',cx=111,cy=cy,r=3,fill=p.t['accent'])
                if i==len(items)-1:
                    el(marker,'circle',cx=111,cy=cy,r=14,fill='none',stroke=p.t['accent'],opacity='.25')
                end=p.text(139,y+2,('NEW · ' if item.get('new') else '')+item['label'],18,w-167,lines=3)
                if item.get('detail'):
                    end=p.text(139,end+4,item['detail'],13,w-167,'muted',2)
                y=max(y+62,end+18)
            if centers:
                front=centers[-1]+34
                timeline_arrow(track,'track-fade-'+c['id'],p.t['accent'],(111,centers[0]-30),(111,front),30)
                p.bottom=max(p.bottom,front)
    elif kind == 'tasks':
        for item in c['items']:
            p.rule(28,y-8,w-56)
            color = p.status(item['status'])
            p.rect(28,y+5,14,14,'none',3,color)
            if item['status'] == 'done':
                el(p.group,'path',d=f'M 31 {y+12} l 3 3 l 6 -7',fill='none',stroke=p.t[color],stroke_width=1.6)
            end = p.text(56,y,item['label'],18,w-84,lines=2)
            meta = STATUSES[item['status']]
            if item.get('owner'): meta += ' · ' + item['owner']
            if item.get('due'): meta += ' · ' + item['due']
            end = p.text(56,end+3,meta,14,w-84,color,2)
            y = end+17
    elif kind == 'projects':
        for item in c['items']:
            end = p.text(28,y,item['label'],20,w-56,lines=1)
            status = f"{STATUSES[item['status']]} · {item['done']}/{item['total']} tasks"
            end = p.text(28,end+4,status,14,w-56,p.status(item['status']),1)
            p.rect(28,end+10,w-56,4,'line',2)
            p.rect(28,end+10,(w-56)*item['done']/item['total'],4,p.status(item['status']),2)
            p.bottom=max(p.bottom,end+14)
            if 'previous_done' in item:
                xx=28+(w-56)*item['previous_done']/item['total']
                el(p.group,'line',x1=xx,y1=end+4,x2=xx,y2=end+20,stroke=p.t['ink'],stroke_width=2)
                end=p.text(28,end+23,f"Marker: {item['previous_done']}/{item['total']} at {item['previous_period']}",12,w-56,'muted',2)
            y=end+35
    elif kind == 'table':
        weights = c.get('widths',[1]*len(c['columns']))
        widths = [(w-56)*v/sum(weights) for v in weights]
        x=28
        for name,cw in zip(c['columns'],widths):
            p.text(x,y,name,13,cw-16,'muted',2)
            x+=cw
        y+=44
        for row in c['rows']:
            p.rule(28,y-9,w-56)
            x=28; end=y
            for cell,cw in zip(row,widths):
                end=max(end,p.text(x,y,cell,16,cw-16,lines=3));x+=cw
            y=end+22
    elif kind == 'feature':
        y=p.text(28,y,c['body'],22,w-56,lines=4)+20
        if c.get('highlights'):
            for value in c['highlights']:
                p.text(28,y,'+',18,22,'accent',1)
                y=p.text(54,y,value,17,w-82,lines=2)+10
    elif kind == 'callout':
        y=p.text(28,y,c['body'],21,w-56,lines=5)+16
        if c.get('footer'):
            p.text(28,y,c['footer'],15,w-56,'accent',3)
    if p.bottom > h-24:
        raise ValueError(f"Card {c['id']} overflows by {math.ceil(p.bottom-(h-24))}px; increase grid height or edit content")


def decorate(defs, group, c, theme, width, height, motion):
    """Decorative geometry never encodes data and stays behind report content."""
    cid='decor-'+c['id']
    clip=el(defs,'clipPath',id=cid)
    el(clip,'rect',x=0,y=0,width=width,height=height,rx=theme['radius'])
    fill=theme['surface']
    if theme.get('gradient'):
        gradient=el(defs,'linearGradient',id='gradient-'+c['id'],x1='0%',y1='0%',x2='100%',y2='100%')
        for i,color in enumerate(theme['gradient']):
            el(gradient,'stop',offset=f'{100*i/(len(theme["gradient"])-1)}%',stop_color=color)
        fill='url(#gradient-'+c['id']+')'
    el(group,'rect',x=0,y=0,width=width,height=height,rx=theme['radius'],fill=fill,stroke='none' if c.get('role')=='context' else theme['line'])
    art=el(group,'g',clip_path='url(#'+cid+')',aria_hidden='true')
    motif=theme.get('motif')
    if motif=='wave':
        wave=el(art,'g',opacity='.15',**({'class':'ambient-wave'} if motion else {}))
        # A curved wire mesh, concentrated in the lower-right corner.
        for n in range(13):
            y=height-80+n*14
            el(wave,'path',d=f'M {width*.28} {y+90} C {width*.52} {y-85}, {width*.72} {y+100}, {width+80} {y-90}',fill='none',stroke=theme['ink'],stroke_width='.9')
        for n in range(17):
            x=width*.3+n*width*.045
            el(wave,'path',d=f'M {x} {height+20} Q {x-75} {height-75} {x+90} {height-130}',fill='none',stroke=theme['ink'],stroke_width='.7')
    elif motif=='dots':
        dots=el(art,'g',opacity='.15',**({'class':'ambient-dots'} if motion else {}))
        for x in range(int(width*.70),int(width)+20,18):
            for y in range(12,int(height),18):
                el(dots,'circle',cx=x,cy=y,r='.85',fill=theme['ink'])
    elif motif=='grid':
        # Low-contrast construction lines never encode values or replace chart axes.
        grid=el(art,'g',opacity='.07')
        for x in range(20,int(width),32):
            el(grid,'line',x1=x,y1=0,x2=x,y2=height,stroke=theme['ink'],stroke_width='.8')
        for y in range(20,int(height),32):
            el(grid,'line',x1=0,y1=y,x2=width,y2=y,stroke=theme['ink'],stroke_width='.8')
    elif motif=='rings':
        for r in (55,80,105,130):
            el(art,'circle',cx=width-15,cy=height-10,r=r,fill='none',stroke=theme['ink'],stroke_width='1',opacity='.12')
    # A short typographic registration line gives technical tiles a crisp edge.
    if theme['font']=='JetBrains Mono' and not c.get('role'):
        el(art,'line',x1=width-64,y1=20,x2=width-20,y2=20,stroke=theme['ink'],stroke_width='2')


def render(data, theme_name):
    check_contract(data)
    themes = {p.stem:p for p in (SKILL/'assets/themes').glob('*.json')}
    if theme_name not in themes:
        raise ValueError('Unknown theme: ' + theme_name)
    t=json.loads(themes[theme_name].read_text())
    if type(t.get('schema_version',1)) is not int or t.get('schema_version',1)!=1: raise ValueError('Unsupported theme schema_version')
    def measure(card, tile, width):
        painter = Painter(ET.Element('measure'), tile, width, 100000)
        try:
            draw_card(painter, card)
        except (ValueError,KeyError,TypeError) as error:
            raise ValueError(f"Card {card['id']!r} ({card['title']}): {error}. Widen or split this card, or correct its data; do not shrink essential text.") from error
        return painter.bottom
    data = prepare(data, t, measure)
    validate(data)
    manifest=json.loads((SKILL/'assets/fonts/manifest.json').read_text())
    for name,expected in manifest['sha256'].items():
        if hashlib.sha256((SKILL/'assets/fonts'/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Font integrity check failed: '+name)
    measured=font_metrics().get(t['font_file'])
    if not measured or measured['sha256'] != manifest['sha256'][t['font_file']]:
        raise ValueError('Font metrics are missing or stale; regenerate metrics for the vendored font')
    font=base64.b64encode((SKILL/'assets/fonts'/t['font_file']).read_bytes()).decode()
    width=PRESETS[data.get('preset','screen')]; margin=48; gap=16; unit=116; top=206
    col=(width-2*margin-11*gap)/12
    rows=max(c['grid'][1]+c['grid'][3] for c in data['cards'])
    height=top+rows*(unit+gap)-gap+78
    root=ET.Element('{'+NS+'}svg',{'width':str(width),'height':str(height),'viewBox':f'0 0 {width} {height}',
        'role':'img','aria-labelledby':'report-title report-description'})
    el(root,'title',id='report-title').text=data['title']+' — '+data['period']
    el(root,'desc',id='report-description').text=data['summary']+(' Illustrative demo data.' if data.get('demo') else '')
    font_dir = (SKILL/'assets/fonts'/t['font_file']).parent
    font_license = font_dir/('OFL.txt' if (font_dir/'OFL.txt').exists() else 'LICENSE.txt')
    el(root,'metadata').text=json.dumps({'theme':theme_name,'report':data,
        'embedded_font': {'family':t['font'], 'license':font_license.read_text(),
                          'sha256':manifest['sha256'][t['font_file']]}},ensure_ascii=False)
    defs=el(root,'defs')
    el(defs,'style').text=f"@font-face{{font-family:'Report Font';src:url(data:font/woff2;base64,{font}) format('woff2');font-weight:400}}text{{font-family:'Report Font',{'monospace' if t['font']=='JetBrains Mono' else 'sans-serif'};font-weight:400}}"
    el(defs,'style').text = """
@keyframes mesh-wave { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-7px); } }
@keyframes dot-breathe { 0%,100% { opacity: .10; } 50% { opacity: .22; } }
.ambient-wave { animation: mesh-wave 14s ease-in-out infinite; }
.ambient-dots { animation: dot-breathe 10s ease-in-out infinite; }
@media (prefers-reduced-motion: reduce) { .ambient-wave,.ambient-dots { animation: none !important; } }
@media print { .ambient-wave,.ambient-dots { animation: none !important; } }
"""
    el(root,'rect',width=width,height=height,fill=t['background'])
    header=Painter(el(root,'g',id='header'),t,width,height)
    header.text(margin,38,data['period'].upper()+' / '+data.get('edition','MONTHLY REPORT'),14,width-96,'muted',1,1.3)
    header.text(margin,72,data['title'],48,width-96,lines=1,tracking=-1.8)
    header.text(margin,143,data['summary'],19,width-96,'muted',1)
    for c in data['cards']:
        x,y,cols,rs=c['grid'];cw=col*cols+gap*(cols-1);ch=unit*rs+gap*(rs-1)
        group=el(root,'g',id='card-'+c['id'],transform=f'translate({margin+x*(col+gap):.3f} {top+y*(unit+gap)})',role='group',aria_labelledby='title-'+c['id'],**{'data-card-box':f'0 0 {cw} {ch}'})
        el(group,'title',id='title-'+c['id']).text=c['title']
        el(group,'desc').text='Sources: '+', '.join(c['sources'])
        tile=tile_theme(t,c)
        decorate(defs,group,c,tile,cw,ch,data.get('motion','subtle')=='subtle')
        painter=Painter(group,tile,cw,ch)
        try:
            draw_card(painter,c)
        except (ValueError,KeyError,TypeError) as error:
            raise ValueError(f"Card {c['id']!r} ({c['title']}): {error}. Check this card's schema and available space.") from error
    footer=Painter(el(root,'g',id='footer'),t,width,height)
    footer.text(margin,height-43,('ILLUSTRATIVE DATA · ' if data.get('demo') else '')+data.get('footer','Source references embedded in SVG metadata.'),13,width-96,'muted',1)
    ET.indent(root,space='  ')
    return ET.tostring(root,encoding='unicode',xml_declaration=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--theme',help='Override the source theme (default: orchard)')
    parser.add_argument('--replace',action='store_true',help='Atomically replace the output after successful rendering')
    parser.add_argument('--preset',choices=sorted(PRESETS),help='Destination geometry; automatic grids adapt to it')
    parser.add_argument('--reading',action='store_true',help='Include a responsive reading view in interactive HTML')
    parser.add_argument('--interactive',action='store_true',help='Write an offline HTML viewer with clickable detail zoom')
    parser.add_argument('--static',action='store_true',help='Disable decorative animation')
    args=parser.parse_args()
    try:
        data=json.loads(args.input.read_text())
        if args.preset: data['preset']=args.preset
        if args.reading:
            if not args.interactive: raise ValueError('--reading requires --interactive')
            data['reading_view']=True
        if args.static: data['motion']='off'
        theme=args.theme or data.get('theme','orchard')
        svg=render(data,theme)
        if args.interactive:
            if args.output.suffix.lower() not in ('.html','.htm'): raise ValueError('Interactive output must use .html or .htm')
            svg=render_html(data,theme,svg)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        if args.replace:
            if args.output.is_symlink(): raise ValueError('Refusing to replace a symlink')
            descriptor, temporary = tempfile.mkstemp(prefix='.report-', dir=args.output.parent)
            try:
                with os.fdopen(descriptor,'w',encoding='utf-8') as target: target.write(svg+'\n')
                os.replace(temporary,args.output)
            finally:
                if os.path.exists(temporary): os.unlink(temporary)
        else:
            with args.output.open('x',encoding='utf-8') as target: target.write(svg+'\n')
    except (ValueError,KeyError,TypeError,OSError) as error:
        parser.exit(1,f'Error: {error}\n')
    print(args.output)


if __name__=='__main__': main()
