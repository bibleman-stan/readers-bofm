// A verse jump, from the address or a search result, ends at the verse even when its smooth scroll is stopped on the way;
// a reader who presses a key during the jump is not pulled back; a reader who turns the wheel during it sees the address
// and the top bar of the chapter they are in (F93). A jump to the last verses of a book ends at the verse, and the wheel
// then reads on into the next book, also after a key pressed during the jump (F140: on 225b4cd the page ended with the
// book, so the verse stopped short and the wheel, moving nothing, never brought the next book). From Jacob 7:27 on into Enos,
// to Enos 1:3, to Jarom and back, the verse shown is the one expected, by its number and its words (text 11, CodWiki). node jump-settle.mjs <work> [site folder, default site-new]
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {createHash} from 'node:crypto'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const S=process.argv[2]; let root=join(S,'site-old'), down=false; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}; let log=[], wrong={}, slow={}
const T0=Date.now(),reqs=[];const srv=http.createServer((q,r)=>{reqs.push((Date.now()-T0)+'ms '+q.url+(wrong[decodeURIComponent(new URL(q.url,'http://x').pathname)]?' (fault armed)':''));if(down){q.socket.destroy();return}let p=decodeURIComponent(new URL(q.url,'http://x').pathname);const sl=slow[p];if(sl&&!sl.done){sl.q.push(()=>srv.emit('request',q,r));return}let f=join(root,p);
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
 ok(await d.ev(`document.getElementById('search-return').classList.contains('visible')`),'and the way back to the search is offered')
 // 6. the x on the way back (Stan, 2026-12-29), at 320 and 1280 px: the pill fits, light and dark; its x is a button of its
 // own named Close, reached from Return by Tab, about 44 px to touch on a phone. Pressed (a touch at 320 px, Enter at 1280 px)
 // it closes the pill, and the page and the address stay, and focus goes to Search; Back and a reload do not bring it back; the next search jump shows it again; Return
 // still goes back to where the search was made
 const pill=`(()=>{const p=document.getElementById('search-return'),r=document.getElementById('search-return-btn'),x=document.getElementById('search-return-close');if(!p||!r||!x)return JSON.stringify({none:1});const b=p.getBoundingClientRect(),c=x.getBoundingClientRect(),g=r.getBoundingClientRect();return JSON.stringify({shown:getComputedStyle(p).display!=='none',l:Math.round(b.left),rt:Math.round(b.right),w:innerWidth,xw:Math.round(c.width),xh:Math.round(c.height),cx:c.left+c.width/2,cy:c.top+c.height/2,rx:g.left+g.width/2,ry:g.top+g.height/2,btn:x.tagName,label:x.getAttribute('aria-label'),apart:!r.contains(x)&&!x.contains(r),y:Math.round(scrollY),hash:location.hash,xs:parseFloat(getComputedStyle(x).fontSize)/parseFloat(getComputedStyle(r).fontSize),line:getComputedStyle(x).borderLeftStyle,focus:document.activeElement?(document.activeElement.id||document.activeElement.getAttribute('aria-label')||document.activeElement.tagName):''})})()`
 // a press: at a phone width a touch (CodBM), at a desktop width the mouse
 const tapAt=async(x,y,touch)=>{if(touch){await d.cmd('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await zz(60);await d.cmd('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})}
  else for(const type of ['mousePressed','mouseReleased'])await d.cmd('Input.dispatchMouseEvent',{type,x,y,button:'left',clickCount:1})}
 const light0=await d.ev(`document.body.classList.contains('light-mode')`)
 const key=async(k,code,vk,text)=>{await d.cmd('Input.dispatchKeyEvent',{type:'keyDown',key:k,code,windowsVirtualKeyCode:vk,...(text?{text}:{})});await d.cmd('Input.dispatchKeyEvent',{type:'keyUp',key:k,code,windowsVirtualKeyCode:vk})}
 const againSearch=async()=>{await d.ev(`openSearch()`);await zz(400);await d.ev(`const i=document.getElementById('search-input');i.value='${word}';i.dispatchEvent(new Event('input',{bubbles:true}))`)
  await until(()=>d.ev(`[...document.querySelectorAll('.search-result-ref span')].some(x=>x.textContent==='Ether 8:13')`),'the search finds Ether 8:13 again')
  let going=false;for(let k=0;k<5&&!going;k++){await d.ev(`[...document.querySelectorAll('.search-result-ref span')].find(x=>x.textContent==='Ether 8:13')?.closest('.search-result').click()`)
   for(let j=0;j<20&&!going;j++){going=!!(await d.ev(`!!window._pendingVerseScroll`));if(!going)await zz(50)}}
  await until(()=>d.ev(`!window._pendingVerseScroll`),'second search jump over'); await zz(500)}
 for(const [Wd,Hd] of [[320,640],[375,640],[1280,860]]){
  const touch=Wd<800
  await d.cmd('Emulation.setDeviceMetricsOverride',{width:Wd,height:Hd,deviceScaleFactor:1,mobile:touch}); await d.cmd('Emulation.setTouchEmulationEnabled',touch?{enabled:true,maxTouchPoints:1}:{enabled:false})
  await fromSearch(false); await zz(300); const p=JSON.parse(await d.ev(pill))
  ok(p.shown&&p.btn==='BUTTON'&&p.label==='Close'&&p.apart,`${Wd} px: after a search jump the way back has an x of its own, a button named Close`,JSON.stringify(p))
  if(p.none||!p.shown){console.log(`     ${Wd} px: no x shown, so the steps that press it are left out`);continue}
  const fit={}
  for(const lightOn of [false,true]){
   await d.ev(`document.body.classList.toggle('light-mode',${lightOn})`);await zz(100)
   const mode=lightOn?'light':'dark',q=JSON.parse(await d.ev(pill))
   fit[mode]=q.l>=0&&q.rt<=q.w?'fits':`${q.l}..${q.rt} of ${q.w}`
   const [a,b]=JSON.parse(await d.ev(`JSON.stringify(['search-return','back-to-top'].map(id=>document.getElementById(id).getBoundingClientRect()))`))
   ok(a.width>0&&a.height>0&&b.width>0&&b.height>0&&
      (a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top),
      `${Wd} px ${mode}: Return clears the up button (F180)`,JSON.stringify({a,b}))
  }
  await d.ev(`document.body.classList.toggle('light-mode',${light0})`)
  ok(fit.light==='fits'&&fit.dark==='fits',`${Wd} px: the whole pill fits the screen, light and dark`,JSON.stringify(fit))
  ok(p.xs>1.1&&p.line==='solid',`${Wd} px: the x is drawn larger than Return, with a line before it (CodAM, CodPipe)`,JSON.stringify({size:p.xs,line:p.line}))
  if(Wd<800)ok(p.xw>=44&&p.xh>=44,`${Wd} px: the x is at least 44 px each way to touch`,p.xw+' x '+p.xh)
  await d.ev(`document.getElementById('search-return-btn').focus()`); await key('Tab','Tab',9)
  ok(await d.ev(`document.activeElement&&document.activeElement.id==='search-return-close'`),`${Wd} px: Tab from Return reaches the x`,await d.ev(`document.activeElement&&(document.activeElement.id||document.activeElement.tagName)`))
  const before=JSON.parse(await d.ev(pill))
  if(touch)await tapAt(p.cx,p.cy,true); else {await d.ev(`document.getElementById('search-return-close').focus()`);await key('Enter','Enter',13,'\r')}
  await zz(1000); const after=JSON.parse(await d.ev(pill))
  ok(!after.shown&&Math.abs(after.y-before.y)<1&&after.hash===before.hash,`${Wd} px: ${touch?'a touch on':'Enter on'} the x closes the pill, and the page and the address stay (it does not also return)`,JSON.stringify({before:[before.y,before.hash],after:[after.shown,after.y,after.hash]}))
  ok(after.focus==='Search',`${Wd} px: the focus that was on the x goes to the Search button (CodBM)`,after.focus)
  await d.cmd('Page.reload'); await until(()=>d.ev(`document.readyState==='complete'&&!!document.getElementById('search-return')`),'reloaded'); await zz(1500); const rl=JSON.parse(await d.ev(pill))
  ok(!rl.shown&&rl.hash===after.hash,`${Wd} px: a reload just after the x does not bring the pill back`,JSON.stringify([rl.shown,rl.hash]))
  await d.ev(`history.back()`); await zz(1500); const bk=JSON.parse(await d.ev(pill))
  ok(!bk.shown&&bk.hash!==after.hash&&bk.hash==='#alma-32-21',`${Wd} px: Back then, to #alma-32-21, does not bring the pill back`,JSON.stringify([bk.shown,after.hash+' -> '+bk.hash]))
  await againSearch(); const back=JSON.parse(await d.ev(pill))
  ok(back.shown,`${Wd} px: the next search jump shows it again`,JSON.stringify(back))
  await fromSearch(false); await zz(300); const r=JSON.parse(await d.ev(pill)); await tapAt(r.rx,r.ry,touch)
  const home=await until(async()=>{const h=await d.ev(`location.hash`);return h.startsWith('#alma-32')&&h},'Return to Alma 32').catch(()=>false); await zz(800); const gone=JSON.parse(await d.ev(pill))
  ok(home&&!gone.shown,`${Wd} px: Return still goes back to where the search was made, and the pill goes`,JSON.stringify({hash:home||await d.ev(`location.hash`),shown:gone.shown}))}
 await d.cmd('Emulation.setTouchEmulationEnabled',{enabled:false}); await d.cmd('Emulation.setDeviceMetricsOverride',{width:420,height:860,deviceScaleFactor:1,mobile:true})
 const s2=await fromSearch(true); ok(Math.abs(s2-(await d.ev('verseLine()')))>=200,'a reader who presses a key during the search jump is not pulled back',s2)
 // 3. an ordinary jump still ends at the verse
 await jump('#alma-32-21'); const a=JSON.parse(await d.ev(at('alma','32:21'))||'null')||await settled(d,'alma','32:21'); await zz(1500)
 const a2=JSON.parse(await d.ev(at('alma','32:21'))); ok(Math.abs(a2.top-(await d.ev('verseLine()')))<2,'an ordinary jump ends at the verse',a2.top)
 // 5. F140 (ClAM, Jarom 1:14 at 1280 px): the last verses of a book, at 420 and 1280 px. When the jump is over the next book
 // comes and the verse is at its line; the wheel then reads on into that book. Moroni 10:34 is left out: no book follows
 const chain=`[...document.querySelectorAll('#book-content-container > .book-content')].filter(e=>e.style.display!=='none').map(e=>e.id.slice(5)).join('+')`
 const wheelOn=async(Wd,Hd)=>{for(let i=0;i<4;i++){await d.cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:Wd/2,y:Hd/2,deltaX:0,deltaY:400});await zz(400)}await zz(1500)}
 // CodBM (review of the F140 diff): a jump to Jacob 7:27 asks for Enos, which is held back; a jump to Jarom 1:14 made before
 // Enos comes still brings Omni after Jarom (the request still open for the earlier move held this one back)
 {await d.cmd('Network.enable');await d.cmd('Network.setCacheDisabled',{cacheDisabled:true});await d.cmd('Network.setBypassServiceWorker',{bypass:true})
  slow['/text/enos.html']={q:[],done:false}
  await jump('#jacob-7-27'); await settled(d,'jacob','7:27')
  const asked=await until(()=>reqs.some(x=>x.includes('/text/enos.html')),'Enos asked for').catch(()=>false)
  await d.ev(`location.hash='#jarom-1-14'`); await settled(d,'jarom','1:14')
  const got=await until(async()=>(await d.ev(chain)).includes('jarom+omni'),'Omni after Jarom').catch(()=>false), c1=await d.ev(chain)
  const s=slow['/text/enos.html'];s.done=true;s.q.splice(0).forEach(f=>f())
  ok(asked&&got,'a jump to Jarom 1:14 while Enos, asked for at Jacob 7:27, is still coming: Omni comes after Jarom (CodBM, F140)',JSON.stringify({enosAsked:!!asked,books:c1}))
  await d.cmd('Network.setCacheDisabled',{cacheDisabled:false});await d.cmd('Network.setBypassServiceWorker',{bypass:false})}
 for(const [Wd,Hd] of [[420,860],[1280,800]]){
  await d.cmd('Emulation.setDeviceMetricsOverride',{width:Wd,height:Hd,deviceScaleFactor:1,mobile:Wd<800})
  for(const [b,r,next] of [['jarom','1:14','omni'],['omni','1:30','words-of-mormon'],['alma','63:17','helaman']]){
   await jump('#'+b+'-'+r.replace(':','-')); await settled(d,b,r)
   await until(async()=>(await d.ev(chain)).includes('+'+next),'the next book after the jump',).catch(()=>{})
   await zz(1500); const p=JSON.parse(await d.ev(at(b,r))), line=await d.ev('verseLine()'), y0=await d.ev('scrollY'), c0=await d.ev(chain)
   ok(Math.abs(p.top-line)<2&&c0===b+'+'+next,`${Wd} px: a jump to ${b} ${r} ends at the verse, with ${next} after it (F140)`,JSON.stringify({top:p.top,line,books:c0}))
   await wheelOn(Wd,Hd); const y1=await d.ev('scrollY'), h1=await d.ev('location.hash')
   ok(y1>y0+800&&h1.startsWith('#'+next+'-'),`${Wd} px: the wheel then reads on into ${next} (F140)`,JSON.stringify({y0,y1,hash:h1}))}
  // a key pressed during the jump leaves the page where it is, at the book's end: the next book comes all the same
  await jump('#jarom-1-14')
  await until(async()=>{const x=await d.ev(at('jarom','1:14'));return x&&await d.ev(`!!window._pendingVerseScroll&&scrollY>0`)},'jump under way')
  await d.cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'Shift',code:'ShiftLeft',windowsVirtualKeyCode:16});await d.cmd('Input.dispatchKeyEvent',{type:'keyUp',key:'Shift',code:'ShiftLeft',windowsVirtualKeyCode:16})
  await until(()=>d.ev(`!window._pendingVerseScroll`),'jump over'); await zz(1500)
  const y0=await d.ev('scrollY'); await wheelOn(Wd,Hd); const y1=await d.ev('scrollY'), h1=await d.ev('location.hash')
  ok(y1>y0+800&&h1.startsWith('#omni-'),`${Wd} px: after a key pressed during a jump to Jarom 1:14, the wheel reads on into Omni (F140)`,JSON.stringify({y0,y1,hash:h1,books:await d.ev(chain)}))}
 // text 11 (CodWiki, atu-method reviews/2026-12-28-release-pace/short-run-faults.md): Jacob 7:27, the wheel on into Enos, Enos 1:3
 // by the address, Jarom 1:1 by the address, Back, Back, Forward, Forward (the right arrow moves only within a book, so it is not a way from Enos to Jarom). After each move the verse at the reading line (the
 // first one shown whose bottom is below it) must be the verse expected, with the words the build's own search index gives it:
 // an address alone can name a verse that is not the one shown (moves.mjs checks the address)
 const words=t=>(t.toLowerCase().match(/[a-z]+/g)||[]).join(' ')
 const want=(bk,r)=>{const [c,v]=r.split(':').map(Number),x=si.verses.find(y=>y.b===si.bookIds.indexOf(bk)&&y.c===c&&y.v===v);return x?words(x.t):null}
 const shownNow=`(()=>{const y=verseLine()+2;for(const v of document.querySelectorAll('#book-content-container > .book-content .verse')){const bk=v.closest('.book-content');if(bk.style.display==='none')continue;const r=v.getBoundingClientRect();if(!r.height||r.bottom<=y)continue;const n=v.querySelector('.verse-num'),p=v.querySelector('.line-para');if(!n||!p)continue;const q=p.cloneNode(true);q.querySelectorAll('.swap').forEach(s=>{s.textContent=s.dataset.orig||s.textContent});return JSON.stringify({b:bk.id.slice(5),r:n.textContent.trim(),t:q.textContent,top:Math.round(r.top),hash:location.hash,pending:!!window._pendingVerseScroll})}return null})()`
 const shown=async()=>JSON.parse(await d.ev(shownNow)||'null')
 const calmShown=async(n)=>{let last=null,same=0;return until(async()=>{const y=await shown();if(!y)return 0;const k=y.b+' '+y.r+' '+y.top;if(k===last&&!y.pending)same++;else same=0;last=k;return same>=6&&y},n).catch(()=>null)}
 // waits until the verse expected is shown (or 20 s), then until all is still, and reads it
 const reach=async(bk,r,n)=>{await until(async()=>{const y=await shown();return y&&y.b===bk&&y.r===r},n).catch(()=>{});await zz(300);return calmShown(n)}
 const isShown=(Wd,s,bk,r,name)=>{const w=want(bk,r);ok(!!(s&&w&&s.b===bk&&s.r===r&&words(s.t)===w),`${Wd} px, Jacob to Jarom and back: ${name}: ${bk} ${r} shown, with its words`,JSON.stringify(s&&{b:s.b,r:s.r,hash:s.hash,top:s.top,start:s.t.slice(0,40)}))}
 for(const [Wd,Hd] of [[420,860],[1280,800]]){
  await d.cmd('Emulation.setDeviceMetricsOverride',{width:Wd,height:Hd,deviceScaleFactor:1,mobile:Wd<800})
  // a fresh history for each width: Chrome keeps about 50 entries in a tab and drops the oldest when full, and the
  // rounds before this one (F180 added one) filled it, so Back again left the page (ClWiki, 2026-12-30)
  await d.cmd('Page.resetNavigationHistory')
  await jump('#jacob-7-27'); await settled(d,'jacob','7:27'); isShown(Wd,await calmShown('Jacob 7:27'),'jacob','7:27','the address #jacob-7-27')
  await until(async()=>(await d.ev(chain)).includes('jacob+enos'),'Enos after Jacob').catch(()=>{})
  // 40 px a turn of the wheel, so no verse of Enos is passed over unseen
  let first=null;for(let i=0;i<150&&!first;i++){await d.cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:Wd/2,y:Hd/2,deltaX:0,deltaY:40});await zz(120);const x=await shown();if(x&&x.b==='enos')first=x}
  const left=await calmShown('read on into Enos'); isShown(Wd,left,'enos','1:1','the wheel from Jacob 7:27 on into Enos')
  ok(!!(first&&first.r==='1:1'),`${Wd} px, Jacob to Jarom and back: the first verse of Enos the wheel brings to the line is 1:1`,JSON.stringify(first&&{r:first.r,hash:first.hash}))
  await d.ev(`location.hash='#enos-1-3'`); await settled(d,'enos','1:3'); isShown(Wd,await calmShown('Enos 1:3'),'enos','1:3','the address #enos-1-3')
  await d.ev(`location.hash='#jarom-1-1'`); isShown(Wd,await reach('jarom','1:1','Jarom 1:1'),'jarom','1:1','the address #jarom-1-1')
  await d.ev('history.back()'); isShown(Wd,await reach('enos','1:3','Back'),'enos','1:3','Back')
  const lb=left?left.b:'enos', lr=left?left.r:'1:1'
  await d.ev('history.back()'); isShown(Wd,await reach(lb,lr,'Back again'),lb,lr,'Back again, to the verse left')
  console.log(`     ${Wd} px: history entries after Back again: ${(await d.cmd('Page.getNavigationHistory')).entries.length}`)
  await d.ev('history.forward()'); isShown(Wd,await reach('enos','1:3','Forward'),'enos','1:3','Forward')
  await d.ev('history.forward()'); isShown(Wd,await reach('jarom','1:1','Forward again'),'jarom','1:1','Forward again')}
 console.log('script errors:',[...new Set(errors)].join(' / ')||'none'); if(errors.length)fail++
 console.log(fail?fail+' FAILED':'all passed')
}catch(e){fail++;console.log('STOPPED',e.message)}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(fail?1:0)}
