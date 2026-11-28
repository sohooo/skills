"""Additional SVG-native reporting components. No runtime dependencies."""
from datetime import date
import math
import xml.etree.ElementTree as ET

TYPES = {'trend','target','comparison','health','delivery','roadmap','risks','scorecard','summary','workflow','heatmap','waterfall'}
HEALTH = {'on-track':'On track','at-risk':'At risk','off-track':'Off track','unknown':'Unknown'}
NS = 'http://www.w3.org/2000/svg'


def el(parent, tag, **attrs):
    return ET.SubElement(parent, '{'+NS+'}'+tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def finite(value):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError('Chart values must be finite numbers; missing values must be explicit nulls')
    return value


def stamp(value):
    parsed=date.fromisoformat(value)
    if parsed.isoformat()!=value: raise ValueError('Use ISO YYYY-MM-DD dates')
    return parsed.toordinal()


def required_text(obj, *keys):
    for key in keys:
        if not isinstance(obj.get(key),str) or not obj[key].strip(): raise ValueError(key+' must be nonempty text')


def validate(c):
    kind=c['type']
    if c.get('variant','standard') not in ('compact','standard','expanded'): raise ValueError('Unknown variant')
    if kind not in TYPES: return
    if kind in ('health','roadmap','risks','scorecard') and not c.get('items'): raise ValueError('Component requires at least one item')
    if kind=='trend':
        required_text(c,'unit','previous_period','direction')
        if c['direction'] not in ('up','down','neutral'): raise ValueError('direction must be up, down or neutral')
        finite(c['current']); finite(c['previous'])
        if len(c['series'])<2: raise ValueError('Trend requires at least two dated samples')
        dates=[stamp(s['date']) for s in c['series']]
        if dates!=sorted(set(dates)): raise ValueError('Trend dates must be unique and increasing')
        for s in c['series']:
            if s['value'] is not None: finite(s['value'])
        if c['series'][-1]['value']!=c['current']: raise ValueError('Last sample must match current')
        if not any(s['value'] is not None for s in c['series']): raise ValueError('Trend has no observations')
        if 'domain' in c:
            lo,hi=map(finite,c['domain'])
            if lo>=hi or any(s['value'] is not None and not lo<=s['value']<=hi for s in c['series']): raise ValueError('Trend domain must include all observations')
    if kind in ('target','scorecard'):
        rows=c['items'] if kind=='scorecard' else [c]
        if not rows: raise ValueError('At least one target is required')
        for row in rows:
            required_text(row,'unit','direction')
            if row['direction'] not in ('up','down'): raise ValueError('Target direction must be up or down')
            lo,hi=map(finite,row['domain'])
            if lo>=hi: raise ValueError('Target domain must increase')
            for key in ('actual','target','baseline','expected'):
                if key in row and not lo<=finite(row[key])<=hi: raise ValueError(key+' is outside target domain')
            for key in ('actual','target'): finite(row[key])
            if 'expected' in row: required_text(row,'as_of') ; stamp(row['as_of'])
            if kind=='scorecard': required_text(row,'label'); finite(row['baseline'])
    if kind=='comparison':
        required_text(c,'unit','before_label','after_label','before_period','after_period')
        finite(c['before']); finite(c['after'])
    if kind=='health':
        if not c['items']: raise ValueError('Health matrix requires rows')
        for row in c['items']:
            required_text(row,'label','owner','milestone')
            for key in ('schedule','scope','quality'):
                if row[key] not in HEALTH: raise ValueError('Unknown health status')
    if kind=='delivery':
        required_text(c,'unit')
        for key in ('planned','delivered','unplanned'):
            if type(c[key]) is not int or c[key]<0: raise ValueError('Delivery counts must be nonnegative integers')
        if c['delivered']>c['planned']: raise ValueError('Delivered commitments cannot exceed planned; use unplanned separately')
        if c['planned']+c['unplanned']==0: raise ValueError('Delivery needs at least one item')
    if kind=='roadmap':
        start,end=stamp(c['start']),stamp(c['end'])
        if start>=end: raise ValueError('Roadmap date window must increase')
        if not start<=stamp(c['as_of'])<=end: raise ValueError('as_of outside roadmap window')
        for row in c['items']:
            required_text(row,'label')
            if not start<=stamp(row['start'])<=stamp(row['end'])<=end: raise ValueError('Roadmap lane outside date window')
            for m in row.get('milestones',[]):
                required_text(m,'label')
                if not stamp(row['start'])<=stamp(m['date'])<=stamp(row['end']): raise ValueError('Milestone outside its lane')
    if kind=='risks':
        for row in c['items']:
            required_text(row,'label','owner','action')
            if row['kind'] not in ('risk','decision') or row['impact'] not in ('high','medium','low'): raise ValueError('Invalid risk kind or impact')
            stamp(row['due'])
    if kind=='summary':
        if not 1<=len(c['items'])<=4: raise ValueError('Summary needs one to four facts')
        for row in c['items']: required_text(row,'label','value','detail')
    if kind=='workflow':
        for lane in ('before','after'):
            if not 2<=len(c[lane])<=4: raise ValueError('Workflow lanes require two to four steps')
            if any(not isinstance(x,str) or not x.strip() for x in c[lane]): raise ValueError('Workflow steps must be text')
        required_text(c,'outcome')
    if kind=='heatmap':
        required_text(c,'unit')
        if not c['columns'] or not c['rows']: raise ValueError('Heatmap must have rows and columns')
        lo,hi=map(finite,c['domain'])
        if lo>=hi: raise ValueError('Heatmap domain must increase')
        for row in c['rows']:
            if len(row['values'])!=len(c['columns']): raise ValueError('Heatmap shape mismatch')
            for v in row['values']:
                if v is not None and not lo<=finite(v)<=hi: raise ValueError('Heatmap value outside domain')
    if kind=='waterfall':
        required_text(c,'unit','start_label','end_label')
        finite(c['start']);finite(c['end'])
        for row in c['changes']: required_text(row,'label'); finite(row['value'])
        if not math.isclose(c['start']+sum(x['value'] for x in c['changes']),c['end'],rel_tol=1e-9,abs_tol=1e-9): raise ValueError('Waterfall changes do not reconcile to end')


def fmt(v):
    return f'{v:,.2f}'.rstrip('0').rstrip('.') if v%1 else f'{v:,.0f}'


def line(p,x1,y1,x2,y2,color='accent',dash=None,width=2):
    attrs=dict(x1=x1,y1=y1,x2=x2,y2=y2,stroke=p.t[color],stroke_width=width)
    if dash: attrs['stroke_dasharray']=dash
    return el(p.group,'line',**attrs)


def target(p,row,y,width):
    lo,hi=row['domain'];x=28;scale=lambda v:x+(v-lo)/(hi-lo)*width
    p.text(x,y,f"{fmt(row['actual'])} {row['unit']}  /  target {fmt(row['target'])}",22,width,lines=2)
    y+=65
    p.rect(x,y,width,14,'line',3)
    p.rect(x,y,scale(row['actual'])-x,14,'accent',3)
    line(p,scale(row['target']),y-9,scale(row['target']),y+23,'ink',width=3)
    if 'baseline' in row: el(p.group,'circle',cx=scale(row['baseline']),cy=y+7,r=5,fill=p.t['surface'],stroke=p.t['ink'],stroke_width=2)
    if 'expected' in row: line(p,scale(row['expected']),y-9,scale(row['expected']),y+23,'ink','3 3')
    p.text(x,y+28,fmt(lo),13,width/2,'muted',1)
    p.text(x+width-90,y+28,fmt(hi),13,90,'muted',1)
    met=row['actual']>=row['target'] if row['direction']=='up' else row['actual']<=row['target']
    legend=('Target met' if met else 'Target not met')+' · '+('Higher' if row['direction']=='up' else 'Lower')+' is better'
    bottom=p.text(x,y+54,legend,14,width,'muted',2)
    extras=[]
    if 'baseline' in row: extras.append('Circle: baseline '+fmt(row['baseline']))
    if 'expected' in row: extras.append('Dashed: expected '+fmt(row['expected'])+' at '+row['as_of'])
    if extras: bottom=p.text(x,bottom+8,' · '.join(extras),13,width,'muted',2)
    return bottom


def draw(p,c,y):
    kind=c['type'];w=p.width-56;x=28
    if kind=='trend':
        compact=c.get('variant')=='compact'
        y=p.text(x,y,fmt(c['current'])+' '+c['unit'],36 if compact else 60,w,'accent',1)+8
        delta=c['current']-c['previous']
        label=('+' if delta>0 else '')+fmt(delta)+' '+c.get('delta_unit',c['unit'])+' vs '+c['previous_period']
        y=p.text(x,y,label,16,w,'ink',2)+8
        if c['direction']!='neutral':
            sense='Unchanged' if delta==0 else ('Improved' if (delta>0)==(c['direction']=='up') else 'Declined')
            y=p.text(x,y,sense,13,w,'muted',1)+14
        else: y+=14
        points=[s['value'] for s in c['series'] if s['value'] is not None]
        lo,hi=c.get('domain',[min(points),max(points)])
        if lo==hi: lo-=1;hi+=1
        height=54 if compact else (140 if c.get('variant')=='expanded' else 95)
        first,last=stamp(c['series'][0]['date']),stamp(c['series'][-1]['date'])
        p.rule(x,y+height,w)
        segments=[];segment=[]
        for s in c['series']:
            if s['value'] is None:
                if segment: segments.append(segment);segment=[]
                continue
            xx=x+(stamp(s['date'])-first)/(last-first)*w; yy=y+height-(s['value']-lo)/(hi-lo)*height
            segment.append((xx,yy));point=el(p.group,'circle',cx=xx,cy=yy,r=3,fill=p.t['accent'])
            el(point,'title').text=s['date']+': '+fmt(s['value'])+' '+c['unit']
        if segment:segments.append(segment)
        for segment in segments:
            el(p.group,'polyline',points=' '.join(f'{a},{b}' for a,b in segment),fill='none',stroke=p.t['accent'],stroke_width=3)
        y=p.text(x,y+height+12,c['series'][0]['date']+' → '+c['series'][-1]['date'],13,w,'muted',1)+6
        p.text(x,y,f"Range {fmt(lo)}–{fmt(hi)} {c['unit']} · gaps = missing",12,w,'muted',2)
    elif kind=='target': target(p,c,y,w)
    elif kind=='scorecard':
        for row in c['items']:
            y=p.text(x,y,row['label'],20,w,lines=2)+12
            y=target(p,row,y,w)+25
    elif kind=='comparison':
        half=(w-40)/2
        for xx,label,period,value in [(x,c['before_label'],c['before_period'],c['before']),(x+half+40,c['after_label'],c['after_period'],c['after'])]:
            p.text(xx,y,label,16,half,'muted',2)
            p.text(xx,y+50,fmt(value),48,half,'accent',1)
            p.text(xx,y+120,period,14,half,'muted',2)
        delta=c['after']-c['before'];p.text(x,y+175,('+' if delta>0 else '')+fmt(delta)+' '+c['unit']+' change',20,w,lines=2)
    elif kind=='health':
        cols=[.25,.18,.18,.18,.21];positions=[x]
        for fraction in cols:positions.append(positions[-1]+fraction*w)
        for i,label in enumerate(['PROJECT','SCHEDULE','SCOPE','QUALITY','OWNER']):p.text(positions[i],y,label,12,w*cols[i]-12,'muted',1)
        y+=35
        for row in c['items']:
            p.rule(x,y-8,w)
            values=[row['label']]+[HEALTH[row[k]] for k in ('schedule','scope','quality')]+[row['owner']]
            ends=[]
            for i,v in enumerate(values):
                offset=0
                if 1<=i<=3:
                    state=row[('schedule','scope','quality')[i-1]];xx=positions[i]+5;yy=y+9;offset=18
                    if state=='at-risk': el(p.group,'path',d=f'M {xx} {yy-5} l 5 5 l -5 5 l -5 -5 Z',fill='none',stroke=p.t['ink'])
                    elif state=='off-track':
                        line(p,xx-4,yy-4,xx+4,yy+4,'ink');line(p,xx-4,yy+4,xx+4,yy-4,'ink')
                    else:
                        dot=el(p.group,'circle',cx=xx,cy=yy,r=4,fill=p.t['accent'] if state=='on-track' else 'none',stroke=p.t['ink'])
                        if state=='unknown':dot.set('stroke-dasharray','2 2')
                ends.append(p.text(positions[i]+offset,y,v,15,w*cols[i]-12-offset,lines=2))
            y=p.text(x,max(ends)+8,'Next: '+row['milestone'],13,w,'muted',2)+22
    elif kind=='delivery':
        rows=[('Committed',c['planned'],'line'),('Delivered',c['delivered'],'accent'),('Carryover',c['planned']-c['delivered'],'muted'),('Unplanned done',c['unplanned'],'ink')]
        maxv=max(v for _,v,_ in rows)
        for label,v,color in rows:
            p.text(x,y,label,17,w*.42,lines=1)
            p.rect(x+w*.44,y+5,w*.40*v/maxv,16,color,2)
            p.text(x+w*.87,y,fmt(v),17,w*.13,lines=1);y+=43
        p.text(x,y,c['unit']+' · delivered excludes unplanned',13,w,'muted',2)
    elif kind=='roadmap':
        start,end=stamp(c['start']),stamp(c['end']);left=x+190;rw=w-190
        scale=lambda d:left+(stamp(d)-start)/(end-start)*rw
        p.text(left,y,c['start']+' → '+c['end'],13,rw,'muted',1);y+=35;top=y
        for row in c['items']:
            p.text(x,y,row['label'],16,170,lines=2)
            p.rect(scale(row['start']),y+5,max(2,scale(row['end'])-scale(row['start'])),14,'accent',3)
            dates=row['start']+' – '+row['end']
            for m in row.get('milestones',[]):
                xx=scale(m['date']);el(p.group,'path',d=f'M {xx} {y} l 7 12 l -7 12 l -7 -12 Z',fill=p.t['surface'],stroke=p.t['ink'])
                dates+=' · '+m['date']+': '+m['label']
            y=p.text(left,y+31,dates,12,rw,'muted',3)+22
        line(p,scale(c['as_of']),top-5,scale(c['as_of']),y-10,'ink','5 5')
        p.text(x,y,'Dashed line: '+c['as_of']+' · diamonds: milestones',13,w,'muted',2)
    elif kind=='risks':
        for row in c['items']:
            y=p.text(x,y,row['kind'].upper()+' / '+row['impact'].upper()+' IMPACT',12,w,'accent',1)+7
            y=p.text(x,y,row['label'],21,w,lines=2)+8
            y=p.text(x,y,row['action'],16,w,lines=3)+8
            y=p.text(x,y,row['owner']+' · due '+row['due'],13,w,'muted',2)+22
    elif kind=='summary':
        cw=w/len(c['items'])
        for i,row in enumerate(c['items']):
            xx=x+i*cw
            if i:line(p,xx-12,y,xx-12,y+130,'line',width=1)
            p.text(xx,y,row['label'],13,cw-24,'muted',1)
            p.text(xx,y+30,row['value'],28,cw-24,'accent',1)
            p.text(xx,y+78,row['detail'],15,cw-24,lines=3)
    elif kind=='workflow':
        for lane in ('before','after'):
            y=p.text(x,y,lane.upper(),13,w,'muted',1)+16
            cw=(w-28*(len(c[lane])-1))/len(c[lane]);end=y
            for i,label in enumerate(c[lane]):
                xx=x+i*(cw+28);p.rect(xx,y,cw,90,'tint',8,'line')
                end=max(end,p.text(xx+14,y+18,label,17,cw-28,lines=2))
                if i<len(c[lane])-1:
                    line(p,xx+cw+4,y+45,xx+cw+23,y+45)
                    el(p.group,'path',d=f'M {xx+cw+17} {y+40} l 6 5 l -6 5',fill='none',stroke=p.t['accent'])
            y=max(end,y+90)+22
        p.text(x,y,c['outcome'],20,w,'accent',3)
    elif kind=='heatmap':
        left=x+135;cw=(w-135)/len(c['columns']);lo,hi=c['domain']
        for i,label in enumerate(c['columns']):p.text(left+i*cw,y,label,13,cw-10,'muted',2)
        y+=43
        for row in c['rows']:
            p.text(x,y+9,row['label'],15,120,lines=2)
            for i,value in enumerate(row['values']):
                xx=left+i*cw; p.rect(xx,y,cw-8,45,'surface',3,'line')
                if value is not None:
                    box=p.rect(xx,y,cw-8,45,'accent',3);box.set('opacity',str(.08+.22*(value-lo)/(hi-lo)))
                p.text(xx+10,y+10,'—' if value is None else fmt(value),15,cw-28,lines=1)
            y+=57
        p.text(x,y,f"{c['unit']} · {fmt(lo)}–{fmt(hi)} low to high · — missing",13,w,'muted',2)
    elif kind=='waterfall':
        totals=[c['start']];running=c['start'];bars=[(c['start_label'],0,running)]
        for row in c['changes']:
            old=running;running+=row['value'];totals.append(running);bars.append((row['label'],old,running))
        bars.append((c['end_label'],0,c['end']));lo=min([0]+totals);hi=max([0]+totals)
        if lo==hi:hi=lo+1
        ch=150;cw=w/len(bars);scale=lambda v:y+35+ch-(v-lo)/(hi-lo)*ch
        line(p,x,scale(0),x+w,scale(0),'line',width=1)
        for i,(label,a,b) in enumerate(bars):
            xx=x+i*cw;p.rect(xx+8,min(scale(a),scale(b)),cw-16,max(1,abs(scale(a)-scale(b))),'accent' if i in (0,len(bars)-1) else 'muted',3)
            if 0<i<len(bars)-1:line(p,xx-cw+8+cw-16,scale(a),xx+8,scale(a),'line','3 3',1)
            v=b if i in (0,len(bars)-1) else b-a
            p.text(xx+4,y,('+' if 0<i<len(bars)-1 and v>0 else '')+fmt(v),16,cw-8,lines=1)
            p.text(xx+4,y+ch+52,label,13,cw-8,lines=3)
        p.text(x,y+ch+120,c['unit']+' · start + changes = end',13,w,'muted',2)
