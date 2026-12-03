// Exercise the shipped detail interaction without browser or npm dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname,'../skills/bento-report/assets/interactive/viewer.js'),'utf8');
function setup(reduced=false, staticMode=false) {
  const animations=[], windowEvents={}, controls={};
  let focused=null;
  function element() {
    return {events:{},hidden:false,style:{setProperty(){},getPropertyValue(){return '#111111'}},attrs:{},
      classList:{add(){},remove(){},toggle(){}},
      addEventListener(name,fn){this.events[name]=fn},
      setAttribute(name,value){this.attrs[name]=value},
      focus(){focused=this},getBoundingClientRect(){return {left:10,top:20,width:300,height:200}},
      animate(frames,options){const animation={frames,options,finished:Promise.resolve(),cancel(){},finish(){}};animations.push(animation);return animation}};
  }
  const copy=element(), content=element();
  Object.assign(content,{clientHeight:200,scrollHeight:600,scrollTop:0,scrollLeft:0,
    querySelector:s=>s==='h2'?{id:'heading'}:copy,
    replaceChildren(){},scrollBy(options){this.lastScroll=options;this.scrollTop=Math.min(this.scrollHeight-this.clientHeight,this.scrollTop+options.top);this.events.scroll();}});
  const close=element(),more=element(),end=element(),modal=element();
  Object.assign(modal,{open:false,querySelector:s=>({'.detail-layout':content,'.close-detail':close,'.more-details':more,'.details-end':end}[s]),showModal(){this.open=true},close(){this.open=false}});
  const buttons=[element(),element()];buttons.forEach((b,i)=>b.dataset={detail:'tile-'+i});
  const preference={matches:reduced,addEventListener:(name,fn)=>controls.preference=fn};
  const body={style:{overflow:'auto'},dataset:{motion:staticMode?'off':'subtle'}};
  const document={body,querySelector:()=>modal,querySelectorAll:()=>buttons,getElementById:()=>({content:{cloneNode:()=>({})},dataset:{wide:'false'}})};
  Object.defineProperty(document,'activeElement',{get:()=>focused});
  vm.runInNewContext(source,{document,matchMedia:()=>preference,requestAnimationFrame:fn=>fn(),window:{addEventListener:(name,fn)=>windowEvents[name]=fn}});
  return {modal,content,close,more,end,buttons,body,animations,preference,controls,windowEvents,focused:()=>focused};
}
(async()=>{
  const s=setup();s.content.scrollTop=230;s.content.scrollLeft=10;s.buttons[0].events.click();
  assert.equal(s.content.scrollTop,0);assert.equal(s.content.scrollLeft,0);
  assert.equal(s.modal.open,true);assert.equal(s.body.style.overflow,'hidden');assert.equal(s.focused(),s.close);
  assert.equal(s.more.hidden,false);assert.equal(s.end.hidden,true);assert.equal(s.animations.length,2);
  s.more.events.click();assert.equal(s.content.scrollTop,150);assert.equal(s.content.lastScroll.behavior,'smooth');
  s.more.focus();s.content.scrollTop=400;s.content.events.scroll();assert.equal(s.focused(),s.close);assert.equal(s.more.hidden,true);assert.equal(s.end.hidden,false);
  await s.close.events.click();assert.equal(s.modal.open,false);assert.equal(s.body.style.overflow,'auto');assert.equal(s.focused(),s.buttons[0]);
  s.buttons[1].events.click();assert.equal(s.content.scrollTop,0);assert.equal(s.more.hidden,false);
  const count=s.animations.length;s.buttons[0].events.click();assert.equal(s.animations.length,count); // No duplicate open.
  await s.close.events.click();
  for(const options of [[true,false],[false,true]]) {
    const r=setup(...options);r.buttons[0].events.click();assert.equal(r.animations.length,0);
    r.more.events.click();assert.equal(r.content.lastScroll.behavior,'instant');
    await r.close.events.click();assert.equal(r.animations.length,0);assert.equal(r.modal.open,false);
  }
  const resized=setup();resized.buttons[0].events.click();
  resized.buttons[0].getBoundingClientRect=()=>({left:0,top:0,width:0,height:0});
  resized.buttons[1].dataset.detail=resized.buttons[0].dataset.detail;
  await resized.close.events.click();assert.equal(resized.focused(),resized.buttons[1]);
  const short=setup();short.content.scrollHeight=100;short.buttons[0].events.click();assert.equal(short.more.hidden,true);
  console.log('Detail viewer checks passed: scroll reset, overflow cues, focus restoration, repeated opens, reduced and static motion.');
})().catch(error=>{console.error(error);process.exitCode=1});
