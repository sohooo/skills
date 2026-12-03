"""Responsive, semantic reading companion for the same curated report data."""
from html import escape

# Layout and plotting instructions are not reader-facing facts.
OMIT = {'id','type','grid','sources','details','role','eyebrow','variant','tone',
        'layout','domain','direction','delta_unit','widths','reading_view'}
LABELS = {'previous':'Previous value','previous_period':'Comparison period',
          'current':'Current value','total':'Total tasks','done':'Completed tasks',
          'unplanned':'Additional completed work','planned':'Committed',
          'expected':'Expected by reporting date','series':'History',
          'previous_done':'Previously completed','null':'Not recorded'}


def facts(value):
    if value is None: return '<span>Not recorded</span>'
    if isinstance(value, dict):
        return '<dl>'+''.join('<div><dt>'+escape(LABELS.get(k,k.replace('_',' ').capitalize()))+'</dt><dd>'+facts(v)+'</dd></div>' for k,v in value.items() if k not in OMIT)+'</dl>'
    if isinstance(value, list):
        return '<ul>'+''.join('<li>'+facts(v)+'</li>' for v in value)+'</ul>'
    return escape(str(value))


def card_facts(card):
    kind = card['type']
    if kind in ('callout','feature'):
        return '<p class="reading-body">'+escape(card['body'])+'</p>'+(''.join('<p>'+escape(v)+'</p>' for v in card.get('highlights',[])))+('<p>'+escape(card['footer'])+'</p>' if card.get('footer') else '')
    if kind == 'metric':
        return '<strong class="reading-value">'+escape(str(card['value']))+'</strong><p>'+escape(card['label'])+'</p><p>'+escape(card.get('context',''))+'</p>'
    if kind == 'comparison':
        return '<div class="reading-comparison">'+''.join('<div><p>'+escape(card[side+'_label'])+'</p><strong class="reading-value">'+escape(str(card[side]))+' <small>'+escape(card['unit'])+'</small></strong><p>'+escape(card[side+'_period'])+'</p></div>' for side in ('before','after'))+'</div>'
    if kind == 'workflow':
        return ''.join('<h3>'+label+'</h3><ol>'+''.join('<li>'+escape(v)+'</li>' for v in card[key])+'</ol>' for key,label in [('before','Before'),('after','After')])+'<p>'+escape(card['outcome'])+'</p>'
    if kind == 'tasks':
        labels={'done':'Done','active':'In progress','blocked':'Blocked','planned':'Planned'}
        return '<ul class="reading-tasks">'+''.join('<li><span>'+escape(labels[row['status']])+'</span> '+escape(row['label'])+'</li>' for row in card['items'])+'</ul>'
    if kind == 'table':
        return '<div class="reading-table" tabindex="0" role="region" aria-label="Scrollable data table"><table><thead><tr>'+''.join('<th scope="col">'+escape(str(v))+'</th>' for v in card['columns'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>' for row in card['rows'])+'</tbody></table></div>'
    return facts({k:v for k,v in card.items() if k not in OMIT and k!='title'})


def render_reading(data, theme, token_style, tile_theme):
    cards=[]
    for card in data['cards']:
        style=token_style(tile_theme(theme,card))
        button=''
        if card.get('details'):
            button=f'<button class="detail-trigger reading-trigger" style="{escape(style,quote=True)}" data-detail="detail-{card["id"]}" aria-label="View details: {escape(card["title"],quote=True)}" aria-haspopup="dialog" aria-expanded="false">View details ↗</button>'
        source_map={s['id']:s for s in data['sources']}
        sources='; '.join(source_map[s]['label']+' · '+source_map[s].get('locator','') for s in card['sources'])
        cards.append(f'<article class="reading-card" style="{escape(style,quote=True)}"><p class="detail-kicker">{escape(card.get("eyebrow",card.get("role","Evidence")))}</p><h2>{escape(card["title"])}</h2>{card_facts(card)}{button}<p class="reading-source">{escape(sources)}</p></article>')
    return '<section class="reading-report" aria-label="Report reading view"><header><p>'+escape(data['period'])+'</p><h1>'+escape(data['title'])+'</h1><p>'+escape(data['summary'])+'</p></header>'+''.join(cards)+'<p>'+escape(data.get('footer',''))+'</p></section>'
