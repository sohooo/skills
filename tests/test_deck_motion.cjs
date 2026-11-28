// Deterministic clock exercises the shipped runtime without browser dependencies.
const {readFileSync} = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const source = readFileSync(path.join(__dirname, '../skills/reveal-deck/assets/starter/deck.js'), 'utf8');
async function setup(search = '', reduced = false, through) {
  const slide = {}, other = {}, hooks = {}, listeners = {};
  const motion = {matches: reduced, addEventListener: (_, fn) => listeners.motion = fn};
  const count = {dataset:{countTo:'128'}, setAttribute(){}, closest:()=>slide, replaceChildren(node){this.child=node}};
  const events = ['2024-01-01','2024-02-29','2024-12-31'].map(date => ({dataset:{eventDate:date},classList:{toggle(_,v){this.pending=v}},setAttribute(){}}));
  const bar = {style:{}}, current = {};
  const timeline = {dataset:{yearTimeline:'2024',yearDuration:'1000'},closest:()=>slide,querySelectorAll:()=>events,querySelector:s=>s === '.year-bar-fill' ? bar : current};
  if (through !== undefined) timeline.dataset.yearThrough = String(through);
  let callback, currentSlide=slide, overview=false;
  const document = {addEventListener:(name,fn)=>listeners[name]=fn,hidden:false,querySelectorAll:s=>s==='[data-count-to]'?[count]:[timeline],createElement:()=>({setAttribute(){}}),fonts:{load:()=>Promise.resolve()},documentElement:{dataset:{}}};
  class Reveal { on(name,fn){hooks[name]=fn} initialize(){return Promise.resolve()} getCurrentSlide(){return currentSlide} isOverview(){return overview} isPaused(){return false} configure(){} }
  const window = {matchMedia:()=>motion,DECK_CONFIG:{},addEventListener:(name,fn)=>listeners[name]=fn};
  vm.runInNewContext(source,{window,document,Reveal,RevealNotes:{},location:{protocol:'file:',search},console,Intl,Date,requestAnimationFrame:fn=>(callback=fn,1),cancelAnimationFrame:()=>callback=null});
  await Promise.resolve(); await Promise.resolve();
  return {count,events,bar,current,document,hooks,listeners,motion,tick:n=>{const fn=callback;callback=null;if(fn)fn(n)},leave:()=>{currentSlide=other;hooks.slidechanged()},enter:()=>{currentSlide=slide;hooks.slidechanged()},overview:value=>overview=value};
}
(async()=>{
  const s=await setup(); s.hooks.ready();s.tick(0);
  assert.equal(s.count.child.textContent,'0');assert.equal(s.current.textContent,'1.1.');assert.equal(s.events[0].classList.pending,false);
  s.tick(160);assert.equal(s.events[1].classList.pending,true);
  s.tick(162);assert.equal(s.current.textContent,'29.2.');assert.equal(s.events[1].classList.pending,false);
  s.tick(900);assert.equal(s.count.child.textContent,'128');assert.equal(s.events[2].classList.pending,true);
  s.tick(1000);assert.equal(s.current.textContent,'31.12.');assert.equal(s.events[2].classList.pending,false);assert.equal(s.bar.style.transform,'scaleX(1)');
  s.leave();s.enter();s.tick(2000);assert.equal(s.count.child.textContent,'0');
  s.document.hidden=true;s.tick(2200);s.document.hidden=false;s.tick(9000);assert.equal(s.current.textContent,'1.1.');
  s.overview(true);s.tick(9200);s.overview(false);s.tick(20000);assert.equal(s.current.textContent,'1.1.');
  s.listeners.beforeprint();assert.equal(s.count.child.textContent,'128');assert.equal(s.current.textContent,'31.12.');
  for (const args of [['?print-pdf',false],['',true]]) {
    const staticDeck=await setup(...args);staticDeck.hooks.ready();assert.equal(staticDeck.count.child.textContent,'128');assert.equal(staticDeck.events[2].classList.pending,false);
  }
  const feb = await setup('', false, 2);feb.hooks.ready();feb.tick(0);
  assert.equal(feb.current.textContent,'31.1.');assert.equal(feb.events[0].classList.pending,false);
  feb.tick(999);assert.equal(feb.events[1].classList.pending,true);
  feb.tick(1000);assert.equal(feb.current.textContent,'29.2.');assert.equal(feb.events[1].classList.pending,false);assert.equal(feb.events[2].classList.pending,true);
  const december=await setup('',false,12);december.hooks.ready();december.tick(0);december.tick(1000);
  assert.equal(december.current.textContent,'31.12.');assert.equal(december.events[2].classList.pending,false);
  const staticFeb=await setup('',true,2);staticFeb.hooks.ready();assert.equal(staticFeb.current.textContent,'29.2.');assert.equal(staticFeb.events[2].classList.pending,true);
  console.log('Motion checks passed: fixed duration, leap-day scheduling, replay, pause, print, reduced motion.');
})().catch(error=>{console.error(error);process.exitCode=1});
