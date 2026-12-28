// The web font coming after a landing does not move the place landed on (F132). Each case uses a fresh Chrome (no font in
// its cache), with the requests to fonts.gstatic.com held back by CDP Fetch until the page has landed and is still, then
// let through. The place must stay within 2 px of where it landed, and the top bar must name its chapter:
//   the address of 2 Nephi 14, its head (the introduction with the Isaiah notes on, "Isaiah notes" off), at 320, 390 and
//   1280 px; a verse address deep in a long chapter (Alma 32:43) at 320 and 390 px; and a reader who scrolls while the
//   font is held, by the wheel and by a scroll that sends no event (a scrollbar drag): what the reader sees must not move. Without the fix the head moved 24-28 px at 320 and 390 px and
//   3-4 px at 1280 (bom-reader-private reviews/f132-font). node font-late.mjs <work> <base url>
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync} from 'node:fs'; import {join} from 'node:path'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const base=process.argv[3]; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const chrome=process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'
let fails=0;const ok=(c,what,info='')=>{console.log((c?'ok   ':'FAIL ')+what+(info!==''?' | '+info:''));if(!c)fails++}
const errors=[]
// one case: a fresh Chrome at width W, the notes on or off, the address; find: an expression for the element measured;
// scroll: pixels the reader scrolls while the font is held (0: none). Gives the place at the landing and after the font
const shown=sel=>`[...document.querySelectorAll('${sel}')].find(e=>e.getClientRects().length)`
// hold: the font let through at once, and in the page: a verse jump whose corrective scroll is followed by the reader's
// wheel (CodBM: the jump stopped watching at its first wait, and the hold then undid the reader), and a hold that a Shift
// alone leaves on and an ordinary key ends; the font's own event is sent by the page itself (synthetic loadingdone)
const INPUT=`(async()=>{const z=ms=>new Promise(r=>setTimeout(r,ms));
 const v=[...document.querySelectorAll('#book-alma .verse-num')].find(e=>e.textContent.trim()==='32:43'&&e.getClientRects().length).closest('.verse');
 const off=()=>Math.round(v.getBoundingClientRect().top-verseLine()),out={};
 document.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));scrollBy(0,150);await z(200);out.before=off();
 const real=window.scrollTo;let corrected=false;
 window.scrollTo=function(o){real.call(window,o);if(!corrected){corrected=true;setTimeout(()=>{document.dispatchEvent(new WheelEvent('wheel',{bubbles:true,deltaY:200}));scrollBy(0,200)},150)}};
 const mine=window._pendingVerseScroll={bookId:'alma',chapter:32,verse:43,seq:window._moveSeq};settleVerse(mine,'alma',32,43);
 for(let i=0;i<100&&window._pendingVerseScroll;i++)await z(50);await z(800);window.scrollTo=real;out.corrected=corrected;out.wheel=off();
 for(const key of ['Shift','a']){scrollBy(0,off());await z(100);holdPlace(v,verseLine);await z(100);
  document.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true}));scrollBy(0,100);await z(100);
  document.fonts.dispatchEvent(new Event('loadingdone'));await z(200);out[key]=off()}
 document.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));return JSON.stringify(out)})()`
