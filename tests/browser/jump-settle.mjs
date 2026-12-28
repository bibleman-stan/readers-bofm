// A verse jump, from the address or a search result, ends at the verse even when its smooth scroll is stopped on the way;
// a reader who presses a key during the jump is not pulled back; a reader who turns the wheel during it sees the address
// and the top bar of the chapter they are in (F93). node jump-settle.mjs <work> [site folder, default site-new]
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {createHash} from 'node:crypto'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const S=process.argv[2]; let root=join(S,'site-old'), down=false; const zz=ms=>new Promise(r=>setTimeout(r,ms))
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
  const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))});await cmd('Runtime.enable');await cmd('Page.enable')
  const o={cmd,ev:async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value,
   go:async u=>{await cmd('Page.bringToFront');await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:B+u})},
   shot:async n=>writeFileSync(join(S,n),Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))};
  await cmd('Emulation.setDeviceMetricsOverride',{width:420,height:860,deviceScaleFactor:1,mobile:true});return o}
 const at=(b,r)=>`(()=>{const v=[...document.querySelectorAll('#book-${b} .verse')].find(v=>v.querySelector('.verse-num')&&v.querySelector('.verse-num').textContent.trim()==='${r}');if(!v)return null;const c=v.getBoundingClientRect();return JSON.stringify({pending:!!window._pendingVerseScroll,top:Math.round(c.top),h:Math.round(c.height),t:v.querySelector('.line-para').textContent})})()`
 const settled=async(t,b,r)=>{let last=null,same=0;return until(async()=>{const x=await t.ev(at(b,r));if(!x)return 0;const y=JSON.parse(x);if(y.h>0&&y.top===last)same++;else same=0;last=y.top;return same>=6&&!y.pending&&y},`${b} ${r}`)}
