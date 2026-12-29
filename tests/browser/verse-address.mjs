// The address after a jump to a verse (F48) and Back and Forward after it (F49). node verse-address.mjs <work> [site folder, default site-new]
// F48: the first verse of a chapter, reached by the chapter grid, by a search result and by a typed address, must keep its
// chapter in the address and the top bar after a 1 px scroll and after each change of view (Lines, Modern), at 764 and
// 420 px; a real scroll back into the chapter before must change the name. F49: after a typed address, a verse-menu jump,
// a search result and a chapter link, Back must return to where the reader was and Forward to the jump; Back after a jump
// and then a 1 px scroll must not undo either. Fails on 9d1ddb9 (both faults), passes on the build that fixes them.
// The review of 942c8d3 (ClWiki, 2026-12-23) found five things worse than 9d1ddb9 and the upward case; each has a case
// here, under "after the review": a 1 px scroll up from the first verse; Home, a search result, Back; the front page
// reloaded; Next, a scroll back into the chapter, Back; Back before a slow book arrives; a second move just after a typed
// address (F52). They fail on 942c8d3.
// The review of 6e94013 (F66) found two more, both with a book's text arriving late; their cases are under "late text":
// Next, the right arrow key and a swipe while the book asked for is still arriving, after a jump (warm) and from a page
// just opened (cold); a second typed address while the first one's book arrives; Back twice while a book arrives.
// They fail on 6e94013.
// The review of e507f2f (F75, F76): Home or the introductions and then Back left the reader holding no entry, so the next
// verse wrote no address; "Back to reading" after a late book showed an empty page; on the front page the right arrow key
// and a swipe opened 1 Nephi 2 with no text. Their cases are named F75 and F76; tests/browser/moves.mjs runs every short
// sequence of such moves. They fail on e507f2f (F76 on 9d1ddb9 too).
// The review of 39d7968 (F79): a "?" in the address, then Home and Back, left no address written; a second chapter of a book
// still arriving, its download coming first, left a blank page; a held arrow key stopped the address for good. Cases named
// F79; they fail on 67ea8e8.
// The review of d996556 (ClWiki's and ClAM's, F81, F83): the introductions' Back, after a book that came late, went to its
// chapter 1, not the verse asked for; a "?" in the address, two verses, Home and Back left no address written for good, the
// "?" part and the hash both changed and Chrome sends no hashchange then. Cases named F81 and F83; they fail on d996556.
// F84 (ClAM's mixed walks): the book before, asked for by endless scroll at the top of a book, came late after another book
// was chosen and was shown above it, so the address named the wrong book and the arrow keys did nothing. Case named F84.
// Release 12-31 (each fails on 83cc8dc, tests/evidence/release-1231/): F82, a copy of a verse with no height earlier in
// the page was the verse a jump went to; F61 3b, Back after a typed address went to where the page opened, not the verse
// being read; F61 4, keys typed just after search opens were lost; F138, a wheel scroll while the book above came late
// was undone when that book was put in front. CodBM's NO on d2fb3ef added three, each failing on 4659c84 or a plant:
// F61 3b with the wheel while a jump settles, and in a chapter whose opening is above its verse 1 (Isaiah notes); F138
// with the book above loaded before and hidden, Chrome's scroll anchoring off as Safari has none. CodBM's NO on 4eb4f77:
// a key in the search box is not the reader's scroll (fails on 4eb4f77).
import {spawn} from 'node:child_process'; import {mkdtempSync,rmSync,readFileSync,existsSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {tmpdir} from 'node:os'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const R=join(process.argv[2],process.argv[3]||'site-new'); const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}
let slow=null   // {path, ms}: that file is sent late; ms a list: each request takes the next delay (the last one stays)
// slow.nostore: that file is sent with Cache-Control: no-store, which the browser may not keep or share (F82)
// slow.body: the headers go at once and only the text is late (Chrome holds a second request for a file until the first one's
// headers come, so only then can a later download finish first: the review of 39d7968, F79)
const srv=http.createServer(async(q,r)=>{const path=decodeURIComponent(new URL(q.url,'http://x').pathname);const late=slow&&path===slow.path?(Array.isArray(slow.ms)?(slow.ms.length>1?slow.ms.shift():slow.ms[0]):slow.ms):0,body=slow&&slow.body;if(late&&!body)await zz(late);let f=join(R,path);try{if(statSync(f).isDirectory())f=join(f,'index.html');const b=readFileSync(f);r.writeHead(200,{'Content-Type':T[extname(f)]||'text/plain',...(late&&slow.nostore?{'Cache-Control':'no-store'}:{})});if(late&&body){r.flushHeaders();await zz(late)}r.end(b)}catch{r.writeHead(404);r.end()}})
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const B=`http://127.0.0.1:${srv.address().port}/`
let fail=0; const ok=(c,t,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+t+(x!==''?' | '+x:''))}
const chrome=process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'
async function browser(W,body){
 const dir=mkdtempSync(join(tmpdir(),'va-'))
 const ch=spawn(chrome,['--headless=new','--no-first-run','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
 const until=async(f,n)=>{for(let i=0;i<400;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+n)}
 try{
  const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0],'port')
  const t=await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(); const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r)
  let id=0; const w={}; ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result||{});delete w[d.id]}}
  // a reply that never comes is an error with its command, not a wait for ever
  const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
  const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
  await cmd('Page.enable'); await cmd('Runtime.enable')
  await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:W<600?860:900,deviceScaleFactor:1,mobile:W<600})
  const st=`JSON.stringify({len:history.length,hash:location.hash,bar:document.getElementById('topbar-chap').textContent,at:document.elementFromPoint(innerWidth/2,(window.verseLine?verseLine():72)+38)?.closest('.verse')?.querySelector('.verse-num')?.textContent?.trim()||null,pending:!!window._pendingVerseScroll})`
  const calm=async n=>{let last=null,same=0;return JSON.parse(await until(async()=>{const s=await ev(st);if(s===last)same++;else same=0;last=s;return same>=12&&!JSON.parse(s).pending&&s},n))}
  const box=async sel=>JSON.parse(await ev(`(()=>{const e=${sel};if(!e)return null;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2})})()`)||'null')
  const click=async(sel,name)=>{const b=await until(()=>box(sel),name);for(const type of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type,x:b.x,y:b.y,button:'left',clickCount:1})}
  // the page at the front, once; the next open is by its address, after about:blank has finished loading
  const open=async(hash='')=>{await cmd('Page.navigate',{url:'about:blank'});await until(()=>ev(`location.href==='about:blank'&&document.readyState==='complete'`),'blank');await cmd('Page.navigate',{url:B+hash});await until(()=>ev(`document.readyState==='complete'&&!!window.bookMeta`),'page');await zz(800)}
  await body({ev,calm,click,open,until,cmd})
 }catch(e){fail++;console.log('STOPPED '+W+' px: '+e.message)}
 finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
}
const in32=s=>(s.hash==='#alma-32'||s.hash==='#alma-32-1')&&s.bar==='32'
// ONLY=<words>|<words>|... runs the cases whose name has any of them (| between, as names have commas; F48's ways are
// named "F48 <way>", F49's jumps "F49 <jump>"); WIDTHS=764 one width (for finding a fault, not for a verdict)
const only=(process.env.ONLY||'').split('|'), has=n=>only.some(o=>n.includes(o)), widths=(process.env.WIDTHS||'764,420').split(',').map(Number)
for(const W of widths){
 // F48: three ways to the first verse of Alma 32
 const ways={
  'the chapter grid':async({click})=>{await click(`document.querySelector('#landing-books .landing-book[data-book=alma]')`,'Alma');await zz(400);await click(`[...document.querySelectorAll('#landing-expand-alma .picker-ch')].find(e=>e.textContent.trim()==='32')`,'chapter 32');await zz(500);await click(`[...document.querySelectorAll('#verse-popover-grid .verse-popover-num')].find(e=>e.textContent.trim()==='1')`,'verse 1')},
  'a search result':async({ev,click,until})=>{await ev(`openSearch()`);await zz(400);await ev(`(()=>{const i=document.getElementById('search-input');i.value='entering into their synagogues';i.dispatchEvent(new Event('input'))})()`);await until(()=>ev(`[...document.querySelectorAll('.search-result-ref span:first-child')].some(e=>e.textContent==='Alma 32:1')`),'search hit Alma 32:1');await click(`[...document.querySelectorAll('.search-result-ref span:first-child')].find(e=>e.textContent==='Alma 32:1').closest('.search-result')`,'result')},
  'a typed address':async({ev})=>{await ev(`location.hash='#alma-32-1'`)},
 }
 for(const [way,go] of Object.entries(ways).filter(([n])=>has('F48 '+n))) await browser(W,async t=>{
  await t.open(); await go(t); const a=await t.calm('after '+way)
  ok(in32(a)&&a.at==='32:1',`${W} px, Alma 32:1 by ${way}: the address and bar name chapter 32`,JSON.stringify(a))
  await t.ev('window.scrollBy(0,-1)'); const u=await t.calm('1 px up'); ok(in32(u),`${W} px, by ${way}, then a 1 px scroll up: still chapter 32 (after the review)`,JSON.stringify(u))
  await t.ev('window.scrollBy(0,2)'); const b=await t.calm('1 px'); ok(in32(b),`${W} px, by ${way}, then a 1 px scroll: still chapter 32`,JSON.stringify(b))
  for(const [view,id] of [['Lines off','lines-pill'],['Lines on','lines-pill'],['Modern on','aid-pill'],['Modern off','aid-pill']]){
   await t.ev(`document.getElementById('${id}').click()`); const c=await t.calm(view); ok(in32(c)&&c.at==='32:1',`${W} px, by ${way}, then ${view}: chapter 32, 32:1 in place`,JSON.stringify(c))}
  await t.ev('window.scrollBy(0,-160)'); const d=await t.calm('back into 31'); ok(d.hash==='#alma-31'&&d.bar==='31',`${W} px, by ${way}, then a real scroll back into Alma 31: the name changes to 31`,JSON.stringify(d))
 })
 // F49: Back and Forward after each kind of jump, from Ether 8:13 opened by its address
 const jumps={
  'a typed address':[async({ev})=>{await ev(`location.hash='#2nephi-25-23'`)},'25:23','#2nephi-25-23'],
  'a verse-menu jump':[async({click,ev})=>{await ev(`openNavPanel()`);await zz(450);await ev(`document.querySelector('.nav-book-row[data-book=mosiah]').click()`);await zz(400);await ev(`document.querySelectorAll('#nav-ch-grid-mosiah .nav-ch')[4].click()`);await zz(500);await click(`[...document.querySelectorAll('#verse-popover-grid .verse-popover-num')].find(e=>e.textContent.trim()==='3')`,'Mosiah 5:3')},'5:3','#mosiah-5-3'],
  'a search result':[async({ev,click,until})=>{await ev(`openSearch()`);await zz(400);await ev(`(()=>{const i=document.getElementById('search-input');i.value='kinsfolks';i.dispatchEvent(new Event('input'))})()`);await until(()=>ev(`[...document.querySelectorAll('.search-result-ref span:first-child')].some(e=>e.textContent==='Alma 10:11')`),'search hit Alma 10:11');await click(`[...document.querySelectorAll('.search-result-ref span:first-child')].find(e=>e.textContent==='Alma 10:11').closest('.search-result')`,'result')},'10:11','#alma-10-11'],
  'a chapter link':[async({ev})=>{await ev(`location.hash='#helaman-9'`)},null,'#helaman-9'],
 }
 for(const [kind,[go,where,hash]] of Object.entries(jumps).filter(([n])=>has('F49 '+n))) await browser(W,async t=>{
  await t.open('#ether-8-13'); const a=await t.calm('Ether 8:13'); ok(a.at==='8:13',`${W} px, Ether 8:13 opened by its address`,JSON.stringify(a))
  await go(t); const b=await t.calm('after '+kind); ok((where===null||b.at===where)&&b.hash===hash,`${W} px, ${kind}: ${where?'at '+where+', ':''}address ${hash}`,JSON.stringify(b))
  await t.ev('history.back()'); const c=await t.calm('back'); ok(c.at==='8:13'&&/^#ether-8/.test(c.hash),`${W} px, ${kind}, Back: Ether 8:13 again`,JSON.stringify(c))
  await t.ev('history.forward()'); const d=await t.calm('forward'); ok((where===null||d.at===where)&&d.hash===hash,`${W} px, ${kind}, Forward: ${hash} again`,JSON.stringify(d))
  await t.ev('history.back()'); await t.calm('back again'); await t.ev('window.scrollBy(0,1)'); const e=await t.calm('back then 1 px'); ok(e.at==='8:13'&&/^#ether-8/.test(e.hash)&&e.bar==='8',`${W} px, ${kind}, Back and then a 1 px scroll: still Ether 8`,JSON.stringify(e))
 })
// late text (the review of 6e94013, F66): one book's file is sent late
const press={
 'Next':t=>t.ev('floatNavNext()'),
 'the right arrow key':async t=>{for(const type of ['keyDown','keyUp'])await t.cmd('Input.dispatchKeyEvent',{type,key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39})},
 'a swipe':t=>t.ev(`(()=>{const el=document.getElementById('book-content-container'),at=x=>new Touch({identifier:1,target:el,clientX:x,clientY:400});el.dispatchEvent(new TouchEvent('touchstart',{touches:[at(300)],changedTouches:[at(300)],bubbles:true}));el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[at(150)],bubbles:true}))})()`),
}
const text=b=>`!!document.querySelector('#book-${b}:not(.load-message) .verse')&&getComputedStyle(document.getElementById('book-${b}')).display==='block'`
function late(){const c={}
 for(const [how,go] of Object.entries(press)){
  c[`late text: a verse-menu jump, then ${how} before the book arrives`]=async t=>{
   await t.open('#alma-32-5'); await t.calm('Alma 32:5'); slow={path:'/text/ether.html',ms:2000}
   try{await t.ev(`openNavPanel();showVersePopover('ether',8);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[12].click()`); await zz(600); await go(t); await zz(2500)
    const a=await t.calm('Ether came'); ok(a.at==='8:13'&&a.hash==='#ether-8-13'&&await t.ev(text('ether')),`${W} px, a jump to Ether 8:13 whose text is 2 s late, ${how} after 0.6 s: Ether 8:13, with its text`,JSON.stringify(a))
   }finally{slow=null}}
  c[`late text: a page just opened, then ${how} before the book arrives`]=async t=>{
   slow={path:'/text/alma.html',ms:2500}
   try{await t.open('#alma-32-5'); await go(t); await zz(2500)
    const a=await t.calm('Alma came'); ok(a.at==='32:5'&&a.hash==='#alma-32-5'&&await t.ev(text('alma')),`${W} px, #alma-32-5 opened, its text 2.5 s late, ${how} before it: Alma 32:5, with its text`,JSON.stringify(a))
   }finally{slow=null}}
 }
 c['late text: a second typed address while the first one\'s book arrives']=async t=>{
  await t.open('#enos-1-5'); await t.calm('Enos 1:5'); slow={path:'/text/alma.html',ms:1000}
  try{await t.cmd('Page.navigate',{url:B+'#alma-40-5'}); await zz(1150); slow=null; await t.cmd('Page.navigate',{url:B+'#ether-12-27'}); await zz(1500)
   const a=await t.calm('Ether'); ok(a.at==='12:27'&&a.hash==='#ether-12-27',`${W} px, #alma-40-5 typed (its text 1 s late), #ether-12-27 typed 1.15 s later: Ether 12:27`,JSON.stringify(a))
   await t.ev('history.back()'); const b=await t.calm('back'); ok(b.hash==='#alma-40-5'&&b.at==='40:5',`${W} px, then Back: Alma 40:5`,JSON.stringify(b))
   await t.ev('history.back()'); const d=await t.calm('back again'); ok(d.hash==='#enos-1-5',`${W} px, then Back again: Enos 1:5`,JSON.stringify(d))
  }finally{slow=null}}
 c['late text: Back twice while a book arrives']=async t=>{
  await t.open('#enos-1-5'); await t.calm('Enos 1:5')
  for(const [b,ch,v] of [['alma',32,21],['ether',12,27]]){await t.ev(`openNavPanel();showVersePopover('${b}',${ch});document.querySelectorAll('#verse-popover-grid .verse-popover-num')[${v-1}].click()`); await t.calm(b)}
  await t.cmd('Page.reload'); await zz(300); await t.until(()=>t.ev(`document.readyState==='complete'&&!!window.bookMeta`),'reloaded'); await t.calm('Ether again')
  slow={path:'/text/alma.html',ms:1500}
  try{await t.ev('history.back()'); await zz(150); await t.ev('history.back()'); await zz(2500)
   const a=await t.calm('after'); ok(a.hash==='#enos-1-5'&&a.at==='1:5',`${W} px, reloaded at Ether 12:27, Back, and Back again 150 ms later while Alma's text is late: Enos 1:5, the entry kept`,JSON.stringify(a))
   await t.ev('history.forward()'); const b=await t.calm('forward'); ok(b.hash==='#alma-32-21',`${W} px, then Forward: Alma 32:21`,JSON.stringify(b))
  }finally{slow=null}}
 return c}
// after the review of 942c8d3
 const home=`JSON.stringify({home:document.body.classList.contains('welcome-active'),hash:location.hash,y:Math.round(scrollY)})`
 const review={
  'Home, a search result, Back':async t=>{
   await t.open(); await t.ev(`openSearch()`);await zz(400);await t.ev(`(()=>{const i=document.getElementById('search-input');i.value='kinsfolks';i.dispatchEvent(new Event('input'))})()`);await t.until(()=>t.ev(`[...document.querySelectorAll('.search-result-ref span:first-child')].some(e=>e.textContent==='Alma 10:11')`),'search hit Alma 10:11');await t.click(`[...document.querySelectorAll('.search-result-ref span:first-child')].find(e=>e.textContent==='Alma 10:11').closest('.search-result')`,'result')
   const a=await t.calm('result'); ok(a.at==='10:11'&&a.hash==='#alma-10-11',`${W} px, Home, a search result: Alma 10:11`,JSON.stringify(a))
   await t.ev('history.back()'); await zz(800); const b=JSON.parse(await t.ev(home)); ok(b.home&&b.hash==='',`${W} px, Home, a search result, Back: the front page`,JSON.stringify(b))
   await t.ev('history.forward()'); const c=await t.calm('forward'); ok(c.at==='10:11'&&c.hash==='#alma-10-11',`${W} px, then Forward: Alma 10:11 again`,JSON.stringify(c))},
  'the front page reloaded':async t=>{
   await t.cmd('Emulation.setDeviceMetricsOverride',{width:W,height:400,deviceScaleFactor:1,mobile:W<600})
   await t.open(); await t.ev('scrollTo(0,300)'); await zz(400); await t.cmd('Page.reload'); await zz(300); await t.until(()=>t.ev(`document.readyState==='complete'&&!!window.bookMeta`),'reloaded'); await zz(1200)
   const a=JSON.parse(await t.ev(home)); ok(a.home&&Math.abs(a.y-300)<=2,`${W}x400, the front page scrolled 300 px and reloaded: still 300 px down`,JSON.stringify(a))},
  'Next, a scroll back, Back':async t=>{
   await t.open('#alma-32'); await t.calm('Alma 32'); await t.ev('floatNavNext()'); const a=await t.calm('Next'); ok(a.hash==='#alma-33'&&a.bar==='33',`${W} px, Alma 32, Next: Alma 33`,JSON.stringify(a))
   await t.ev(`(()=>{for(const n of document.querySelectorAll('#book-alma .verse-num'))if(n.textContent.trim()==='32:20'){scrollTo(0,n.closest('.verse').getBoundingClientRect().top+scrollY-80);return}})()`); const b=await t.calm('into 32'); ok(b.hash==='#alma-32',`${W} px, then a scroll back into Alma 32: the address says so`,JSON.stringify(b))
   const y=await t.ev('scrollY'); await t.ev('history.back()'); const c=await t.calm('back'); ok(c.at==='32:1'&&c.hash==='#alma-32-1'&&await t.ev('scrollY')!==y,`${W} px, then Back: Alma 32:1, where the reader was before Next`,JSON.stringify(c))},
  'Back before a slow book arrives':async t=>{
   slow={path:'/text/ether.html',ms:2500}
   try{
    await t.open('#enos-1'); await t.calm('Enos 1'); await t.ev(`location.hash='#enos-1-9'`); await t.calm('Enos 1:9')
    await t.ev(`openNavPanel();showVersePopover('ether',8);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[12].click()`); await zz(300); await t.ev('history.back()')
    await zz(3500); const a=await t.calm('after Ether came'); const shown=await t.ev(`getComputedStyle(document.getElementById('book-ether')||document.body).display!=='block'||!document.getElementById('book-ether')`)
    ok(a.hash==='#enos-1'&&a.bar==='1'&&shown,`${W} px, a verse-menu jump to a book that is slow, Back before it comes: Enos, and Ether neither shown nor written over the entry`,JSON.stringify(a))
   }finally{slow=null}},
  ...late(),
  // F82 (the review of 43d9dc3): a verse chosen while its book is still coming, then another verse of that book 0.6 s
  // later; the book, sent no-store, is downloaded twice. The jump took a verse of the first copy, kept hidden, and ended
  // at the top of the chapter (1 of 5 right). Since F79 the first copy is kept and shown, and live 83cc8dc is right in
  // 20 of 20 tries; one try stays, and the next case holds the cause: a verse with no height is not the verse
  'F82: a hidden copy of a verse earlier in the page':async t=>{
   await t.open('#alma-32-21'); await t.calm('Alma 32:21')
   await t.ev(`(()=>{const v=[...document.querySelectorAll('#book-alma .verse-num')].find(e=>e.textContent.trim()==='30:5').closest('.verse'),c=v.cloneNode(true);c.style.display='none';document.querySelector('#book-alma .chapter-content').before(c)})()`)
   await t.ev(`openNavPanel();showVersePopover('alma',30);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[4].click()`)
   const a=await t.calm('Alma 30:5'); ok(a.at==='30:5'&&a.hash==='#alma-30-5',`${W} px, a hidden copy of Alma 30:5 at the head of Alma, then Alma 30:5 from the verse menu: Alma 30:5 on screen`,JSON.stringify(a))},
  ...Object.fromEntries([1].map(n=>[`F82: a second verse 0.6 s after the first while the book comes twice, try ${n}`,async t=>{
   await t.open('#enos-1-5'); await t.calm('Enos 1:5'); slow={path:'/text/alma.html',ms:1500,body:true,nostore:true}
   try{const menu=(c,v)=>t.ev(`openNavPanel();showVersePopover('alma',${c});document.querySelectorAll('#verse-popover-grid .verse-popover-num')[${v-1}].click()`)
    await menu(32,21); await zz(600); await menu(30,5); await zz(3500)
    const a=await t.calm('Alma came'); ok(a.at==='30:5'&&a.hash==='#alma-30-5',`${W} px, Alma 32:21 chosen while Alma comes (1.5 s, no-store), Alma 30:5 0.6 s later: Alma 30:5, try ${n}`,JSON.stringify(a))
   }finally{slow=null}}])),
  'a second move just after a typed address':async t=>{
   await t.open('#ether-8-13'); await t.calm('Ether 8:13'); const n0=await t.ev('history.length')
   await t.ev(`location.hash='#alma-40-5'`); await zz(100); await t.ev(`switchBook('moroni',10)`); const a=await t.calm('Moroni 10')
   ok(a.hash==='#moroni-10'&&a.len===n0+2,`${W} px, a typed address and 100 ms later another book: two entries`,JSON.stringify(a))
   await t.ev('history.back()'); const b=await t.calm('back'); ok(/^#alma-40/.test(b.hash)&&b.bar==='40',`${W} px, then Back: Alma 40, the typed address (F52)`,JSON.stringify(b))
   await t.ev('history.back()'); const c=await t.calm('back again'); ok(/^#ether-8/.test(c.hash),`${W} px, then Back again: Ether 8`,JSON.stringify(c))},
  // the review of e507f2f (F75, F76)
  'F75: the front page, a book, Home, Back, another verse':async t=>{
   const menu=(b,c,v)=>t.ev(`openNavPanel();showVersePopover('${b}',${c});document.querySelectorAll('#verse-popover-grid .verse-popover-num')[${v-1}].click()`)
   await t.open(); await zz(500); await menu('alma',5,1); await t.calm('Alma 5:1'); await t.ev('showWelcome()'); await zz(600); await t.ev('history.back()'); await zz(900)
   const n0=await t.ev('history.length'); await menu('ether',3,4); const a=await t.calm('Ether 3:4')
   ok(a.hash==='#ether-3-4'&&a.at==='3:4'&&a.len===n0,`${W} px, the front page, Alma 5:1, Home, Back, Ether 3:4: its address, in a new entry`,JSON.stringify(a))
   await t.cmd('Page.reload'); await zz(300); await t.until(()=>t.ev(`document.readyState==='complete'&&!!window.bookMeta`),'reloaded'); const b=await t.calm('reloaded')
   ok(b.hash==='#ether-3-4'&&b.at==='3:4',`${W} px, then a reload: still Ether 3:4`,JSON.stringify(b))},
  'F75: Intro, Read Enos, Intro, Back, Read Ether':async t=>{
   const intro=b=>t.ev(`openNavPanel();document.querySelector('#nav-ch-grid-${b} .nav-ch-intro').click()`), read=b=>t.ev(`document.querySelector('#intro-${b} .nav-intro-read-btn').click()`)
   await t.open(); await zz(500); await intro('enos'); await zz(500); await read('enos'); await t.calm('Enos'); await intro('ether'); await zz(500); await t.ev('history.back()'); await zz(900)
   await read('ether'); const a=await t.calm('Ether')
   ok(/^#ether-1/.test(a.hash)&&a.bar==='1',`${W} px, Intro, Read Enos, Intro, Back, Read Ether: Ether's address`,JSON.stringify(a))},
  'F75: a book 3.8 s late, Home, About, Back to reading':async t=>{
   await t.open(); await zz(500); slow={path:'/text/ether.html',ms:3800}
   try{await t.ev(`openNavPanel();showVersePopover('ether',3);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[5].click()`); await zz(300)
    await t.ev('showWelcome()'); await zz(300); await t.ev(`[...document.querySelectorAll('#landing .landing-link')].find(a=>/about the features/.test(a.textContent)).click()`); await zz(4500)
    await t.ev(`document.querySelector('#about-page .about-back-link').click()`); const a=await t.calm('back to reading')
    const n=await t.ev(`[...document.querySelectorAll('#book-ether .verse')].filter(v=>v.getBoundingClientRect().height).length`)
    ok(n>0&&/^#ether-3/.test(a.hash)&&a.bar==='3',`${W} px, Ether 3:6 asked for with its text 3.8 s late, Home, About, Back to reading after it came: Ether 3, with its text`,JSON.stringify(a)+' verses '+n)
   }finally{slow=null}},
  'F76: on the front page, the right arrow key and a swipe do nothing':async t=>{
   await t.open(); await zz(700)
   for(const type of ['keyDown','keyUp'])await t.cmd('Input.dispatchKeyEvent',{type,key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39}); await zz(1000)
   const a=JSON.parse(await t.ev(home)); ok(a.home&&a.hash==='',`${W} px, the front page, the right arrow key: still the front page`,JSON.stringify(a))
   await t.ev(`(()=>{const el=document.elementFromPoint(200,400),at=x=>new Touch({identifier:1,target:el,clientX:x,clientY:400});el.dispatchEvent(new TouchEvent('touchstart',{touches:[at(300)],changedTouches:[at(300)],bubbles:true}));el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[at(60)],bubbles:true}))})()`); await zz(1000)
   const b=JSON.parse(await t.ev(home)); ok(b.home&&b.hash==='',`${W} px, the front page, a swipe to the left: still the front page`,JSON.stringify(b))},
  // the review of 39d7968 (F79)
  'F79: a "?" in the address, a book, Home, Back, another verse':async t=>{
   const menu=(b,c,v)=>t.ev(`openNavPanel();showVersePopover('${b}',${c});document.querySelectorAll('#verse-popover-grid .verse-popover-num')[${v-1}].click()`)
   await t.open('?fbclid=abc'); await zz(500); await menu('alma',5,3); await t.calm('Alma 5:3'); await t.ev('showWelcome()'); await zz(600); await t.ev('history.back()'); await zz(900)
   await menu('ether',3,4); const a=await t.calm('Ether 3:4')
   ok(a.hash==='#ether-3-4'&&a.at==='3:4',`${W} px, the front page opened as /?fbclid=abc, Alma 5:3, Home, Back, Ether 3:4: its address`,JSON.stringify(a))
   await t.cmd('Page.reload'); await zz(300); await t.until(()=>t.ev(`document.readyState==='complete'&&!!window.bookMeta`),'reloaded'); const b=await t.calm('reloaded')
   ok(b.hash==='#ether-3-4'&&b.at==='3:4',`${W} px, then a reload: still Ether 3:4`,JSON.stringify(b))},
  'F79: two chapters of a book still arriving, the later download first':async t=>{
   const pick=c=>t.ev(`openNavPanel();showVersePopover('alma',${c});document.getElementById('verse-popover-title').click()`)
   await t.open('#enos-1-5'); await t.calm('Enos 1:5'); slow={path:'/text/alma.html',ms:[2500,200],body:true}
   try{await pick(3); await zz(700); await pick(5); await zz(3000); const a=await t.calm('Alma 5')
    const n=await t.ev(`[...document.querySelectorAll('#book-alma .verse')].filter(v=>v.getBoundingClientRect().height).length`)
    ok(n>0&&/^#alma-5/.test(a.hash)&&a.bar==='5',`${W} px, Alma 3 chosen (its text 2.5 s late), Alma 5 0.7 s later (0.2 s): Alma 5, with its text`,JSON.stringify(a)+' verses '+n)
   }finally{slow=null}},
  // the review of d996556 (F81, F83, F84)
  'F83: a "?" in the address, two verses, Home, Back, another verse':async t=>{
   const menu=(b,c,v)=>t.ev(`openNavPanel();showVersePopover('${b}',${c});document.querySelectorAll('#verse-popover-grid .verse-popover-num')[${v-1}].click()`)
   await t.open('?fbclid=abc'); await zz(500); await menu('alma',5,3); await t.calm('Alma 5:3'); await menu('ether',3,4); await t.calm('Ether 3:4')
   await t.ev('showWelcome()'); await zz(600); await t.ev('history.back()'); const a=await t.calm('back')
   ok(/^#alma-5/.test(a.hash)&&a.at==='5:3',`${W} px, the front page opened as /?fbclid=abc, Alma 5:3, Ether 3:4, Home, Back: Alma 5:3`,JSON.stringify(a))
   await menu('moroni',10,4); const b=await t.calm('Moroni 10:4')
   ok(b.hash==='#moroni-10-4'&&b.at==='10:4',`${W} px, then Moroni 10:4: its address`,JSON.stringify(b))},
  'F81: a book late, an introduction, its Back after the book came':async t=>{
   await t.open('#alma-5-3'); await t.calm('Alma 5:3'); slow={path:'/text/ether.html',ms:3000}
   try{await t.ev(`openNavPanel();showVersePopover('ether',3);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[3].click()`); await zz(200)
    await t.ev(`openNavPanel();document.querySelector('#nav-ch-grid-omni .nav-ch-intro').click()`); await zz(3500)
    await t.ev(`document.querySelector('.nav-intro-back').click()`); const a=await t.calm('intro Back')
    const n=await t.ev(`[...document.querySelectorAll('#book-ether .verse')].filter(v=>v.getBoundingClientRect().height).length`)
    ok(/^#ether-3/.test(a.hash)&&a.at==='3:4'&&n>0,`${W} px, at Alma 5:3, Ether 3:4 asked for (its text 3 s late), Omni's introduction, its Back after Ether came: Ether 3:4`,JSON.stringify(a)+' verses '+n)
   }finally{slow=null}},
  'F84: the book before asked for by scrolling, late, and another book chosen meanwhile':async t=>{
   slow={path:'/text/alma.html',ms:[3000],body:true}
   try{await t.open('#helaman-1'); await t.calm('Helaman 1'); await t.ev('scrollBy(0,-1);scrollBy(0,1)'); await zz(300)
    await t.ev(`openNavPanel();showVersePopover('ether',3);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[3].click()`); await t.calm('Ether 3:4'); await zz(3500)
    const a=await t.calm('Alma came'), alma=await t.ev(`(()=>{const b=document.getElementById('book-alma');return b?b.style.display||'shown':'absent'})()`)
    ok(a.hash==='#ether-3-4'&&a.at==='3:4'&&a.bar==='3'&&alma!=='block'&&alma!=='shown',`${W} px, at Helaman 1, Alma asked for by a scroll (its text 3 s late), Ether 3:4 chosen: Ether 3:4, Alma not shown above it`,JSON.stringify(a)+' alma '+alma)
    for(const type of ['keyDown','keyUp'])await t.cmd('Input.dispatchKeyEvent',{type,key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39}); const b=await t.calm('Right')
    ok(/^#ether-4/.test(b.hash)&&b.bar==='4',`${W} px, then the right arrow key: Ether 4`,JSON.stringify(b))
   }finally{slow=null}},
  'F79: a held arrow key, then another verse':async t=>{
   const hold=async(key,code,n)=>{for(let i=0;i<n;i++){await t.cmd('Input.dispatchKeyEvent',{type:'keyDown',key,code:key,windowsVirtualKeyCode:code,autoRepeat:i>0});await zz(33)}await t.cmd('Input.dispatchKeyEvent',{type:'keyUp',key,code:key,windowsVirtualKeyCode:code})}
   await t.open('#alma-1'); await t.calm('Alma 1'); await hold('ArrowRight',39,40); await hold('ArrowLeft',37,40); await zz(11000)
   await t.ev(`openNavPanel();showVersePopover('ether',3);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[3].click()`); const a=await t.calm('Ether 3:4')
   ok(a.hash==='#ether-3-4'&&a.at==='3:4',`${W} px, Alma 1, Right held for 40 chapters, Left for 40, 11 s, Ether 3:4: its address`,JSON.stringify(a))},
 }
 for(const [name,go] of Object.entries(review).filter(([n])=>has(n))) await browser(W,go)
 // F61 (ClWiki's review of 942c8d3; ClBM's probe atu-builds/reader-preview/F61/): 3b. read on from where a page opened,
 // then a typed address, then Back: the verse being read, not where the page opened; 4. keys typed in the first moments
 // after search opens all reach the box (1500 ms is the control: the keys do reach it). Both fail on 83cc8dc
 // the reader's own scroll (the wheel) to a verse: F61 keeps the verse being read only after one (CodBM's NO on d2fb3ef)
 const gap=(b,ch,v)=>`(()=>{const e=[...document.querySelectorAll('#book-${b} .verse')].find(x=>x.offsetHeight&&x.querySelector('.verse-num')?.textContent.trim()==='${ch}:${v}');return e?(Math.round(e.getBoundingClientRect().top-verseLine())||0):null})()`
 const wheelTo=async(t,b,ch,v)=>{const off=await t.ev(gap(b,ch,v));await t.cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:Math.round(W/2),y:400,deltaX:0,deltaY:off});return off}
 const f61={
  'F61 3b: read on, a typed address, Back':async t=>{
   const readTo=async(b,ch,v)=>{await wheelTo(t,b,ch,v);return t.calm('read to '+ch+':'+v)}
   await t.open('#alma-32-5'); await t.calm('Alma 32:5'); const a=await readTo('alma',32,30)
   await t.ev(`location.hash='#ether-12-27'`); const b=await t.calm('Ether 12:27'); ok(b.at==='12:27',`${W} px, F61 3b: read on to ${a.at}, then #ether-12-27 typed: Ether 12:27`,JSON.stringify(b))
   await t.ev('history.back()'); const c=await t.calm('back')
   ok(c.at===a.at&&/^#alma-32/.test(c.hash),`${W} px, F61 3b: then Back: the verse being read (${a.at}), not where the page opened`,JSON.stringify(c))},
  'F61 3b: read on while a jump settles, an address, Back':async t=>{
   await t.open('#alma-30-1'); await t.calm('Alma 30:1'); await t.ev(`location.hash='#alma-32-5'`)
   const landed=await t.until(async()=>{const g=await t.ev(gap('alma',32,5));return await t.ev('!!window._pendingVerseScroll')&&g!==null&&Math.abs(g)<40},'32:5 reached, the jump still pending')
   const pend=await t.ev('!!window._pendingVerseScroll'); await wheelTo(t,'alma',32,12); const a=await t.calm('read on'); await zz(800)
   await t.ev(`location.hash='#ether-12-27'`); await t.calm('Ether 12:27'); await t.ev('history.back()'); const c=await t.calm('back')
   ok(landed&&pend&&a.at&&a.at!=='32:5'&&c.at===a.at&&/^#alma-32/.test(c.hash),`${W} px, F61 3b: #alma-32-5, the wheel toward 32:12 while the jump settles, #ether-12-27, Back: the verse read`,JSON.stringify({pendingAtWheel:pend,read:a,back:c}))},
  'F61 3b: a chapter whose opening is above its verse 1 (Isaiah notes), read to it, an address, Back':async t=>{
   await t.open(); await t.ev(`localStorage.setItem('bomreader-isaiah','1')`); await t.open('#2nephi-17'); await t.calm('2 Nephi 17')
   const g=await wheelTo(t,'2nephi',17,1); const a=await t.calm('read to 17:1'); await zz(800)
   await t.ev(`location.hash='#ether-12-27'`); await t.calm('Ether 12:27'); await t.ev('history.back()'); const c=await t.calm('back')
   ok(g>200&&a.at==='17:1'&&c.at==='17:1'&&/^#2nephi-17/.test(c.hash),`${W} px, F61 3b: Isaiah notes on, #2nephi-17, the wheel down to 17:1, #ether-12-27, Back: 17:1, not the chapter's opening`,JSON.stringify({wheel:g,read:a,back:c}))},
  // CodBM's NO on 4eb4f77: a key pressed in a panel (here ArrowDown in the search box) is not the reader's own scroll
  'F61 3b: a key in the search box is not a scroll of the reader':async t=>{
   await t.cmd('Emulation.setFocusEmulationEnabled',{enabled:true})
   await t.open(); await t.ev(`localStorage.setItem('bomreader-isaiah','1')`); await t.open('#2nephi-16'); await t.calm('2 Nephi 16')
   await t.ev(`location.hash='#2nephi-17'`); await t.ev('openSearch()'); await zz(60)
   const inBox=await t.ev(`document.activeElement&&document.activeElement.id==='search-input'`)
   for(const type of ['keyDown','keyUp'])await t.cmd('Input.dispatchKeyEvent',{type,key:'ArrowDown',code:'ArrowDown',windowsVirtualKeyCode:40})
   await zz(300); await t.ev('closeSearch()'); await t.calm('2 Nephi 17'); const g0=await t.ev(gap('2nephi',17,1)); await zz(800)
   await t.ev(`location.hash='#ether-12-27'`); await t.calm('Ether 12:27'); await t.ev('history.back()'); const c=await t.calm('back'); const g1=await t.ev(gap('2nephi',17,1))
   ok(inBox&&g0>200&&Math.abs(g1-g0)<=4,`${W} px, F61 3b: Isaiah notes on, #2nephi-17, ArrowDown in the search box, #ether-12-27, Back: the chapter's opening as it was`,JSON.stringify({inBox,verse1Before:g0,verse1After:g1,back:c}))},
  ...Object.fromEntries([0,100,200,1500].map(after=>[`F61 4: keys typed ${after} ms after search opens`,async t=>{
   await t.cmd('Emulation.setFocusEmulationEnabled',{enabled:true})    // headless has no window focus: without this no key reaches the page
   await t.open('#enos-1-5'); await t.calm('Enos 1:5'); await t.ev('openSearch()'); if(after)await zz(after)
   for(const ch of 'kinsfolks')for(const type of ['keyDown','keyUp'])await t.cmd('Input.dispatchKeyEvent',type==='keyDown'?{type,key:ch,text:ch,code:'Key'+ch.toUpperCase()}:{type,key:ch,code:'Key'+ch.toUpperCase()})
   await zz(600); const v=await t.ev(`document.getElementById('search-input').value`)
   ok(v==='kinsfolks',`${W} px, F61 4: "kinsfolks" typed ${after} ms after search opens: every key kept`,JSON.stringify(v))}])),
 }
 for(const [name,go] of Object.entries(f61).filter(([n])=>has(n))) await browser(W,go)
 // F138 (CodBM's review): a scroll while the book above is still coming was undone when that book was put in front, the
 // page moved by the place measured before the download. The verse in view must stay where the wheel left it. Fails on 83cc8dc
 const f138={
  'F138: a wheel scroll while the book above comes late':async t=>{
   slow={path:'/text/alma.html',ms:[3000],body:true}
   const top=`(()=>{let v=document.querySelector('[data-f138]');if(!v){v=[...document.querySelectorAll('#book-helaman .verse')].find(x=>x.offsetHeight&&x.getBoundingClientRect().top>verseLine()+120);v.setAttribute('data-f138','')}return Math.round(v.getBoundingClientRect().top)})()`
   try{await t.open('#helaman-1'); await t.calm('Helaman 1'); const t0=await t.ev(top); await t.ev('scrollBy(0,-1);scrollBy(0,1)'); await zz(300)
    await t.cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:Math.round(W/2),y:400,deltaX:0,deltaY:80}); await zz(900)
    const t1=await t.ev(top), shownEarly=await t.ev(text('alma')); await zz(3500); await t.calm('Alma came')
    const t2=await t.ev(top), shown=await t.ev(text('alma'))
    ok(!shownEarly&&shown&&t0-t1>=40&&Math.abs(t2-t1)<=2,`${W} px, Helaman 1, Alma asked for by a scroll (its text 3 s late), the wheel 80 px down meanwhile: when Alma is put in front the verse in view stays where the wheel left it`,JSON.stringify({before:t0,afterWheel:t1,afterAlma:t2,shownEarly,shown}))
   }finally{slow=null}},
  // CodBM's review of 4659c84: the same with the book above loaded before and hidden, put in front at once (useLoaded);
  // Chrome's own scroll anchoring is turned off, as Safari has none: the page's correction is what is tested
  'F138: the book above loaded before and hidden':async t=>{
   const top=`(()=>{let v=document.querySelector('[data-f138]');if(!v){v=[...document.querySelectorAll('#book-helaman .verse')].find(x=>x.offsetHeight&&x.getBoundingClientRect().top>verseLine()+120);v.setAttribute('data-f138','')}return Math.round(v.getBoundingClientRect().top)})()`
   const alma=`(()=>{const b=document.getElementById('book-alma');return JSON.stringify({same:!!b&&b.hasAttribute('data-f138-node'),shown:!!b&&getComputedStyle(b).display==='block',first:b===document.getElementById('book-content-container').firstElementChild})})()`
   await t.open('#alma-5'); await t.calm('Alma 5'); await t.ev(`document.getElementById('book-alma').setAttribute('data-f138-node','');document.documentElement.style.overflowAnchor='none'`)
   await t.ev(`location.hash='#ether-1'`); await t.calm('Ether 1'); await t.ev(`location.hash='#helaman-1-1'`); await t.calm('Helaman 1:1'); const a0=JSON.parse(await t.ev(alma)); const t1=await t.ev(top)
   await t.ev('scrollBy(0,-1);scrollBy(0,1)'); await zz(800); await t.calm('Alma in front'); const t2=await t.ev(top), a1=JSON.parse(await t.ev(alma))
   ok(!a0.shown&&a1.same&&a1.shown&&a1.first&&Math.abs(t2-t1)<=2,`${W} px, Alma 5, #ether-1, #helaman-1-1 (Alma hidden), a 1 px scroll: the same Alma put in front and the verse in view stays put`,JSON.stringify({before:a0,after:a1,t1,t2}))},
 }
 for(const [name,go] of Object.entries(f138).filter(([n])=>has(n))) await browser(W,go)
}
srv.closeAllConnections();srv.close()
console.log(fail?fail+' FAILED':'all passed'); process.exit(fail?1:0)
