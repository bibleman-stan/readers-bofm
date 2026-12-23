// CodAM's Lines fault: front page -> Alma -> 32 -> verse 1, then the Lines button. Does the address still name chapter 32?
// node lines-addr.mjs <site folder> <width> <cpu slowdown>
// Prints, after the jump and after Lines: address, top-bar chapter, the verse at 110 px, and the chapter heading's top.
import {spawn} from 'node:child_process'; import {mkdtempSync,rmSync,readFileSync,existsSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {tmpdir} from 'node:os'
const [src,Wa,Ca]=process.argv.slice(2); const W=+Wa, CPU=+(Ca||1); const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}
const srv=http.createServer((q,r)=>{let f=join(src,decodeURIComponent(new URL(q.url,'http://x').pathname));try{if(statSync(f).isDirectory())f=join(f,'index.html');r.writeHead(200,{'Content-Type':T[extname(f)]||'text/plain'});r.end(readFileSync(f))}catch{r.writeHead(404);r.end()}});await new Promise(r=>srv.listen(0,'127.0.0.1',r));const B=`http://127.0.0.1:${srv.address().port}/`
const dir=mkdtempSync(join(tmpdir(),'lines-'))
const ch=spawn(process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--no-first-run','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const until=async(f,n)=>{for(let i=0;i<600;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+n)}
let code=0
try{
 const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0],'port')
 const t=await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(); const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r)
 let id=0; const w={}; ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result||d.error||{});delete w[d.id]}}
 const cmd=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))})
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 await cmd('Page.enable'); await cmd('Runtime.enable')
 await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:W<600?860:900,deviceScaleFactor:1,mobile:W<600})
 await cmd('Page.navigate',{url:B});await until(()=>ev(`document.readyState==='complete'&&!!document.querySelector('.topbar-icons')`),'front page');await zz(1500)
 if(CPU>1)await cmd('Emulation.setCPUThrottlingRate',{rate:CPU})
 const box=async sel=>JSON.parse(await ev(`(()=>{const e=${sel};if(!e)return null;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2})})()`)||'null')
 const click=async(sel,name)=>{const b=await until(()=>box(sel),name);for(const type of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type,x:b.x,y:b.y,button:'left',clickCount:1})}
 const state=`(()=>{const v=document.elementFromPoint(innerWidth/2,110)?.closest('.verse')?.querySelector('.verse-num')?.textContent?.trim();const h=document.getElementById('ch-alma-32');
  return JSON.stringify({hash:location.hash,bar:document.getElementById('topbar-chap').textContent,at110:v||null,head32:h?Math.round(h.getBoundingClientRect().top):null,pending:!!window._pendingVerseScroll})})()`
 const settle=async n=>{let last=null,same=0;return until(async()=>{const s=await ev(state);if(s===last)same++;else same=0;last=s;return same>=12&&!JSON.parse(s).pending&&s},n)}
 await click(`document.querySelector('#landing-books .landing-book[data-book=alma]')`,'Alma');await zz(400)
 await click(`[...document.querySelectorAll('#landing-expand-alma .picker-ch')].find(e=>e.textContent.trim()==='32')`,'chapter 32');await zz(500)
 await click(`[...document.querySelectorAll('#verse-popover-grid .verse-popover-num')].find(e=>e.textContent.trim()==='1')`,'verse 1')
 const a=JSON.parse(await settle('after jump'))
 await ev(process.env.ACT==='scroll'?'window.scrollBy(0,1)':`document.getElementById('lines-pill').click()`)
 const b=JSON.parse(await settle('after Lines'))
 const bad=x=>x.hash.replace(/-\d+$/,'')!=='#alma-32'&&x.hash!=='#alma-32'||x.bar!=='32'
 const ok=!bad(b)&&!bad(a)
 console.log(`${W}px x${CPU} ${ok?'OK  ':'WRONG'} jump ${JSON.stringify(a)}  lines ${JSON.stringify(b)}`)
 if(!ok)code=1
}catch(e){code=2;console.log('STOPPED',e.message)}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(code)}
