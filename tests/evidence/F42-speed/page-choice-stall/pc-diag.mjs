// Which front page the worker shows once one is saved (w405 point 23): a true next release is shown; a broken, mixed or
// earlier page is refused and the saved one shown. node page-choice.mjs <work> (site-new, site-old, next.html)
// The reader folder is a built 0-data/1830/reader, served at the root. Once its worker has saved the page, the front page
// served is swapped for each case below and the page the browser ends up with is read.
import {spawn} from 'node:child_process'; import {mkdtempSync,rmSync,readFileSync,existsSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {tmpdir} from 'node:os'
const R=join(process.argv[2],'site-new'), P=process.argv[2]; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json'}
let front=null
const t00=Date.now(), log=[]; const L=s=>{log.push((Date.now()-t00)+' '+s);if(log.length>60)log.shift()}
const srv=http.createServer((q,r)=>{L('server '+q.url+' '+(q.headers['service-worker']||q.headers['sec-fetch-dest']||''));let p=decodeURIComponent(new URL(q.url,'http://x').pathname);if(p==='/'||p==='/index.html'){if(front!==null){r.writeHead(200,{'Content-Type':T['.html'],'Cache-Control':'no-store'});r.end(front);return}p='/index.html'}
 try{const f=join(R,p);if(!statSync(f).isFile())throw 0;r.writeHead(200,{'Content-Type':T[extname(f)]||'text/plain','Cache-Control':'no-store'});r.end(readFileSync(f))}catch{r.writeHead(404);r.end('no')}})
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const B=`http://127.0.0.1:${srv.address().port}/`
const dir=mkdtempSync(join(tmpdir(),'pc-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const until=async(f,n='')=>{for(let i=0;i<400;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+n)}
let fail=0; const ok=(c,t,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+t+(x!==''?' | '+x:''))}
try{
 const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0])
 const t=await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json();const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={}
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.method&&/^(Page\.(frameStartedLoading|frameNavigated|frameStoppedLoading|javascriptDialogOpening|frameRequestedNavigation)|Network\.(requestWillBeSent|responseReceived|loadingFailed)|Inspector\.|Target\.)/.test(d.method)){const p=d.params||{};L('cdp '+d.method+' '+(p.request?.url||p.response?.url||p.frame?.url||p.url||p.errorText||p.message||p.reason||'')+(p.response?' '+p.response.status+' sw='+p.response.fromServiceWorker:'')+(p.type?' '+p.type:''))}if(w[d.id]){w[d.id](d.result||{});delete w[d.id]}}
 // a reply that never comes is reported with its step, not waited on for ever (a run on 2026-12-22 hung for 600 s here)
 let step='start'
 const cmd=(method,params={})=>new Promise((r,bad)=>{const k=++id,t=setTimeout(()=>{delete w[k];bad(Error(`no reply in 30 s to ${method} ${JSON.stringify(params).slice(0,80)} at: ${step}\n`+log.join('\n')))},30000);w[k]=v=>{clearTimeout(t);r(v)};if(method!=='Runtime.evaluate')L('send '+method+' '+JSON.stringify(params).slice(0,60));ws.send(JSON.stringify({id:k,method,params}))});await cmd('Runtime.enable');await cmd('Page.enable');await cmd('Network.enable')
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 const go=async()=>{await cmd('Page.navigate',{url:'about:blank'});await until(()=>ev(`location.href==='about:blank'&&document.readyState==='complete'`),'blank page');await cmd('Page.navigate',{url:B});await until(()=>ev(`document.readyState==='complete'`),'load');await zz(300)}
 const page=readFileSync(join(R,'index.html'),'utf8'), mine=/var THIS_RELEASE = '([0-9a-f]{10})'/.exec(page)[1]
 const next=readFileSync(join(P,'next.html'),'utf8'), nx=/var THIS_RELEASE = '([0-9a-f]{10})'/.exec(next)[1]
 const live=readFileSync(join(P,'site-old','index.html'),'utf8')
 const earlierStamp=(0,eval)('('+/var EARLIER = (\{[^;]*\});/.exec(page)[1]+')').stamps[0]
 const seen=`JSON.stringify({release:typeof THIS_RELEASE==='string'?THIS_RELEASE:null,title:document.title,len:document.documentElement.outerHTML.length})`
 await go(); await until(()=>ev(`!!navigator.serviceWorker.controller`),'worker in control')
 await until(()=>ev(`caches.match('./',{cacheName:'bomreader-${mine}'}).then(r=>!!r)`),'page saved'); await go()
 const base=JSON.parse(await ev(seen)); ok(base.release===mine,'this release opens and its page is saved',mine)
 const listOf=t=>(0,eval)('('+/var EARLIER = (\{[^;]*\});/.exec(t)[1]+')');ok(listOf(next).stamps.includes(mine)&&!next.includes(mine)&&nx!==mine,'the next release lists this one as earlier, escaped, never written out',nx)
 const cases=[
  ['a whole page of the next release, which lists this stamp among the earlier ones', next, 'new'],
  ['this release\'s page again', page, 'saved'],
  ['the mark only, with a closing tag', `<!DOCTYPE html><html><body><script>var THIS_RELEASE = '${nx}';</script></body></html>`, 'saved'],
  ['the next page with two different stamps', next.replace(`'?v=${nx}'`, `'?v=0123456789'`), 'saved'],
  ['the next page without one container', next.replace('id="book-content-container"', 'id="book-content"'), 'saved'],
  ['the next page cut short', next.slice(0, next.length>>1), 'saved'],
  ['the next page with its stamp a third time', next.replace('</body>', `<!-- ${nx} --></body>`), 'saved'],
  ['a whole page naming an earlier release (an old copy from a cache between)', page.split(mine).join(earlierStamp), 'saved'],
  ['the published page (site-old), an earlier release', live, 'saved'],
  ['this release\'s page with one letter changed', page.replace('<title>', '<title>X'), 'saved'],
  ['a host\'s error page sent as 200', '<!DOCTYPE html><html><body>Service unavailable</body></html>', 'saved'],
 ]
 for(const [name, body, want] of cases){step=name;front=body;await go();const s=JSON.parse(await ev(seen))
  const got=s.release===mine&&s.title===base.title?'saved':s.release===nx&&s.len>100000?'new':'other: '+JSON.stringify(s)
  ok(got===want,`${name}: ${want==='new'?'shown':'the saved page is shown'}`,got)}
 front=null;await go();const end=JSON.parse(await ev(seen));ok(end.release===mine&&end.title===base.title,'and the saved page is still this release\'s, untouched',end.release)
 console.log(fail?fail+' FAILED':'all passed')
}catch(e){console.log('STOPPED',e.message);fail++}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(fail?1:0)}
