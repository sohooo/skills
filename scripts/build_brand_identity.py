#!/usr/bin/env python3
"""Build self-contained brand sheets from the maintained theme tokens."""
import argparse
import base64
from html import escape
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BENTO=ROOT/'skills/bento-report'
DECK=ROOT/'skills/reveal-deck'
VOICES={
 'folio':('Clarity, with character.','Warm editorial structure. Asymmetric headlines, quiet rules and evidence with room to breathe.','Geist','Leadership narratives · Research · Product strategy'),
 'blueprint':('Make the system visible.','Precise technical structure. Navy surfaces, cyan annotation and deliberate overview-to-detail motion.','JetBrains Mono','Engineering · Architecture · Infrastructure'),
 'signal':('One idea. Full attention.','Radical contrast, coding typography and isolated geometry. Keep factual surfaces quiet.','JetBrains Mono','Technology keynotes · Technical reporting'),
 'orchard':('Progress, made vivid.','Expressive tiles, bright gradients and soft geometry. Color establishes hierarchy; words explain status.','Geist','Product updates · Feature launches · Monthly reports')}


def tokens(t):return ';'.join('--'+k+':'+str(t[k]) for k in ['background','surface','ink','muted','line','accent','good','warning','bad'])


def build(name):
 t=json.loads((BENTO/f'assets/themes/{name}.json').read_text());headline,voice,font,uses=VOICES[name]
 lead={**t,**t.get('tiles',{}).get('summary',t.get('tiles',{}).get('hero',{}))}
 grad=lead.get('gradient');lead_bg='linear-gradient(135deg,'+','.join(grad)+')' if grad else lead['surface']
 fonts=''
 for family,path in [('Geist','geist/Geist-Regular.woff2'),('JetBrains Mono','jetbrains-mono/JetBrainsMono-Regular.woff2')]:
  data=base64.b64encode((BENTO/'assets/fonts'/path).read_bytes()).decode()
  fonts+=f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:400}}"
 deck=json.loads((DECK/f'assets/themes/{name}/theme.json').read_text()) if name!='orchard' else None
 mode='Deck + report' if deck else 'Report identity'
 signal_note='Signal decks use blue accents (#2463eb / #759bff); Signal reports deliberately remain monochrome.' if name=='signal' else 'Matching palette across keynote and report; composition changes with the format.' if deck else 'Orchard is a report theme. There is no Orchard deck theme.'
 def tile_style(kind):
  tile={**t,**t.get('tiles',{}).get(kind,{})};style=tokens(tile)
  if tile.get('gradient'):style+=';background:linear-gradient(135deg,'+','.join(tile['gradient'])+')'
  return style
 swatches=''.join(f'<div class="swatch"><span style="background:{t[k]}"></span><b>{k.title()}</b><code>{t[k]}</code></div>' for k in ['background','surface','ink','accent','muted','line'])
 licenses='\n\n'.join((BENTO/'assets/fonts'/p).read_text() for p in ['geist/LICENSE.txt','jetbrains-mono/OFL.txt'])
 return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name.title()} — Brand identity</title>