async function one(W,H,notes,address,find,scroll,inPage){
 const dir=mkdtempSync(join(tmpdir(),'chr-'))
 const ch=spawn(chrome,['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
 const pf=join(dir,'DevToolsActivePort')
 const until=async(f,n)=>{for(let i=0;i<400;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+n)}
 try{
  const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0],'port')
  const t=await until(async()=>(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'),'page')
  const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const w={},held=[];let free=false    // once the font is let through, a later request (an italic) goes at once
  const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result);delete w[d.id];return}
   if(d.method==='Fetch.requestPaused'){if(free)cmd('Fetch.continueRequest',{requestId:d.params.requestId});else held.push(d.params.requestId)}
   else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
  const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
  await cmd('Runtime.enable');await cmd('Page.enable')
  if(!inPage)await cmd('Fetch.enable',{patterns:[{urlPattern:'*fonts.gstatic.com*'}]})
  await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:2,mobile:W<800})
  await cmd('Page.addScriptToEvaluateOnNewDocument',{source:`try{localStorage.setItem('bomreader-isaiah','${notes?1:0}')}catch(e){}`})
  const still=async()=>{let last=null,same=0;await until(async()=>{const y=await ev('Math.round(scrollY)');same=y===last?same+1:0;last=y;return same>=8&&!(await ev('!!window._pendingVerseScroll'))},'still')}
  const look=async()=>JSON.parse(await ev(`(()=>{const e=${find};const bars=Math.max(...['topbar','layer-bar'].map(i=>document.getElementById(i)).filter(e=>e&&e.getClientRects().length).map(e=>e.getBoundingClientRect().bottom));return JSON.stringify({top:e?Math.round(e.getBoundingClientRect().top):null,bars:Math.round(bars),chap:document.getElementById('topbar-chap').textContent.trim(),literata:document.fonts.check('16px Literata'),y:Math.round(scrollY)})})()`))
  await cmd('Page.navigate',{url:base+'#'+address})
  // a held font keeps the load event back: the book's verses on the page are the sign that it has come
  const book=address.replace(/-\d+(-\d+)?$/,'')
  await until(()=>ev(`document.querySelectorAll('#book-${book} .verse').length>0`),'the book on the page')
  await still()
  if(inPage){await until(()=>ev(`document.fonts.check('16px Literata')`),'Literata');await zz(600);await still();return JSON.parse(await ev(inPage))}
  if(scroll>0){await cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:Math.round(W/2),y:Math.round(H/2),deltaX:0,deltaY:scroll});await zz(300);await still()}
  // a scroll that sends the page no input event, as a drag of the scrollbar does (ClTanakh)
  if(scroll<0){await ev(`scrollBy(0,${-scroll})`);await zz(300);await still()}
  const a=await look()
  free=true;for(const rid of held)await cmd('Fetch.continueRequest',{requestId:rid})
  await until(()=>ev(`document.fonts.check('16px Literata')`),'Literata from fonts.gstatic.com (this test needs the network)');await ev(`document.fonts.ready.then(()=>1)`);await zz(600);await still()
  const b=await look()
  return {a,b,held:held.length}
 }finally{ch.kill();await zz(300);try{rmSync(dir,{recursive:true,force:true})}catch{}}
}
try{
 for(const [W,H] of [[320,640],[390,844],[1280,800]])for(const notes of [true,false]){
  const tag=`${W} px, notes ${notes?'on':'off'}`
  const {a,b,held}=await one(W,H,notes,'2nephi-14',shown(notes?'#ch-2nephi-14 .isa-intro':'#ch-2nephi-14 .isa-invite'),0)
  ok(held>0&&!a.literata&&b.literata,`${tag}: the font was held back at the landing and came after it`,`held ${held}`)
  ok(a.top!=null&&a.top>=a.bars&&a.chap==='14',`${tag}: the address of 2 Nephi 14 lands with its head below the bars`,JSON.stringify(a))
  ok(b.top!=null&&Math.abs(b.top-a.top)<=2&&b.chap==='14',`${tag}: when the font comes, the head stays where it landed and the bar names 14`,`moved ${b.top-a.top} px; ${JSON.stringify(b)}`)
 }
 for(const [W,H] of [[320,640],[390,844]]){
  const {a,b}=await one(W,H,true,'alma-32-43',`[...document.querySelectorAll('#book-alma .verse-num')].find(e=>e.textContent.trim()==='32:43'&&e.getClientRects().length)?.closest('.verse')`,0)
  ok(a.top!=null&&Math.abs(a.top-(a.bars+20))<=3&&a.chap==='32',`${W} px: the address of Alma 32:43 lands with the verse 20 px below the bars`,JSON.stringify(a))
  ok(b.top!=null&&Math.abs(b.top-a.top)<=2&&b.chap==='32',`${W} px: when the font comes, Alma 32:43 stays where it landed`,`moved ${b.top-a.top} px; ${JSON.stringify(b)}`)
 }
 const {a,b}=await one(390,844,true,'2nephi-14',shown('#ch-2nephi-14 .isa-intro'),400)
 ok(a.top!=null&&a.top<a.bars,'390 px: the reader scrolled 400 px while the font was held',JSON.stringify(a))
 // the text the reader sees stays: the browser itself moves scrollY by what the font adds above, so the head's place is
 // measured, not scrollY; a landing still held would put the head back under the bars, 400 px down
 ok(b.top!=null&&Math.abs(b.top-a.top)<=2,'390 px: when the font comes after the reader has scrolled, the text does not move',`head ${a.top} -> ${b.top}; scrollY ${a.y} -> ${b.y}`)
 {const {a,b}=await one(390,844,true,'2nephi-14',shown('#ch-2nephi-14 .isa-intro'),-600)
  ok(a.top!=null&&a.top<a.bars-400,'390 px: the page was scrolled 600 px with no input event (as by the scrollbar) while the font was held',JSON.stringify(a))
  // the browser's own anchoring leaves a few px here (3 seen); a hold that had not let go puts the head back under the bars
  ok(b.top!=null&&Math.abs(b.top-a.top)<=6,'390 px: when the font comes after that, the text stays (within 6 px)',`head ${a.top} -> ${b.top}`)}
 {const r=await one(390,844,true,'alma-32-43',null,0,INPUT)
  ok(r.corrected&&Math.abs(r.before+150)<=3,'390 px: a verse jump to Alma 32:43 from 150 px away makes its corrective scroll',JSON.stringify(r))
  ok(Math.abs(r.wheel+200)<=3,'390 px: the reader\'s wheel during the wait after that scroll is kept, not undone',JSON.stringify(r))
  ok(Math.abs(r.Shift)<=1,'390 px: a Shift pressed alone leaves the hold on: the font puts the verse back',JSON.stringify(r))
  ok(Math.abs(r.a+100)<=3,'390 px: an ordinary key ends the hold: the verse stays where the reader moved it',JSON.stringify(r))}
 ok(!errors.length,'no script errors',errors.join(' / '))
}catch(e){console.log('FAIL stopped: '+e.message);fails++}
console.log(fails?fails+' FAILED':'all passed');process.exit(fails?1:0)