// appended after the switch test's first 24 lines: node jump-settle.mjs <scratch> <reader or site folder>
 root=process.argv[3]||join(S,'site-new')
 const d=await tab(); const B0=B
 const place=async(r)=>JSON.parse(await d.ev(at('ether',r)))
 const jump=async(hash)=>{await d.cmd('Page.navigate',{url:'about:blank'});await d.cmd('Page.navigate',{url:B0+hash})}
 // 1. the smooth scroll is stopped on its way by a scroll call 505 px short of the verse
 let worst=0
 for(let i=0;i<3;i++){await jump('#ether-8-13')
  await until(async()=>{const x=await d.ev(at('ether','8:13'));return x&&await d.ev(`!!window._pendingVerseScroll&&scrollY>0`)},'jump under way')
  await d.ev(`(()=>{const v=[...document.querySelectorAll('#book-ether .verse-num')].find(n=>n.textContent.trim()==='8:13').closest('.verse');scrollTo({top:scrollY+v.getBoundingClientRect().top-verseLine()-505})})()`)
  const x=await settled(d,'ether','8:13'); await zz(1500); const y=await place('8:13'); worst=Math.max(worst,Math.abs(y.top-(await d.ev('verseLine()'))))
  console.log(`   try ${i+1}: right after ${x.top}, 1.5 s later ${y.top}, address ${await d.ev('location.hash')}`)}
 ok(worst<2,'a jump stopped 505 px short ends at the verse',`worst ${worst} px off`)
 ok(await d.ev('location.hash')==='#ether-8-13','the address keeps the verse',await d.ev('location.hash'))
 // 2. the reader turns the wheel during the jump: the page is left where the reader put it
 await jump('#ether-8-13')
 await until(async()=>{const x=await d.ev(at('ether','8:13'));return x&&await d.ev(`!!window._pendingVerseScroll&&scrollY>0`)},'jump under way')
 await d.cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'Shift',code:'ShiftLeft',windowsVirtualKeyCode:16});await d.cmd('Input.dispatchKeyEvent',{type:'keyUp',key:'Shift',code:'ShiftLeft',windowsVirtualKeyCode:16})
 await d.ev(`(()=>{const v=[...document.querySelectorAll('#book-ether .verse-num')].find(n=>n.textContent.trim()==='8:13').closest('.verse');scrollTo({top:scrollY+v.getBoundingClientRect().top-verseLine()-505})})()`)
 await zz(2500); const w=await place('8:13')
 ok(Math.abs(w.top-(await d.ev('verseLine()')))>=200,'a reader who presses a key during the jump is not pulled back',`verse at ${w.top}`)
 // F93 (the review of 43d9dc3): the wheel turned while the jump is under way; when all is still, the top bar and the
 // address name the chapter the reader is in, not the one the jump was going to (on 83cc8dc they stay at 8 until a later scroll)
 {await jump('#ether-8-13')
  await until(async()=>{const x=await d.ev(at('ether','8:13'));return x&&await d.ev(`!!window._pendingVerseScroll&&scrollY>0`)},'jump under way')
  await d.cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:210,y:430,deltaX:0,deltaY:-6000})
  await until(()=>d.ev(`!window._pendingVerseScroll`),'jump over'); await zz(1500)
  const s=JSON.parse(await d.ev(`(()=>{const e=document.elementFromPoint(innerWidth/2,verseLine()+3),c=e&&e.closest('.chapter-content');return JSON.stringify({shown:c?c.id.split('-').pop():null,bar:document.getElementById('topbar-chap').textContent.trim(),hash:location.hash})})()`))
  ok(s.shown&&s.shown!=='8'&&s.bar===s.shown&&s.hash.startsWith('#ether-'+s.shown),'the wheel turned back during a jump to Ether 8:13: the top bar and the address name the chapter the reader is in (F93)',JSON.stringify(s))}
 // 4. the same from a search result (navigateToVerse): stopped short, and with a key pressed meanwhile
 const si=JSON.parse(readFileSync(join(root,'data/search_index.json'))),eb=si.bookIds.indexOf('ether'),count={}
 for(const v of si.verses)for(const w of new Set(v.t.toLowerCase().match(/[a-z]+/g)||[]))count[w]=(count[w]||0)+1
 const e813=si.verses.find(v=>v.b===eb&&v.c===8&&v.v===13),word=[...new Set(e813.t.toLowerCase().match(/[a-z]+/g))].filter(w=>w.length>3).sort((x,y)=>count[x]-count[y])[0]
 const fromSearch=async(press)=>{await d.cmd('Page.navigate',{url:'about:blank'});await d.cmd('Page.navigate',{url:B0+'#alma-32-21'});await settled(d,'alma','32:21')
  // openSearch draws the recent searches after 260 ms over whatever is shown (reader.html), so typing waits for that
  await d.ev(`openSearch()`);await zz(400);await d.ev(`const i=document.getElementById('search-input');i.value='${word}';i.dispatchEvent(new Event('input',{bubbles:true}))`)
  await until(()=>d.ev(`[...document.querySelectorAll('.search-result-ref span')].some(x=>x.textContent==='Ether 8:13')`),'the search finds Ether 8:13')
  // the results may be drawn again just after typing; a click on a result that was replaced does nothing, so it is clicked again
  let going=false;for(let k=0;k<5&&!going;k++){await d.ev(`[...document.querySelectorAll('.search-result-ref span')].find(x=>x.textContent==='Ether 8:13')?.closest('.search-result').click()`)
   for(let j=0;j<20&&!going;j++){going=!!(await d.ev(`!!window._pendingVerseScroll`));if(!going)await zz(50)}}
  if(!going)throw Error('the search result did not start a jump: '+await d.ev(`(()=>{try{return location.href+' '+document.readyState+' '+JSON.stringify({cards:document.querySelectorAll('.search-result').length,ether:[...document.querySelectorAll('.search-result-ref span')].filter(x=>x.textContent==='Ether 8:13').length,open:document.getElementById('search-overlay').classList.contains('open'),value:document.getElementById('search-input').value,hash:location.hash,scrollY:Math.round(scrollY),ether:!!document.getElementById('book-ether'),etherShown:document.getElementById('book-ether')&&getComputedStyle(document.getElementById('book-ether')).display,pending:window._pendingVerseScroll||null})}catch(e){return 'ERR '+e.message+' at '+location.href+' '+document.readyState}})()`)+' | page errors: '+([...new Set(errors)].join(' / ')||'none'))
  await until(async()=>{const x=await d.ev(at('ether','8:13'));return x&&await d.ev(`!!window._pendingVerseScroll&&scrollY>0`)},'search jump under way')
  if(press){await d.cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'Shift',code:'ShiftLeft',windowsVirtualKeyCode:16});await d.cmd('Input.dispatchKeyEvent',{type:'keyUp',key:'Shift',code:'ShiftLeft',windowsVirtualKeyCode:16})}
  await d.ev(`(()=>{const v=[...document.querySelectorAll('#book-ether .verse-num')].find(n=>n.textContent.trim()==='8:13').closest('.verse');scrollTo({top:scrollY+v.getBoundingClientRect().top-verseLine()-505})})()`)
  await until(()=>d.ev(`!window._pendingVerseScroll`),'search jump over'); await zz(500); return (await place('8:13')).top}
 const s1=await fromSearch(false); ok(Math.abs(s1-(await d.ev('verseLine()')))<2,`a search result (the word "${word}") stopped 505 px short ends at the verse`,s1)
 ok(await d.ev(`document.getElementById('search-return-btn').classList.contains('visible')`),'and the way back to the search is offered')
 const s2=await fromSearch(true); ok(Math.abs(s2-(await d.ev('verseLine()')))>=200,'a reader who presses a key during the search jump is not pulled back',s2)
 // 3. an ordinary jump still ends at the verse
 await jump('#alma-32-21'); const a=JSON.parse(await d.ev(at('alma','32:21'))||'null')||await settled(d,'alma','32:21'); await zz(1500)
 const a2=JSON.parse(await d.ev(at('alma','32:21'))); ok(Math.abs(a2.top-(await d.ev('verseLine()')))<2,'an ordinary jump ends at the verse',a2.top)
 console.log('script errors:',[...new Set(errors)].join(' / ')||'none'); if(errors.length)fail++
 console.log(fail?fail+' FAILED':'all passed')
}catch(e){fail++;console.log('STOPPED',e.message)}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(fail?1:0)}
