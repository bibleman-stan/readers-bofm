// Stan's path, timed: front page grid -> Alma -> chapter 32 -> verse 1. node perf-path.mjs <site folder or url> <width> <cpu slowdown> [warm]
// Prints the time from the verse click to the verse standing still, every long task (>50 ms) in that window, and the
// functions with the most self time in a CPU profile of it.
import {spawn} from 'node:child_process'; import {mkdtempSync,rmSync,readFileSync,existsSync,statSync,writeFileSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {tmpdir} from 'node:os'
const [src,Wa,Ca,warm]=process.argv.slice(2); const W=+Wa, CPU=+(Ca||1); const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}
let B=src
let srv=null
if(!/^https?:/.test(src)){srv=http.createServer((q,r)=>{let f=join(src,decodeURIComponent(new URL(q.url,'http://x').pathname));try{if(statSync(f).isDirectory())f=join(f,'index.html');r.writeHead(200,{'Content-Type':T[extname(f)]||'text/plain'});r.end(readFileSync(f))}catch{r.writeHead(404);r.end()}});await new Promise(r=>srv.listen(0,'127.0.0.1',r));B=`http://127.0.0.1:${srv.address().port}/`}
const dir=mkdtempSync(join(tmpdir(),'perf-'))
const ch=spawn(process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--no-first-run','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const until=async(f,n)=>{for(let i=0;i<600;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+n)}
let code=0
try{
 const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0],'port')
 const t=await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(); const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r)
 let id=0; const w={}, trace=[]; let traced=null; ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result||d.error||{});delete w[d.id]}else if(d.method==='Tracing.dataCollected')trace.push(...d.params.value);else if(d.method==='Tracing.tracingComplete'&&traced)traced()}
 const cmd=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))})
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 await cmd('Page.enable'); await cmd('Runtime.enable')
 await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:W<600?860:900,deviceScaleFactor:1,mobile:W<600})
 await cmd('Page.addScriptToEvaluateOnNewDocument',{source:`window.__long=[];new PerformanceObserver(l=>{for(const e of l.getEntries())window.__long.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({type:'longtask',buffered:true})`})
 const open=async()=>{await cmd('Page.navigate',{url:B});await until(()=>ev(`document.readyState==='complete'&&!!document.querySelector('.topbar-icons')`),'front page');await zz(1500)}
 await open()
 if(warm){ // Alma read once before (the browser and the worker have it), then back to the front page
  await ev(`location.hash='#alma-1'`);await until(()=>ev(`!!document.querySelector('#book-alma .verse')`),'alma once');await zz(2000);await open()}
 if(CPU>1)await cmd('Emulation.setCPUThrottlingRate',{rate:CPU})
 const box=async sel=>JSON.parse(await ev(`(()=>{const e=${sel};if(!e)return null;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2})})()`)||'null')
 const click=async(sel,name)=>{const b=await until(()=>box(sel),name);for(const type of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type,x:b.x,y:b.y,button:'left',clickCount:1})}
 await click(`document.querySelector('#landing-books .landing-book[data-book=alma]')`,'Alma');await zz(400)
 await click(`[...document.querySelectorAll('#landing-expand-alma .picker-ch')].find(e=>e.textContent.trim()==='32')`,'chapter 32');await zz(500)
 await cmd('Profiler.enable');await cmd('Profiler.setSamplingInterval',{interval:200});await cmd('Profiler.start')
 await cmd('Tracing.start',{categories:'devtools.timeline,disabled-by-default-devtools.timeline',transferMode:'ReportEvents'})
 // in the page: when Alma's book enters the page, when the verse is first on screen, and each frame's gap
 await ev(`(()=>{window.__m={};const T=()=>performance.now();new MutationObserver((l,o)=>{if(document.getElementById('book-alma')){window.__m.book=T();o.disconnect()}}).observe(document.getElementById('book-content-container'),{childList:true});
  let prev=T();window.__m.gap=0;(function f(){const now=T();window.__m.gap=Math.max(window.__m.gap,now-prev);prev=now;const n=window.__m.seen?null:[...document.querySelectorAll('#book-alma .verse-num')].find(x=>x.textContent.trim()==='32:1');
  if(n){const r=n.getBoundingClientRect();if(r.top>=0&&r.bottom<=innerHeight)window.__m.seen=now}if(!window.__m.done)requestAnimationFrame(f)})()})()`)
 const t0=await ev('performance.now()')
 await click(`[...document.querySelectorAll('#verse-popover-grid .verse-popover-num')].find(e=>e.textContent.trim()==='1')`,'verse 1')
 // the verse standing still at its place and the jump over
 let last=null,same=0,tEnd=null
 await until(async()=>{const s=await ev(`(()=>{const n=[...document.querySelectorAll('#book-alma .verse-num')].find(x=>x.textContent.trim()==='32:1');if(!n)return null;return Math.round(n.closest('.verse').getBoundingClientRect().top)+'|'+!!window._pendingVerseScroll})()`);if(!s)return 0;if(s===last)same++;else{same=0;tEnd=await ev('performance.now()')}last=s;return same>=10&&s.endsWith('false')},'settled')
 const M=JSON.parse(await ev('window.__m.done=1,JSON.stringify(window.__m)'))
 const firstPaint=await ev(`(()=>{const n=[...document.querySelectorAll('#book-alma .verse-num')].find(x=>x.textContent.trim()==='32:1');return !!n})()`)
 const prof=(await cmd('Profiler.stop')).profile
 await new Promise(r=>{traced=r;cmd('Tracing.end')})
 // main thread of the page: top-level work by kind, in the window from the click to settled
 const main=trace.find(e=>e.name==='thread_name'&&e.args?.name==='CrRendererMain'&&trace.some(x=>x.pid===e.pid&&x.name==='ParseHTML'))||trace.find(e=>e.name==='thread_name'&&e.args?.name==='CrRendererMain')
 const kinds={}; let maxTask=0
 for(const e of trace){if(!main||e.pid!==main.pid||e.tid!==main.tid||e.ph!=='X'||!e.dur)continue
  if(e.name==='RunTask'){maxTask=Math.max(maxTask,e.dur);continue}
  if(['ParseHTML','Layout','UpdateLayoutTree','Paint','EvaluateScript','FunctionCall','TimerFire','EventDispatch','FireAnimationFrame','PrePaint','Layerize','HitTest','ScrollLayer','RecalculateStyles'].includes(e.name))kinds[e.name]=(kinds[e.name]||0)+e.dur}
 console.log('   main thread by kind (ms, nested kinds overlap): '+Object.entries(kinds).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+(v/1000).toFixed(0)).join(', ')+'; longest task '+(maxTask/1000).toFixed(0)+' ms')
 const long=(await ev('JSON.stringify(window.__long)')); const lt=JSON.parse(long).filter(([s])=>s>=t0)
 console.log(`${W}px cpu x${CPU} ${warm?'warm':'cold'}: book in page +${Math.round(M.book-t0)} ms, verse on screen +${Math.round(M.seen-t0)} ms, longest frame gap ${Math.round(M.gap)} ms; click to settled ${Math.round(tEnd-t0)} ms; verse at ${last.split('|')[0]} px; long tasks after the click: ${lt.map(([s,d])=>`+${s-Math.round(t0)}ms ${d}ms`).join(', ')||'none'}; total blocked ${lt.reduce((a,[,d])=>a+d,0)} ms`)
 // self time by function
 const self={}; const nodes=new Map(prof.nodes.map(n=>[n.id,n])); const dt=prof.timeDeltas;
 prof.samples.forEach((sid,i)=>{const n=nodes.get(sid);const f=n.callFrame;const k=(f.functionName||'(anon)')+' '+(f.url.split('/').pop()||'')+':'+(f.lineNumber+1);self[k]=(self[k]||0)+(dt[i]||0)})
 const top=Object.entries(self).filter(([k])=>!/^\(idle\)|^\(program\)/.test(k)).sort((a,b)=>b[1]-a[1]).slice(0,12)
 for(const [k,v] of top)console.log(`   ${(v/1000).toFixed(0).padStart(5)} ms  ${k}`)
 console.log(`   (program/GC: ${Object.entries(self).filter(([k])=>/^\(program\)|^\(garbage/.test(k)).map(([k,v])=>k.split(' ')[0]+' '+(v/1000).toFixed(0)+' ms').join(', ')})`)
}catch(e){code=1;console.log('STOPPED',e.message)}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));if(srv){srv.closeAllConnections();srv.close()}for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(code)}
