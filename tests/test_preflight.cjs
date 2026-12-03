// Verify deck enumeration and refusal to silently treat unready decks as reports.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(require('node:path').join(__dirname,'../tooling/quality/preflight.js'),'utf8');
async function run(ready){
 const handlers={},result={textContent:''},calls=[];
 const slide={querySelectorAll:()=>[],getBoundingClientRect:()=>({left:0,right:1280,top:0,bottom:720})};
 const win={performance:{getEntriesByType:()=>[]},deck:{isReady:()=>ready,getIndices:()=>({h:0,v:0,f:-1}),slide:(...args)=>calls.push(args),nextFragment(){}}};
 const doc={defaultView:win,fonts:{ready:Promise.resolve()},documentElement:{scrollWidth:1280},querySelector:s=>s==='.reveal'?{}:slide,querySelectorAll:s=>s==='.slides>section'?[slide,slide,slide]:[]};
 const frame={contentDocument:doc,contentWindow:win,clientWidth:1280,clientHeight:720};
 const controls={iframe:frame,'#results':result,'#run':{addEventListener:(event,fn)=>handlers.run=fn},'#download':{addEventListener(){}}};
 const context={document:{querySelector:s=>controls[s]},window:{REVIEW_INPUT:{sha256:'fixture'}},location:{origin:'http://localhost'},setTimeout:fn=>fn(),URL,Blob,console};
 win.innerWidth=1280;
 vm.runInNewContext(source,context);await handlers.run();return {result:result.textContent,calls};
}
(async()=>{
 const ready=await run(true),parsed=JSON.parse(ready.result);assert.equal(parsed.states.length,3);assert.equal(parsed.states[0],'slide 1.1');assert.equal(ready.calls.length,4);
 const unready=await run(false);assert.match(unready.result,/did not initialize/);assert.equal(unready.calls.length,0);
 console.log('Preflight checks passed: deck states enumerated; unready decks cannot receive a pass.');
})().catch(e=>{console.error(e);process.exitCode=1});
