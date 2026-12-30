// The same update with faults forced (a book cut short, a wrong book, a busy server, the connection lost): no saved book is
// lost and none is mixed with another release. node switch-fail.mjs <work> [old site folder, default site-v584]
// PLANT=never, never-missing-book or never-wrong-book (only switch_fail_planted.sh sets it): the new sw.js is served without
// its skipWaiting, so the new worker never takes over; with -book, a saved book is also taken out of every store, or replaced
// by an empty page, just before the books are opened while it waits. PLANT=stale-page: the changed Enos page is replaced
// in every store by the one before it just before going offline, so the store was not renewed. Each must make the run
// fail or stop (F95). Before every opening offline the browser's own cache is emptied, or it could answer for the store.
// F96: PLANT=cut-today: the page reloads itself while a command of "the site of today" waits, once: forgiven, the run
// passes; cut-today-twice: twice there, the second counts; cut-elsewhere: once in "after the takeover": it counts;
// cut-navigate: once there, by a load the page asks for that is not a reload: it counts. JUDGE_TEST=1: only judge()'s
// ten made-up cases, no browser.
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {createHash} from 'node:crypto'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
// F96: a cut command is forgiven only if it is a Runtime.evaluate of "the site of today" and its own tab's top frame
// asked to reload (Page.frameRequestedNavigation, reason "reload") at most 2 s before the cut; one at most in a run.
// After review of bb6601c (CodBM): an unrelated load, or a reload after the cut, forgave it
const judge=(cuts,loads,tops)=>{const forgiven=[],errors=[];for(const c of cuts){const by=forgiven.length?null:loads.find(n=>n.name===c.name&&n.frameId===tops[c.name]&&n.reason==='reload'&&c.at-n.at>=0&&c.at-n.at<=2000);if(c.method==='Runtime.evaluate'&&c.step==='the site of today'&&by)forgiven.push({c,by});else errors.push(c.e)}return {forgiven,errors}}
if(process.env.JUDGE_TEST){const cut=(o={})=>({at:10000,name:'a',step:'the site of today',method:'Runtime.evaluate',e:'cut',...o}),load=(o={})=>({at:9900,name:'a',frameId:'F',reason:'reload',...o}),tops={a:'F',b:'H'}
 const cases=[['a reload 0.1 s before: forgiven',[cut()],[load()],1],['an unrelated anchorClick 1.9 s after',[cut()],[load({at:11900,reason:'anchorClick'})],0],['a reload 1.9 s after the cut',[cut()],[load({at:11900})],0],['a reload 2.1 s before',[cut()],[load({at:7900})],0],['an anchorClick before',[cut()],[load({reason:'anchorClick'})],0],['a reload of the other tab',[cut()],[load({name:'b',frameId:'H'})],0],['a reload of a frame inside the page',[cut()],[load({frameId:'G'})],0],['another command, Page.navigate',[cut({method:'Page.navigate'})],[load()],0],['another step',[cut({step:'after the takeover'})],[load()],0],['two cuts, each after a reload: one forgiven',[cut(),cut({at:12000})],[load(),load({at:11900})],1]]
 let bad=0;for(const [t,c,l,want] of cases){const r=judge(c,l,tops),ok=r.forgiven.length===want&&r.errors.length===c.length-want;if(!ok)bad++;console.log((ok?'ok   ':'FAIL ')+t+' | forgiven '+r.forgiven.length+', errors '+r.errors.length)}
 console.log(bad?bad+' FAILED':'judge: all '+cases.length+' cases as they must');process.exit(bad?1:0)}
