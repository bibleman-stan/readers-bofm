// From site-old with every book saved, the new front page arrives cut short right after the earlier-releases list (cut) or
// whole; then offline, the page and its books open, never mixed. node cut-page.mjs <work> [old folder] [new folder] cut|whole
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {createHash} from 'node:crypto'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const S=process.argv[2]; let root=join(S,'site-old'), down=false; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}; let log=[], wrong={}, FRONT=''
const T0=Date.now(),reqs=[];const srv=http.createServer((q,r)=>{reqs.push((Date.now()-T0)+'ms '+q.url+(wrong[decodeURIComponent(new URL(q.url,'http://x').pathname)]?' (fault armed)':''));if(down){q.socket.destroy();return}let p=decodeURIComponent(new URL(q.url,'http://x').pathname);let f=join(root,p);
 try{if(statSync(f).isDirectory()){if(!p.endsWith('/')){r.writeHead(301,{Location:p+'/'});r.end();return}f=join(f,'index.html')}let b=readFileSync(f);const w=wrong[p];if(w&&w.n-->0){log.push('wrong '+p);if(w.k==='503'){r.writeHead(503);r.end('busy');return}b=w.k==='front'?Buffer.from(FRONT):w.k==='cut'?b.subarray(0,5000):readFileSync(join(S,'site-v584/books/alma.html'))}const e='"'+createHash('md5').update(b).digest('hex')+'"';log.push(q.url);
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
  const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))});await cmd('Runtime.enable');await cmd('Page.enable')
  const o={cmd,ev:async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value,
   go:async u=>{await cmd('Page.bringToFront');await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:B+u})},
   shot:async n=>writeFileSync(join(S,n),Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))};
  await cmd('Emulation.setDeviceMetricsOverride',{width:420,height:860,deviceScaleFactor:1,mobile:true});return o}
 const at=(b,r)=>`(()=>{const v=[...document.querySelectorAll('#book-${b} .verse')].find(v=>v.querySelector('.verse-num')&&v.querySelector('.verse-num').textContent.trim()==='${r}');if(!v)return null;const c=v.getBoundingClientRect();return JSON.stringify({pending:!!window._pendingVerseScroll,top:Math.round(c.top),h:Math.round(c.height),t:v.querySelector('.line-para').textContent})})()`
 const settled=async(t,b,r)=>{let last=null,same=0;return until(async()=>{const x=await t.ev(at(b,r));if(!x)return 0;const y=JSON.parse(x);if(y.h>0&&y.top===last)same++;else same=0;last=y.top;return same>=6&&!y.pending&&y},`${b} ${r}`)}
 const storesOf=async t=>{const o={},origin=B.slice(0,-1);const r=await t.cmd('CacheStorage.requestCacheNames',{securityOrigin:origin});for(const c of r.caches||[]){const e=await t.cmd('CacheStorage.requestEntries',{cacheId:c.cacheId,skipCount:0,pageSize:5000});o[c.cacheName]=(e.cacheDataEntries||[]).map(x=>x.requestURL.replace(origin,''))}return JSON.stringify(o)}
