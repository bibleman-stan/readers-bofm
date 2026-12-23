// The same update with faults forced (a book cut short, a wrong book, a busy server, the connection lost): no saved book is
// lost and none is mixed with another release. node switch-fail.mjs <work> [old site folder, default site-v584]
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {createHash} from 'node:crypto'
const S=process.argv[2], OLD=process.argv[3]||'site-v584'; let root=join(S,OLD), down=false, undecided=false; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}; let log=[], wrong={}
const T0=Date.now(),reqs=[];const srv=http.createServer((q,r)=>{reqs.push((Date.now()-T0)+'ms '+q.url+(wrong[decodeURIComponent(new URL(q.url,'http://x').pathname)]?' (fault armed)':''));if(down){q.socket.destroy();return}let p=decodeURIComponent(new URL(q.url,'http://x').pathname);let f=join(root,p);
 try{if(statSync(f).isDirectory()){if(!p.endsWith('/')){r.writeHead(301,{Location:p+'/'});r.end();return}f=join(f,'index.html')}let b=readFileSync(f);const w=wrong[p];if(w&&w.n-->0){log.push('wrong '+p);if(w.k==='503'){r.writeHead(503);r.end('busy');return}b=w.k==='cut'?b.subarray(0,5000):readFileSync(join(S,'site-v584/books/alma.html'))}const e='"'+createHash('md5').update(b).digest('hex')+'"';log.push(q.url);
  const h={'Content-Type':T[extname(f)]||'text/plain','Cache-Control':'max-age=600',ETag:e};if(q.headers['if-none-match']===e){r.writeHead(304,h);r.end()}else{r.writeHead(200,h);r.end(b)}}catch{log.push('404 '+q.url);r.writeHead(404);r.end('no')}})
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const B=`http://127.0.0.1:${srv.address().port}/`
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const until=async(f,n='')=>{let e;for(let i=0;i<400;i++){try{const v=await f();if(v)return v}catch(x){e=x}await zz(50)}throw Error('timeout '+(n||f)+' '+(e||''))}
let fail=0; const ok=(c,t,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+t+(x!==''?' | '+String(x).replace(/\s+/g,' ').slice(0,150):''))}
try{
 const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0]); const api=`http://127.0.0.1:${port}/json`
 const errors=[]
 const tab=async(u='about:blank')=>{const t=await (await fetch(`${api}/new?${encodeURIComponent(u)}`,{method:'PUT'})).json();const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={}
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){if(d.error)errors.push('command '+(d.error.message||JSON.stringify(d.error)));w[d.id](d.result||{});delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
  const cmd=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))});await cmd('Runtime.enable');await cmd('Page.enable')
  const o={cmd,ev:async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value,
   go:async u=>{await cmd('Page.bringToFront');await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:B+u})},
   shot:async n=>writeFileSync(join(S,n),Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))};
  await cmd('Emulation.setDeviceMetricsOverride',{width:420,height:860,deviceScaleFactor:1,mobile:true});return o}
 const at=(b,r)=>`(()=>{const v=[...document.querySelectorAll('#book-${b} .verse')].find(v=>v.querySelector('.verse-num')&&v.querySelector('.verse-num').textContent.trim()==='${r}');if(!v)return null;const c=v.getBoundingClientRect();return JSON.stringify({pending:!!window._pendingVerseScroll,top:Math.round(c.top),h:Math.round(c.height),t:v.querySelector('.line-para').textContent})})()`
 const settled=async(t,b,r)=>{let last=null,same=0;return until(async()=>{const x=await t.ev(at(b,r));if(!x)return 0;const y=JSON.parse(x);if(y.h>0&&y.top===last)same++;else same=0;last=y.top;return same>=6&&!y.pending&&y},`${b} ${r}`)}
 const storesOf=async t=>{const o={},origin=B.slice(0,-1);const r=await t.cmd('CacheStorage.requestCacheNames',{securityOrigin:origin});for(const c of r.caches||[]){const e=await t.cmd('CacheStorage.requestEntries',{cacheId:c.cacheId,skipCount:0,pageSize:5000});o[c.cacheName]=(e.cacheDataEntries||[]).map(x=>x.requestURL.replace(origin,''))}return JSON.stringify(o)}
 const isNew=t=>t.ev(`document.readyState==='complete'&&typeof window.release==='function'`)

 console.log('--- the site of today');const a=await tab();await a.go('#alma-32-21')
 const o1=await settled(a,'alma','32:21'); await until(()=>a.ev(`!!navigator.serviceWorker.controller`),'old worker');await a.go('#alma-32-21');await settled(a,'alma','32:21')
 await a.ev(`toggleAid();toggleLines();document.getElementById('versenum-toggle').click()`)
 const set=`JSON.stringify({modern:document.body.classList.contains('aid-active'),lines:document.body.classList.contains('show-lines'),num:!document.body.classList.contains('hide-verse-num')})`
 const before=await a.ev(set); await a.ev(`downloadAllForOffline();openSearch()`)
 const old=await until(async()=>{const s=JSON.parse(await storesOf(a));const k=Object.keys(s)[0];return s[k].filter(u=>/^\/(books|text)\//.test(u)).length===15&&s[k].some(u=>/search_index/.test(u))&&k},'all books saved');ok(1,'warmed: 15 books and search saved in',old)
 const c=await tab(B+'#mosiah-18-8');await settled(c,'mosiah','18:8')

 console.log('--- the saving step fails once');wrong={'/index.html':{n:99,k:'503'}};root=join(S,'site-new');log=[];await c.cmd('Network.clearBrowserCache')
 await a.go('#alma-32-21');await until(()=>isNew(a),'new page');const x1=await settled(a,'alma','32:21');await until(()=>log.filter(x=>x==='wrong /index.html').length>=2,'the failed step');await zz(1500)
 const s1=JSON.parse(await storesOf(a));ok(old in s1,'the old store is still there',Object.keys(s1).join());ok(x1.top>=52&&x1.top<160,'the new page works meanwhile','top '+x1.top)
 wrong={};await a.go('#mosiah-18-8');const x2=await settled(a,'mosiah','18:8');ok(x2.top>=52&&x2.top<160,'the next opening works','top '+x2.top)
 // The wait after the switch is two steps (ClWiki, 2026-12-22). (2) From the new worker installed until it takes over:
 // the browser and the published worker decide it, so it is timed and not failed; meanwhile every saved book must still
 // open, offline, and at 60 s with no takeover the run is "not decided", never a pass. (1) From the takeover until the old
 // store is gone: our code, failed on the usual limit. Not a longer limit for our own step.
 const nv=await a.ev('THIS_RELEASE'),ids=JSON.parse(readFileSync(join(S,'site-new/data/search_index.json'))).bookIds
 const who=`navigator.serviceWorker.getRegistration().then(r=>new Promise(res=>{if(!r||!r.active)return res(JSON.stringify({v:'none'}));const c=new MessageChannel(),w=r.waiting?r.waiting.state:null;c.port1.onmessage=e=>res(JSON.stringify({v:e.data.version||'published',w}));r.active.postMessage({type:'CHECK_CACHE'},[c.port2]);setTimeout(()=>res(JSON.stringify({v:'no answer',w})),2000)}))`
 const t2=Date.now();let took=null,waited=false,opened=null
 const states=[];let seen='';while(Date.now()-t2<60000){const st=JSON.parse(await a.ev(who));const k=st.v+(st.w?' / waiting '+st.w:'');if(k!==seen){seen=k;states.push(((Date.now()-t2)/1000).toFixed(1)+'s '+k)}if(st.v===nv){took=Date.now()-t2;break}
  if(st.w&&opened===null){waited=true;down=true;let n=0;for(const b of ids){await a.ev(`location.hash='#${b}-1-1'`);const x=await settled(a,b,'1:1');if(x&&x.h>0&&x.t.length>0)n++}down=false;opened=n;console.log('     while waiting, saved books opened offline: '+n+' of '+ids.length)}
  await zz(500)}
 console.log('     worker states: '+states.join(' -> '));if(took===null){undecided=true;throw Error('NOT DECIDED: the new worker did not take over within 60 s; rerun, this is not a pass')}
 console.log(`     the browser's step, installed to taking over: ${(took/1000).toFixed(1)} s (recorded, not judged)${waited?'':', no wait seen'}`)
 if(waited)ok(opened===ids.length,'while the new worker waits, every saved book opens offline',opened+' of '+ids.length)
 await until(async()=>{const s=Object.keys(JSON.parse(await storesOf(a)));return s.length===1&&s[0]!==old},'old store gone after the takeover');const s2=JSON.parse(await storesOf(a)),k2=Object.keys(s2)[0];ok(s2[k2].filter(u=>/^\/text\//.test(u)).length===15,'and the next opening finishes the saving: 15 books',k2)
 down=true;await a.go('#alma-32-21');ok((await settled(a,'alma','32:21')).top<160,'offline after that');down=false
 const page=`document.readyState==='complete'&&document.title`;await a.go('1830/enos.html');await until(()=>a.ev(page));await zz(500);root=join(S,'site-dbg');await a.cmd('Network.clearBrowserCache');await a.go('1830/enos.html');await until(async()=>(await a.ev(page))==='changed');await zz(500);down=true;await a.go('1830/enos.html');ok(await until(async()=>(await a.ev(page))==='changed'),'a page that changed without a new release is renewed in the store');down=false
 console.log('404s:',[...new Set(log.filter(x=>x.startsWith('404')))].join(' ')||'none');console.log('script errors:',[...new Set(errors)].join(' / ')||'none');if(errors.length)fail++
 console.log(fail?fail+' FAILED':'all passed')
}catch(e){console.log('STOPPED',e.message);console.log('   last requests:',reqs.slice(-40).join(' | '));fail++}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(undecided?2:fail?1:0)}
