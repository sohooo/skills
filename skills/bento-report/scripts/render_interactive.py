"""Optional, self-contained HTML detail viewer for native SVG reports."""
from copy import deepcopy
from editorial import tile_theme
from reading_view import render_reading
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
NS='{http://www.w3.org/2000/svg}'


def validate_details(data):
    source_ids={s['id'] for s in data.get('sources',[])}
    for card in data.get('cards',[]):
        detail=card.get('details')
        if detail is None: continue
        if not isinstance(detail,dict) or not isinstance(detail.get('body'),str) or not detail['body'].strip():
            raise ValueError('details requires a nonempty body')
        if detail.get('mode','visual') not in ('visual','focus'): raise ValueError('Detail mode must be visual or focus')
        if detail.get('mode') == 'focus' and (not isinstance(detail.get('anchor'),str) or not detail['anchor'].strip()): raise ValueError('Focus details require a concise anchor')
        if 'title' in detail and (not isinstance(detail['title'],str) or not detail['title'].strip()): raise ValueError('Detail title must be text')
        if 'sources' in detail and (not isinstance(detail['sources'],list) or not detail['sources'] or not set(detail['sources'])<=source_ids): raise ValueError('Details must reference declared sources')
        if not isinstance(detail.get('items',[]),list): raise ValueError('Detail items must be a list')
        for item in detail.get('items',[]):
            if not isinstance(item,dict) or not isinstance(item.get('label'),str) or not item['label'].strip(): raise ValueError('Detail item requires a label')
            for key in ('value','text'):
                if key in item and not isinstance(item[key],str): raise ValueError('Detail item value/text must be strings')


def render_html(data,theme,svg):
    validate_details(data)
    if not any(c.get('details') for c in data['cards']): raise ValueError('Interactive reports need at least one card with details')
    t=json.loads((ROOT/'assets/themes'/f'{theme}.json').read_text())
    root=ET.fromstring(svg);root.set('role','group')
    width,height=float(root.get('width')),float(root.get('height'))
    defs=root.find(NS+'defs');base_style=defs.find(NS+'style').text.split('text{')[0]
    buttons=[];templates=[];appendices=[]
    source_map={s['id']:s for s in data['sources']}
    def tokens(tile):
        values={k:tile[k] for k in ('surface','ink','muted','accent','line')}
        values.update(page=tile['background'],radius=str(tile['radius'])+'px',halo=tile['accent']+'33')
        return ';'.join('--'+k+':'+str(v) for k,v in values.items())
    for c in data['cards']:
        if not c.get('details'):continue
        d=c['details'];id=c['id'];tile=tile_theme(t,c)
        group=root.find(f"{NS}g[@id='card-{id}']")
        _,_,cw,ch=map(float,group.get('data-card-box').split())
        xy=group.get('transform').removeprefix('translate(').removesuffix(')').split();x,y=map(float,xy)
        style=tokens(tile)+f';left:{x/width*100}%;top:{y/height*100}%;width:{cw/width*100}%;height:{ch/height*100}%'
        icon='<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M9 2h5v5M14 2 8 8M7 14H2V9M2 14l6-6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        buttons.append(f'<button class="detail-trigger" style="{escape(style,quote=True)}" data-detail="detail-{id}" aria-label="View details: {escape(c["title"],quote=True)}" aria-haspopup="dialog" aria-expanded="false"><span class="detail-cue"><span>View details</span>{icon}</span></button>')
        preview=ET.Element(NS+'svg',{'viewBox':f'0 0 {cw} {ch}','role':'img','aria-label':c['title']})
        preview.append(deepcopy(defs));copy=deepcopy(group);copy.attrib.pop('transform');preview.append(copy)
        # Isolate cloned IDs so gradient and clip references stay local in HTML.
        mapping={node.get('id'):'detail-'+id+'-'+node.get('id') for node in preview.iter() if node.get('id')}
        for node in preview.iter():
            for key,value in list(node.attrib.items()):
                if key=='id':node.set(key,mapping[value])
                else:
                    for old,new in mapping.items():value=value.replace('url(#'+old+')','url(#'+new+')')
                    if key=='aria-labelledby':value=' '.join(mapping.get(v,v) for v in value.split())
                    node.set(key,value)
        rows=''.join('<div class="detail-item"><h3>'+escape(item['label'])+'</h3>'+('<strong class="detail-value">'+escape(item['value'])+'</strong>' if 'value' in item else '')+('<p>'+escape(item['text'])+'</p>' if 'text' in item else '')+'</div>' for item in d.get('items',[]))
        refs=list(dict.fromkeys(c['sources']+d.get('sources',[])))
        sources='<br>'.join(escape(source_map[s]['label']+' · '+source_map[s].get('locator','')) for s in refs)
        copy_html=f'<div class="detail-copy"><p class="detail-kicker">{escape(data["period"])} / Further detail</p><h2 id="detail-heading-{id}">{escape(d.get("title",c["title"]))}</h2><div class="detail-body">{escape(d["body"])}</div><div class="detail-items">{rows}</div><div class="detail-sources">Sources<br>{sources}</div></div>'
        preview_attrs=' tabindex="0" role="region" aria-label="Scrollable diagram preview"' if cw/ch>2 else ''
        preview_hint='<p class="diagram-hint">Scroll diagram sideways ↔</p>' if cw/ch>2 else ''
        focus = d.get('mode') == 'focus'
        preview_html = ('<div class="detail-preview focus-anchor"><p>'+escape(c['title'])+'</p><strong>'+escape(d['anchor'])+'</strong></div>') if focus else ('<div class="detail-preview"'+preview_attrs+'>'+preview_hint+ET.tostring(preview,encoding='unicode')+'</div>')
        templates.append(f'<template id="detail-{id}" data-wide="{str(focus or cw/ch>2).lower()}">'+preview_html+copy_html+'</template>')
        appendices.append('<section class="detail-record">'+copy_html.replace('id="detail-heading-'+id+'"','id="print-heading-'+id+'"')+'</section>')
    reading = render_reading(data,t,tokens,tile_theme) if data.get('reading_view') else ''
    switch = '<input class="reading-toggle" type="checkbox" id="reading-toggle"><label class="reading-label" for="reading-toggle">Reading view</label>' if reading else ''
    css=(ROOT/'assets/interactive/viewer.css').read_text();js=(ROOT/'assets/interactive/viewer.js').read_text()
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(data['title'])}</title><style>{base_style}\n{css}</style></head>
<body style="{escape(tokens(t),quote=True)}" data-motion="{escape(data.get('motion','subtle'),quote=True)}">
<main class="{'has-reading' if reading else ''}">{switch}<div class="viewer-help">Select a tile marked “View details” to explore. Press Escape to return.</div><div class="report">{ET.tostring(root,encoding='unicode')}{''.join(buttons)}</div>{reading}{''.join(appendices)}</main>
{''.join(templates)}
<dialog aria-modal="true"><button class="close-detail" aria-label="Close details" autofocus>×</button><div class="detail-layout"></div><div class="detail-footer"><button class="more-details" type="button">More details ↓</button><span class="details-end" hidden>All details shown</span></div></dialog>
<noscript><style>.detail-record{{display:block;padding:24px}}.detail-trigger,.viewer-help{{display:none}}</style><p>Interactive zoom needs JavaScript. All details are included below the report.</p></noscript>
<script>{js}</script></body></html>'''