// appended after the switch test's first 25 lines: node cut-page.mjs <scratch> <live site folder> <new site folder> cut|whole
// From the live release with every book saved, the new release arrives with its front page cut short right after the
// earlier-releases list (cut) or whole (whole); then the reader is offline. The page and its books must open, never mixed.
 const LIVE=join(S,process.argv[3]||'site-old'), NEW=join(S,process.argv[4]||'site-new'), MODE=process.argv[5]||'cut'; root=LIVE
 const a=await tab(); await a.go('#alma-32-21'); await settled(a,'alma','32:21')
 await until(()=>a.ev(`!!navigator.serviceWorker.controller`),'live worker in control'); await a.go('#alma-32-21'); await settled(a,'alma','32:21')
 const live=await a.ev(`typeof THIS_RELEASE==='string'?THIS_RELEASE:(document.querySelector('script')&&'live')`)
 await a.ev(`downloadAllForOffline()`)
 const old=await until(async()=>{const s=JSON.parse(await storesOf(a));const k=Object.keys(s)[0];return k&&s[k].filter(u=>/^\/text\//.test(u)).length===15&&k},'all books saved')
 ok(1,'warmed: 15 books saved in',old)
 const full=readFileSync(join(NEW,'index.html'),'utf8'), nv=/var THIS_RELEASE = '([0-9a-f]{10})'/.exec(full)[1]
 const end=full.indexOf(';',full.indexOf('var EARLIER = '))+1, cutPage=full.slice(0,end+200)
 console.log(`--- the new release (${nv}) arrives, its front page ${MODE==='cut'?'cut short '+(cutPage.length)+' of '+full.length+' bytes, right after the earlier list':'whole'}`)
 console.log(`    the old stamp stands literally in what arrives: ${cutPage.includes(old.slice(10))?'yes':'no'}`)
 root=NEW; if(MODE==='cut')wrong={'/':{n:99,k:'front'},'/index.html':{n:99,k:'front'}}; FRONT=cutPage; await a.cmd('Network.clearBrowserCache')
 for(let i=0;i<2;i++){await a.cmd('Page.navigate',{url:'about:blank'});await a.cmd('Page.navigate',{url:B+'#alma-32-21'});await zz(4000)}
 const s1=JSON.parse(await storesOf(a)); console.log('    stores now:',Object.keys(s1).map(k=>k+' ('+s1[k].length+')').join(', '))
 {const origin=B.slice(0,-1),r=await a.cmd('CacheStorage.requestCacheNames',{securityOrigin:origin});for(const c of r.caches||[]){const e=await a.cmd('CacheStorage.requestEntries',{cacheId:c.cacheId,skipCount:0,pageSize:5000});
  for(const x of (e.cacheDataEntries||[]).filter(x=>/\/(index\.html)?$/.test(new URL(x.requestURL).pathname))){const body=await a.cmd('CacheStorage.requestCachedResponse',{cacheId:c.cacheId,requestURL:x.requestURL,requestHeaders:[]});
   const t=Buffer.from(body.response?.body||'','base64').toString('utf8');console.log(`    ${c.cacheName} holds ${new URL(x.requestURL).pathname}: ${t.length} bytes, ends with </html>: ${/<\/html>\s*$/i.test(t)}, response time ${x.responseTime?new Date(x.responseTime*1000).toISOString().slice(11,19):'?'}`)}}}
 // the browser's own HTTP cache is emptied first: offline, only what the workers saved may answer
 await a.cmd('Network.clearBrowserCache'); down=true; console.log('--- offline (HTTP cache emptied)')
 await a.go('#alma-32-21'); await until(()=>a.ev(`document.readyState==='complete'`),'offline page'); await zz(1500)
 console.log('    offline the page is:',await a.ev(`JSON.stringify({release:typeof THIS_RELEASE==='string'?THIS_RELEASE:'(the live page)',bytes:document.documentElement.outerHTML.length,books:[...document.querySelectorAll('.book-content')].map(b=>b.id).join()})`))
 const x=await settled(a,'alma','32:21')
 const page=await a.ev(`JSON.stringify({release:typeof THIS_RELEASE==='string'?THIS_RELEASE:'(the live page)',whole:/<\\/html>\\s*$/i.test(document.documentElement.outerHTML),earlier:!!document.querySelector('#book-alma.earlier')})`)
 ok(x.h>0&&x.t.length>20,'offline the front page opens with Alma 32:21',page)
 await a.ev(`location.hash='#mosiah-18-8'`); const y=await settled(a,'mosiah','18:8'); ok(y.h>0&&y.t.length>20,'and another book opens, Mosiah 18:8',y.t.slice(0,60))
 const P=JSON.parse(page); if(MODE==='cut')ok(P.release!==nv,'the cut page was not kept: the page offline is not the new one',P.release)
 console.log('script errors:',[...new Set(errors)].join(' / ')||'none'); if(errors.length)fail++
 console.log(fail?fail+' FAILED':'all passed')
}catch(e){console.log('STOPPED',e.message);console.log('   last requests:',reqs.slice(-30).join(' | '));fail++}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(fail?1:0)}