<style>{fonts}
*{{box-sizing:border-box}}body{{margin:0;background:var(--background);color:var(--ink);font-family:'{font}',sans-serif}}main{{max-width:1280px;margin:auto;padding:48px}}header{{display:grid;grid-template-columns:1.5fr 1fr;gap:48px;align-items:end;margin:12px 0 40px}}h1,h2,h3,p{{margin:0;font-weight:400}}h1{{font-size:112px;line-height:1;letter-spacing:-.07em;margin:28px 0 18px}}h2{{font-size:44px;line-height:1.08;letter-spacing:-.045em}}h3{{font-size:24px;line-height:1.2;letter-spacing:-.03em}}p{{font-size:16px;line-height:1.6}}.kicker,code,.meta,.badge{{font-family:'JetBrains Mono',monospace}}.kicker{{font-size:12px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted)}}.intro{{color:var(--muted);max-width:520px}}.badge{{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:8px 12px;font-size:11px;margin-bottom:20px}}.grid{{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:16px}}.tile{{padding:30px;background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:{t['radius']}px;min-width:0}}.span4{{grid-column:span 4}}.span6{{grid-column:span 6}}.span8{{grid-column:span 8}}.span12{{grid-column:span 12}}.tile>.kicker{{margin-bottom:24px}}.hero{{background:{lead_bg};color:{lead['ink']};position:relative;overflow:hidden;min-height:290px}}.hero .kicker,.hero p{{color:{lead['muted']}}}.hero h2{{max-width:430px;font-size:56px}}.hero p{{max-width:400px;margin-top:25px}}.mark{{position:absolute;width:115px;height:115px;right:30px;bottom:30px;border:1px solid {lead['line']};background:{lead['accent']};opacity:.7;border-radius:{'50%' if name in ('folio','orchard') else '3px'};transform:rotate({'-8deg' if name=='orchard' else '0deg'})}}.type-sample{{font-size:76px;line-height:1.1;letter-spacing:-.05em}}.type-notes{{margin-top:24px;color:var(--muted);font-size:13px}}.palette{{display:grid;grid-template-columns:repeat(6,1fr);gap:16px}}.swatch span{{display:block;height:58px;border:1px solid var(--line);border-radius:6px}}.swatch b,.swatch code{{display:block;font-size:12px;margin-top:10px;font-weight:400}}.swatch code{{color:var(--muted)}}.big{{font-size:76px;letter-spacing:-.07em;line-height:1.1;color:var(--accent);margin:12px 0}}.meta{{font-size:12px;line-height:1.6;color:var(--muted)}}svg{{display:block;width:100%;height:auto}}.metric-line{{margin-top:20px}}.tasks{{list-style:none;padding:0;margin:20px 0 0}}.tasks li{{border-top:1px solid var(--line);padding:13px 0;display:flex;gap:14px;align-items:center;font-size:14px}}.status{{font:11px 'JetBrains Mono';border:1px solid var(--line);padding:5px 8px;white-space:nowrap}}.done{{color:var(--good)}}.active{{color:var(--accent)}}.blocked{{color:var(--bad)}}table{{border-collapse:collapse;width:100%;font-size:13px;margin-top:20px}}th,td{{text-align:left;border-bottom:1px solid var(--line);padding:12px 0;font-weight:400}}th{{color:var(--muted)}}pre{{font:14px/1.9 'JetBrains Mono';margin:24px 0 0;white-space:pre-wrap;overflow-wrap:anywhere}}.code-key{{color:var(--accent)}}.rule{{height:1px;background:var(--line);margin:20px 0}}.bar{{height:8px;background:var(--line);margin-top:22px;border-radius:4px;overflow:hidden}}.bar span{{display:block;height:100%;width:72%;background:var(--accent)}}button,summary{{font:13px 'JetBrains Mono';color:var(--ink);border:1px solid var(--line);background:transparent;border-radius:99px;padding:12px 18px;cursor:pointer}}button:focus-visible,summary:focus-visible{{outline:2px solid var(--accent);outline-offset:4px}}button{{margin-top:20px}}summary{{list-style:none;display:flex;justify-content:space-between;margin-top:24px}}summary::after{{content:'↗'}}details[open] summary::after{{content:'−'}}details p{{margin-top:20px;color:var(--muted)}}.motion-value{{font:56px 'JetBrains Mono';color:var(--accent);margin-top:16px}}.motion-track{{height:3px;background:var(--line);margin-top:20px}}.motion-track span{{display:block;height:100%;width:100%;background:var(--accent)}}.motion-states{{display:flex;justify-content:space-between;font:12px 'JetBrains Mono';margin-top:14px}}footer{{padding:28px 0;color:var(--muted);font-size:12px}}.license{{font:11px/1.5 'JetBrains Mono';white-space:pre-wrap;max-height:220px;overflow:auto}}.brand-note{{margin-top:16px;font-size:13px;color:var(--muted)}}
{'header{border-top:1px solid var(--line);padding-top:24px}.hero{background-image:linear-gradient(#72e0ef0a 1px,transparent 1px),linear-gradient(90deg,#72e0ef0a 1px,transparent 1px);background-size:28px 28px}' if name=='blueprint' else ''}
{'header h1{margin-left:80px}.hero h2{font-size:62px}' if name=='folio' else ''}
@media(max-width:800px){{main{{padding:24px}}header{{grid-template-columns:1fr;gap:24px}}h1{{font-size:76px;margin-left:0!important}}.span4,.span6,.span8{{grid-column:span 12}}.palette{{grid-template-columns:repeat(3,1fr)}}.hero h2{{font-size:44px;max-width:75%}}.mark{{display:none}}.hero{{min-height:290px}}}}@media print{{main{{padding:0}}.tile{{break-inside:avoid}}button,.licenses{{display:none}}body{{print-color-adjust:exact;-webkit-print-color-adjust:exact}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
</style><body style="{tokens(t)}"><main>
<header><div><p class="kicker">Brand identity / {name.title()}</p><h1>{name.title()}<span style="color:var(--accent)">.</span></h1><p class="intro">{voice}</p></div><div><span class="badge">{mode}</span><p>{uses}</p><p class="brand-note">{signal_note}</p></div></header>
<div class="grid">
<section class="tile hero span8"><p class="kicker">01 / Voice &amp; hierarchy</p><h2>{headline}</h2><p>One dominant idea. Evidence underneath.<br>Give the next step a clear owner.</p><span class="mark" aria-hidden="true"></span></section>
<section class="tile span4"><p class="kicker">02 / Typography</p><div class="type-sample">Aa 09</div><p class="type-notes">{font}<br>Regular weight · Deliberate scale<br>JetBrains Mono for code and labels</p><div class="rule"></div><p class="meta">Headline / evidence / annotation</p></section>
<section class="tile span12"><p class="kicker">03 / Base palette</p><div class="palette">{swatches}</div></section>
<section class="tile span4" style="{tile_style('metric')}"><p class="kicker">04 / Headline metric</p><h3>Adoption is building.</h3><div class="big">84%</div><p>21 of 25 pilot teams</p><p class="meta">+4 pp vs previous period</p><svg class="metric-line" viewBox="0 0 300 52" role="img" aria-label="Illustrative upward trend"><path d="M2 46 L65 36 L124 39 L180 20 L240 23 L298 4" fill="none" stroke="var(--accent)" stroke-width="3"/></svg></section>
<section class="tile span8" style="{tile_style('timeline')}"><p class="kicker">05 / Connected timeline</p><h3>Show where the work belongs.</h3><svg viewBox="0 0 650 170" role="img" aria-label="January foundation, June launch, November expansion"><defs><linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="0" y1="60" x2="620" y2="60"><stop stop-color="var(--accent)" stop-opacity="0"/><stop offset=".3" stop-color="var(--accent)"/></linearGradient></defs><path d="M0 60H620" stroke="url(#fade)" stroke-width="3"/><path d="M615 52l12 8-12 8" fill="none" stroke="var(--accent)" stroke-width="3"/>{''.join(f'<circle cx="{x}" cy="60" r="7" fill="var(--surface)" stroke="var(--accent)" stroke-width="3"/><text x="{x}" y="30" fill="var(--muted)" font-size="13">{date}</text><text x="{x}" y="105" fill="var(--ink)" font-size="18">{label}</text>' for x,date,label in [(60,'JAN','Foundation'),(270,'JUN','Launch'),(480,'NOV','Expansion')])}</svg><p class="meta">Fading tail · Forward arrow · Explicit dates<br>Spacing is illustrative; dated roadmaps use a calendar scale.</p></section>
<section class="tile span4" style="{tile_style('tasks')}"><p class="kicker">06 / Tasks &amp; status</p><h3>Words carry the state.</h3><ul class="tasks"><li><span class="status done">Done</span> Shared review</li><li><span class="status active">Active</span> Pilot rollout</li><li><span class="status blocked">Blocked</span> Retention decision</li></ul></section>
<section class="tile span4" style="{tile_style('table')}"><p class="kicker">07 / Compact evidence</p><h3>Keep comparisons honest.</h3><table><thead><tr><th>Measure</th><th>Before</th><th>Now</th></tr></thead><tbody><tr><td>Review days</td><td>10</td><td>6</td></tr><tr><td>Active teams</td><td>20 / 25</td><td>21 / 25</td></tr></tbody></table><p class="meta" style="margin-top:18px">Same cohort · Same definition</p></section>
<section class="tile span4" style="{tile_style('feature')}"><p class="kicker">08 / Code &amp; progress</p><h3>Precision, without noise.</h3><pre><span class="code-key">const</span> report = {{
  theme: "{name}",
  role: "evidence"
}};</pre><div class="bar" role="img" aria-label="18 of 25 tasks complete"><span></span></div><p class="meta" style="margin-top:10px">18 / 25 tasks complete · 72%</p></section>
<section class="tile span6"><p class="kicker">09 / Motion vocabulary</p><h3>Focus. Transform. Resolve.</h3><div class="motion-value" id="counter">84%</div><div class="motion-track"><span id="progress"></span></div><div class="motion-states"><span>01 / Context</span><span>02 / Evidence</span><span>03 / Decision</span></div><button id="replay" type="button">Replay specimen</button><p class="meta" style="margin-top:16px">900 ms count-up · 1.2 s scene reveal<br>{'Deck motion only; report facts remain static.' if deck else 'Interaction specimen only; report facts remain static.'}</p></section>
<section class="tile span6"><p class="kicker">10 / Detail &amp; action</p><h3>More evidence, one step away.</h3><details><summary>View supporting context</summary><p>Keep the conclusion and material caveats visible. Expand to show cohort breakdowns, dependencies or the evidence behind a decision.</p></details><div class="rule"></div><p>Approve the next step.</p><p class="meta">Owner: Platform · Due: 05 December</p></section>
</div><footer>Illustrative specimen data · Fonts embedded for offline use · Generated from versioned theme tokens.<details class="licenses"><summary>Font licenses</summary><pre class="license">{escape(licenses)}</pre></details></footer>
</main><script>
const button=document.getElementById('replay'), counter=document.getElementById('counter'),bar=document.getElementById('progress');let run=0;
button.addEventListener('click',()=>{{const id=++run;if(matchMedia('(prefers-reduced-motion: reduce)').matches){{counter.textContent='84%';bar.style.width='100%';return;}}const start=performance.now();function tick(now){{if(id!==run)return;const elapsed=now-start;counter.textContent=Math.round(84*Math.min(1,elapsed/900))+'%';bar.style.width=(100*Math.min(1,elapsed/1200))+'%';if(elapsed<1200)requestAnimationFrame(tick);}}requestAnimationFrame(tick);}});
</script></body></html>'''

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
 for name in VOICES:
  content=build(name)
  folder=BENTO/'assets/brand'
  if args.check:
   if (folder/f'{name}.html').read_text()!=content:raise SystemExit('Stale brand sheet: '+name)
  else:folder.mkdir(exist_ok=True);(folder/f'{name}.html').write_text(content)
  if name!='orchard':
   folder=DECK/'assets/brand'
   if args.check:
    if (folder/f'{name}.html').read_text()!=content:raise SystemExit('Stale deck brand sheet: '+name)
   else:folder.mkdir(exist_ok=True);(folder/f'{name}.html').write_text(content)
 print('Brand sheets match theme sources.' if args.check else 'Built four standalone brand identities; matching deck copies refreshed.')