const S=process.argv[2], OLD=process.argv[3]||'site-v584', PLANT=process.env.PLANT||''; let root=join(S,OLD), down=false, undecided=false, step='start'; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}; let log=[], wrong={}
const T0=Date.now(),reqs=[];const srv=http.createServer((q,r)=>{reqs.push((Date.now()-T0)+'ms '+q.url+(wrong[decodeURIComponent(new URL(q.url,'http://x').pathname)]?' (fault armed)':''));if(down){q.socket.destroy();return}let p=decodeURIComponent(new URL(q.url,'http://x').pathname);let f=join(root,p);
 try{if(statSync(f).isDirectory()){if(!p.endsWith('/')){r.writeHead(301,{Location:p+'/'});r.end();return}f=join(f,'index.html')}let b=readFileSync(f);if(PLANT.startsWith('never')&&p==='/sw.js'&&root===join(S,'site-new')&&String(b).includes('self.skipWaiting();')){b=Buffer.from(String(b).replace('self.skipWaiting();',''));log.push('planted /sw.js')}const w=wrong[p];if(w&&w.n-->0){log.push('wrong '+p);if(w.k==='503'){r.writeHead(503);r.end('busy');return}b=w.k==='cut'?b.subarray(0,5000):readFileSync(join(S,'site-v584/books/alma.html'))}const e='"'+createHash('md5').update(b).digest('hex')+'"';log.push(q.url);
  const h={'Content-Type':T[extname(f)]||'text/plain','Cache-Control':'max-age=600',ETag:e};if(q.headers['if-none-match']===e){r.writeHead(304,h);r.end()}else{r.writeHead(200,h);r.end(b)}}catch{log.push('404 '+q.url);r.writeHead(404);r.end('no')}})
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const B=`http://127.0.0.1:${srv.address().port}/`
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const until=async(f,n='')=>{let e;for(let i=0;i<400;i++){try{const v=await f();if(v)return v}catch(x){e=x}await zz(50)}throw Error('timeout '+(n||f)+' '+(e||''))}
let fail=0; const ok=(c,t,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+t+(x!==''?' | '+String(x).replace(/\s+/g,' ').slice(0,150):''))}
const errors=[],navs=[],cuts=[],selfNavs=[],tops={},secs=()=>((Date.now()-T0)/1000).toFixed(1)+' s'
// F96: judge() above decides; the forgiven cut is printed with the reload beside it, any other is a script error
const judgeCuts=()=>{const r=judge(cuts.splice(0),selfNavs,tops);for(const f of r.forgiven)console.log('     forgiven (F96): '+f.c.e+'; the page asked to reload: '+f.by.what);errors.push(...r.errors)}
try{
 const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0]); const api=`http://127.0.0.1:${port}/json`
 // A command that fails is named with its tab, the step and the time, and every page load of both tabs is kept, so a
 // command cut off by a page that loads again can be read against what loaded (F96)
 const tab=async(u='about:blank',name='a')=>{const t=await (await fetch(`${api}/new?${encodeURIComponent(u)}`,{method:'PUT'})).json();const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={}
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){if(d.error){const e=`command ${w[d.id].m} of tab ${name}, step "${step}", at ${secs()}: ${d.error.message||JSON.stringify(d.error)}`;if(/navigated or closed/.test(d.error.message||''))cuts.push({at:Date.now(),name,step,method:w[d.id].m,e});else errors.push(e)}w[d.id].r(d.result||{});delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])
   else if(d.method==='Page.frameNavigated'&&!d.params.frame.parentId&&(tops[name]=d.params.frame.id))navs.push(`${secs()} ${name} ${d.params.frame.url.replace(B,'/')}`)
   else if(d.method==='Page.frameRequestedNavigation')selfNavs.push({at:Date.now(),name,frameId:d.params.frameId,reason:d.params.reason,what:`${secs()} ${name} ${d.params.reason} ${String(d.params.url).replace(B,'/')}`})}
  const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill(),step),30000);w[k]={r:v=>{clearTimeout(tm);r(v)},m:method};ws.send(JSON.stringify({id:k,method,params}))});await cmd('Runtime.enable');await cmd('Page.enable');tops[name]=(await cmd('Page.getFrameTree')).frameTree?.frame?.id
  const o={cmd,ev:async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value,
   go:async u=>{await cmd('Page.bringToFront');await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:B+u})},
   shot:async n=>writeFileSync(join(S,n),Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))};
  await cmd('Emulation.setDeviceMetricsOverride',{width:420,height:860,deviceScaleFactor:1,mobile:true});return o}
 const at=(b,r)=>`(()=>{const v=[...document.querySelectorAll('#book-${b} .verse')].find(v=>v.querySelector('.verse-num')&&v.querySelector('.verse-num').textContent.trim()==='${r}');if(!v)return null;const c=v.getBoundingClientRect();return JSON.stringify({pending:!!window._pendingVerseScroll,top:Math.round(c.top),h:Math.round(c.height),t:v.querySelector('.line-para').textContent})})()`
 const settled=async(t,b,r)=>{let last=null,same=0;return until(async()=>{const x=await t.ev(at(b,r));if(!x)return 0;const y=JSON.parse(x);if(y.h>0&&y.top===last)same++;else same=0;last=y.top;return same>=6&&!y.pending&&y},`${b} ${r}`)}
 const storesOf=async t=>{const o={},origin=B.slice(0,-1);const r=await t.cmd('CacheStorage.requestCacheNames',{securityOrigin:origin});for(const c of r.caches||[]){const e=await t.cmd('CacheStorage.requestEntries',{cacheId:c.cacheId,skipCount:0,pageSize:5000});o[c.cacheName]=(e.cacheDataEntries||[]).map(x=>x.requestURL.replace(origin,''))}return JSON.stringify(o)}
 const isNew=t=>t.ev(`document.readyState==='complete'&&typeof window.release==='function'`)

 step='the site of today';console.log('--- '+step);const a=await tab();await a.go('#alma-32-21')
 const cutBy=async(t,n,how='location.reload()')=>{for(let i=0;i<n;i++){await t.ev(`setTimeout(()=>${how},100);new Promise(r=>setTimeout(r,5000))`);await until(()=>t.ev(`document.readyState==='complete'&&!!window.bookMeta`),'the page after its own reload')}console.log('     planted: a command cut off by the page loading itself, '+n+' time(s), step "'+step+'", by '+how)}
 const o1=await settled(a,'alma','32:21'); await until(()=>a.ev(`!!navigator.serviceWorker.controller`),'old worker');await a.go('#alma-32-21');await settled(a,'alma','32:21')
 if(PLANT==='cut-today'||PLANT==='cut-today-twice'){await cutBy(a,PLANT==='cut-today'?1:2);await settled(a,'alma','32:21')}
 if(PLANT==='cut-navigate'){await cutBy(a,1,"location.href='/?f96#alma-32-21'");await settled(a,'alma','32:21')}
 await a.ev(`toggleAid();toggleLines();document.getElementById('versenum-toggle').click()`)
 const set=`JSON.stringify({modern:document.body.classList.contains('aid-active'),lines:document.body.classList.contains('show-lines'),num:!document.body.classList.contains('hide-verse-num')})`
 const before=await a.ev(set); await a.ev(`downloadAllForOffline();openSearch()`)
 const old=await until(async()=>{const s=JSON.parse(await storesOf(a));const k=Object.keys(s)[0];return s[k].filter(u=>/^\/(books|text)\//.test(u)).length===15&&s[k].some(u=>/search_index/.test(u))&&k},'all books saved');ok(1,'warmed: 15 books and search saved in',old)
 const oldJarom=JSON.parse(await storesOf(a))[old].find(u=>/^\/(books|text)\/jarom\.html/.test(u))
 const c=await tab(B+'#mosiah-18-8','c');await settled(c,'mosiah','18:8')

 step='the saving step fails once';console.log('--- '+step);wrong={'/index.html':{n:99,k:'503'}};root=join(S,'site-new');log=[];await c.cmd('Network.clearBrowserCache')
 await a.go('#alma-32-21');await until(()=>isNew(a),'new page');const x1=await settled(a,'alma','32:21');await until(()=>log.filter(x=>x==='wrong /index.html').length>=2,'the failed step');await zz(1500)
 const s1=JSON.parse(await storesOf(a));ok(old in s1,'the old store is still there',Object.keys(s1).join());ok(x1.top>=52&&x1.top<160,'the new page works meanwhile','top '+x1.top)
 wrong={};await a.go('#mosiah-18-8');const x2=await settled(a,'mosiah','18:8');ok(x2.top>=52&&x2.top<160,'the next opening works','top '+x2.top)
 // The wait after the switch is two steps (ClWiki, 2026-12-22). (2) From the new worker installed until it takes over:
 // the browser and the published worker decide it, so it is timed and not failed; meanwhile every saved book must still
 // open, offline, from the stores (the browser's own cache is emptied first, or it could answer for a book missing
 // from them), and at 60 s with no takeover the run is "not decided", never a pass. (1) From the takeover until the old
 // store is gone: our code, failed on the usual limit. Not a longer limit for our own step.
 const nv=await a.ev('THIS_RELEASE'),ids=JSON.parse(readFileSync(join(S,'site-new/data/search_index.json'))).bookIds
 // The watch sends nothing to the old worker while a new one waits (F90, F95): a message is an event for the old worker,
 // and Chrome lets a waiting worker take over only some 30 s after the old one's last event, so asking twice a second held
 // the takeover off past 60 s. It reads the registration alone: whether a worker waits, and whether the active worker is
 // still the one at the start. The version is asked only while none waits, once for each state seen. The 60 s count from
 // the first look.
 const who=`navigator.serviceWorker.getRegistration().then(r=>new Promise(res=>{if(!r||!r.active)return res(JSON.stringify({v:'none'}));const c=new MessageChannel();c.port1.onmessage=e=>res(JSON.stringify({v:e.data.version||'published'}));r.active.postMessage({type:'CHECK_CACHE'},[c.port2]);setTimeout(()=>res(JSON.stringify({v:'no answer'})),2000)}))`
 await a.ev(`navigator.serviceWorker.getRegistration().then(r=>{window._firstActive=r&&r.active;return 1})`)
 const look=`navigator.serviceWorker.getRegistration().then(r=>JSON.stringify({w:r&&r.waiting?r.waiting.state:null,changed:!!r&&!!r.active&&r.active!==window._firstActive,a:r&&r.active?r.active.state:null}))`
 // with PLANT=never-missing-book or never-wrong-book: Jarom taken out of every store, or replaced there by an empty page
 const plantBook=async()=>console.log('     planted: Jarom '+(PLANT==='never-missing-book'?'taken out of':'replaced by an empty page in')+' '+await a.ev(`(async()=>{let n=0;for(const name of await caches.keys()){const c=await caches.open(name);for(const k of await c.keys())if(/\\/(books|text)\\/jarom\\.html/.test(k.url)){n++;if(${PLANT==='never-missing-book'})await c.delete(k);else await c.put(k,new Response('<!DOCTYPE html><html><body></body></html>',{headers:{'Content-Type':'text/html; charset=utf-8'}}))}}return n+' entries'})()`))
 step='waiting for the takeover';const t2=Date.now();let took=null,waited=false,opened=null,booksAt=null
 const states=[];let seen='',asked='';while(Date.now()-t2<60000){const st=JSON.parse(await a.ev(look));const k=(st.changed?'new active ':'old active ')+st.a+(st.w?' / waiting '+st.w:'');if(k!==seen){seen=k;states.push(((Date.now()-t2)/1000).toFixed(1)+'s '+k)}
  if(st.w)waited=true
  if(!st.w&&k!==asked){asked=k;const v=JSON.parse(await a.ev(who)).v;if(v===nv){took=Date.now()-t2;break}states.push('active answers '+v)}
  if(st.w&&opened===null){down=true;await a.cmd('Network.clearBrowserCache');if(PLANT.startsWith('never')&&PLANT.endsWith('-book'))await plantBook();let n=0;for(const b of ids){await a.ev(`location.hash='#${b}-1-1'`);let x=null;try{x=await settled(a,b,'1:1')}catch{}if(x&&x.h>0&&x.t.length>0)n++}down=false;opened=n;booksAt=Date.now()-t2
   ok(n===ids.length,'while the new worker waits, every saved book opens offline',n+' of '+ids.length+', the last by '+(booksAt/1000).toFixed(1)+' s')}
  await zz(500)}
if(PLANT.startsWith('never'))console.log('     planted: the new sw.js served without its skipWaiting, '+log.filter(x=>x==='planted /sw.js').length+' times')
 console.log('     worker states: '+states.join(' -> '));if(took===null){undecided=true;throw Error('NOT DECIDED: the new worker did not take over within 60 s; rerun, this is not a pass')}
 console.log(`     the browser's step, installed to taking over: ${(took/1000).toFixed(1)} s (recorded, not judged)${waited?'':', no wait seen'}${booksAt!==null?', '+((took-booksAt)/1000).toFixed(1)+' s after the last book opened':''}`)
 step='after the takeover';if(PLANT==='cut-elsewhere')await cutBy(a,1);const gone=async()=>{const s=Object.keys(JSON.parse(await storesOf(a)));return s.length===1&&s[0]!==old}
 // F88: the old store can stay after the takeover, or come back: books an old worker saves after the move (a Download All
 // still running) make it again, and only the next visit with a connection brings them over (sw.js, keepEarlier). That is
 // allowed, not a stop. While it stays every saved book must open offline, and the next visit must remove it. PLANT=
 // old-stays makes it again by hand, once it went, with the old release's Jarom; old-stays-missing-book then opens Jarom
 // in the page and takes it out of every store, the old one left empty. Each book is opened offline in a fresh document,
 // so a book the page already holds counts only if a store has it (CodBM's review of 166bb3c).
 if(PLANT.startsWith('old-stays')){try{await until(gone,'old store gone after the takeover')}catch{}
  const b64=readFileSync(join(S,OLD,oldJarom.split('?')[0])).toString('base64')
  console.log('     planted: the old store made again with the old Jarom: '+await a.ev(`caches.open(${JSON.stringify(old)}).then(c=>c.put(${JSON.stringify(oldJarom)},new Response(Uint8Array.from(atob('${b64}'),x=>x.charCodeAt(0)),{headers:{'Content-Type':'text/html; charset=utf-8'}}))).then(()=>caches.keys()).then(k=>k.join())`))
  if(PLANT==='old-stays-missing-book'){await a.ev(`location.hash='#jarom-1-1'`);await settled(a,'jarom','1:1');console.log('     planted: Jarom opened in the page, then taken out of '+await a.ev(`(async()=>{let n=0;for(const name of await caches.keys()){const c=await caches.open(name);for(const k of await c.keys())if(/\\/(books|text)\\/jarom\\.html/.test(k.url)){n++;await c.delete(k)}}return n+' entries'})()`))}}
 let stayed=false;try{await until(gone,'old store gone after the takeover')}catch(e){if(!String(e.message).startsWith('timeout old store gone after the takeover'))throw e;stayed=true}
 if(stayed){const s3=JSON.parse(await storesOf(a));console.log('     F88: the old store stayed after the takeover: '+Object.keys(s3).map(k=>k+' '+s3[k].length).join(', '))
  await a.cmd('Network.clearBrowserCache');down=true;let n=0;for(const b of ids){await a.cmd('Network.clearBrowserCache');await a.go(`#${b}-1-1`);let x=null;try{x=await settled(a,b,'1:1')}catch{}if(x&&x.h>0&&x.t.length>0)n++}down=false
  ok(n===ids.length,'F88: while the old store stays, every saved book opens offline, each in a fresh document',n+' of '+ids.length)
  await a.go('#alma-32-21');await settled(a,'alma','32:21');await until(gone,'old store gone at the next visit');ok(1,'F88: the next visit with a connection removes the old store')}
 const s2=JSON.parse(await storesOf(a)),k2=Object.keys(s2)[0];ok(s2[k2].filter(u=>/^\/text\//.test(u)).length===15,'and the next opening finishes the saving: 15 books',k2)
 step='offline after the takeover';await a.cmd('Network.clearBrowserCache');down=true;await a.go('#alma-32-21');ok((await settled(a,'alma','32:21')).top<160,'offline after that');down=false
 const page=`document.readyState==='complete'&&document.title`;await a.go('analysis/enos.html');await until(()=>a.ev(page));await zz(500);root=join(S,'site-dbg');await a.cmd('Network.clearBrowserCache');await a.go('analysis/enos.html');await until(async()=>(await a.ev(page))==='changed');await zz(500)
 step='a changed page offline';if(PLANT==='stale-page')console.log('     planted: the Enos page before the change put back in '+await a.ev(`(async()=>{let n=0;const old=${JSON.stringify(readFileSync(join(S,'site-new/analysis/enos.html'),'utf8'))};for(const name of await caches.keys()){const c=await caches.open(name);for(const k of await c.keys())if(/\\/analysis\\/enos\\.html/.test(k.url)){n++;await c.put(k,new Response(old,{headers:{'Content-Type':'text/html; charset=utf-8'}}))}}if(!n)throw Error('the plant put back no entry');return n+' entries'})()`))
 await a.cmd('Network.clearBrowserCache');down=true;await a.go('analysis/enos.html');let renewed=false;try{renewed=await until(async()=>(await a.ev(page))==='changed','the changed page')}catch{}ok(renewed,'a page that changed without a new release is renewed in the store');down=false
 judgeCuts();console.log('404s:',[...new Set(log.filter(x=>x.startsWith('404')))].join(' ')||'none');console.log('script errors:',[...new Set(errors)].join(' / ')||'none');if(errors.length){fail++;console.log('     page loads (F96):',navs.join(' | '))}
 console.log(fail?fail+' FAILED':'all passed')
}catch(e){console.log('STOPPED',e.message);console.log('   last requests:',reqs.slice(-40).join(' | '));fail++
 judgeCuts();console.log('script errors:',[...new Set(errors)].join(' / ')||'none');if(errors.length)console.log('     page loads (F96):',navs.join(' | '))}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(undecided?2:fail?1:0)}
