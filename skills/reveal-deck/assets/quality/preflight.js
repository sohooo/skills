/* Local browser measurement. Never modifies the source artifact on disk. */
'use strict';
const frame=document.querySelector('iframe'), run=document.querySelector('#run'), results=document.querySelector('#results');
let assessment=null;
const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function inspect(doc,state){
  const issues=[], win=doc.defaultView, slide=doc.querySelector('.slides>section.present');
  const scope=slide||doc.documentElement;
  const add=(severity,code,node,message,remedy)=>issues.push({severity,code,state,element:node.id||node.tagName,text:(node.textContent||'').trim().slice(0,120),message,remedy});
  const visible=node=>{const r=node.getBoundingClientRect(),s=win.getComputedStyle(node);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'&&Number(s.opacity)>0&&!node.closest('aside.notes,template,.detail-record');};
  const texts=Array.from(scope.querySelectorAll('text[data-box],h1,h2,h3,p,pre')).filter(visible);
  for(const node of texts){
    const rect=node.getBoundingClientRect(), style=win.getComputedStyle(node);
    if(node.matches('text[data-box]')){
      const [x,y,w,h]=node.dataset.box.split(' ').map(Number), box=node.getBBox();
      if(box.x<x-3||box.x+box.width>x+w+3||box.y+box.height>y+h+3)
        add('error','text-overflow',node,'Rendered glyphs exceed the planned text box.','Widen or increase this tile, edit copy without losing facts, or split the content.');
    }
    if(slide){
      const bounds=slide.getBoundingClientRect();
      if(rect.left<bounds.left-3||rect.right>bounds.right+3||rect.top<bounds.top-3||rect.bottom>bounds.bottom+3)
        add('error','slide-overflow',node,'Text extends beyond the slide canvas.','Move the element inside the canvas or split the slide.');
    }
    let scale=1;
    if(node instanceof win.SVGElement){const matrix=node.getScreenCTM();if(matrix)scale=Math.hypot(matrix.a,matrix.b);}
    else if(node.offsetWidth)scale=rect.width/node.offsetWidth;
    if(parseFloat(style.fontSize)*scale<12)
      add('warning','reading-size',node,'Text renders below 12 CSS pixels at this viewport.','Review at the delivery size; enlarge essential labels or use the reading view.');
    if(node.scrollWidth>node.clientWidth+3&&node.clientWidth&&style.overflowX==='hidden')
      add('error','clipped-text',node,'Text is clipped by an overflow rule.','Remove clipping and make space for the content.');
  }
  for(let i=0;i<texts.length;i++)for(let j=i+1;j<texts.length;j++){
    const a=texts[i],b=texts[j];if(a.contains(b)||b.contains(a))continue;
    const x=a.getBoundingClientRect(),y=b.getBoundingClientRect();
    if(Math.min(x.right,y.right)-Math.max(x.left,y.left)>4&&Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>4)
      add('warning','text-overlap',a,'Text intersects another text block: '+b.textContent.trim().slice(0,60),'Inspect whether the overlap is intentional; separate the blocks if not.');
  }
  if(!slide&&doc.documentElement.scrollWidth>win.innerWidth+3)
    add('warning','page-overflow',scope,'The page is wider than the viewport.','Use a responsive reading view or inspect intentional scroll regions.');
  const external=win.performance.getEntriesByType('resource').filter(r=>/^https?:/.test(r.name)&&new URL(r.name).origin!==location.origin);
  for(const item of external)issues.push({severity:'error',code:'external-resource',state,message:item.name,remedy:'Vendor this resource and use a relative local reference.'});
  return issues;
}
run.addEventListener('click',async()=>{
  run.disabled=true;results.textContent='Measuring fonts and layout…';
  try{
    const doc=frame.contentDocument;if(!doc)throw Error('Serve the review folder on localhost so the frame is readable.');
    await doc.fonts.ready;
    const reveal=frame.contentWindow.deck||frame.contentWindow.Reveal, findings=[],states=[];
    const isDeck=Boolean(doc.querySelector('.reveal'));
    if(isDeck){
      if(!reveal||typeof reveal.isReady!=='function'||typeof reveal.slide!=='function')throw Error('Deck API is unavailable; no slides were checked.');
      for(let attempt=0;attempt<50&&!reveal.isReady();attempt++)await pause(100);
      if(!reveal.isReady())throw Error('Deck did not initialize; no slides were checked.');
      const original=reveal.getIndices();
      const slides=Array.from(doc.querySelectorAll('.slides>section'));
      for(let h=0;h<slides.length;h++){
        const vertical=slides[h].querySelectorAll(':scope>section');
        for(let v=0;v<Math.max(1,vertical.length);v++){
          reveal.slide(h,v,-1);await pause(1100);
          const state=`slide ${h+1}.${v+1}`;states.push(state);findings.push(...inspect(doc,state));
          const fragments=doc.querySelectorAll('.present .fragment').length;
          for(let f=0;f<fragments;f++){reveal.nextFragment();await pause(300);findings.push(...inspect(doc,state+` reveal ${f+1}`));}
        }
      }
      reveal.slide(original.h,original.v,original.f);
    }else{await pause(100);states.push('report');findings.push(...inspect(doc,'report'));}
    assessment={schema_version:1,artifact_sha256:window.REVIEW_INPUT.sha256,viewport:{width:frame.clientWidth,height:frame.clientHeight},checked_at:new Date().toISOString(),states,findings,
      status:findings.some(f=>f.severity==='error')?'issues':findings.length?'review-needed':'measured-pass',
      limitations:['Geometry checks do not assess factual accuracy, art direction or visual contrast.','Timed timelines may require manual review of later animation states.','Loaded-resource checks are not a network-disabled test.','Print, reduced-motion and assistive technology require separate checks.']};
    results.textContent=JSON.stringify(assessment,null,2);document.querySelector('#download').disabled=false;
  }catch(error){results.textContent='Preflight could not run: '+error.message;}
  finally{run.disabled=false;}
});
document.querySelector('#download').addEventListener('click',()=>{
  if(!assessment)return;const url=URL.createObjectURL(new Blob([JSON.stringify(assessment,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='preflight.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
