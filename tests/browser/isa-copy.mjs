// The Isaiah notes can be selected and copied, and their citations are links (F151; Stan, 2026-12-28, in ClAM's session: "the
// text of the note should be copy-pasteable", "I want the citations hyperlinked"). At 1280 px with the mouse and at 390 px
// by touch: a note selected from inside it is copied whole, its citation too; two verses copied across an open note come
// without it; a link of each kind (a commentator, Bible Hub's page of a verse, the King James text, Webster 1828, a verse of
// this site) is a link with its own words, an outside one opening a new tab and a verse of this site opening the verse, with
// Back returning; a link to the verse the page is at (2 Nephi 7:4 cites 7:4-10) puts it back at its line; the
// introduction's links too. At 390 px the touch decides where the press starts; the selection itself is
// then made by script (a long press cannot be driven here), and the touch on the text is one made in the page; the taps on
// links are Chrome's own; the tab an outside link opens is closed again. Copying goes through the clipboard: the copy command, then a
// read. node isa-copy.mjs <work> <base url>
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync} from 'node:fs'; import {join} from 'node:path'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const base=process.argv[3]; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const pf=join(dir,'DevToolsActivePort')
const until=async(f,n='')=>{for(let i=0;i<300;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+(n||f))}
let fails=0;const ok=(c,what,info='')=>{console.log((c?'ok   ':'FAIL ')+what+(info!==''?' | '+info:''));if(!c)fails++}
try{
 const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0])
 const t=await until(async()=>(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'))
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const w={}, errors=[], opened=[]
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.error?{__err:d.error.message||JSON.stringify(d.error)}:d.result||{});delete w[d.id]}else if(d.method==='Page.windowOpen')opened.push(d.params.url);else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
 const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);if(v.__err)errors.push('command '+method+' '+JSON.stringify(params).slice(0,100)+': '+v.__err);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 const J=async e=>JSON.parse(await ev(`JSON.stringify(${e})`))

 await cmd('Runtime.enable'); await cmd('Page.enable')
 const origin=new URL(base).origin
 await cmd('Browser.grantPermissions',{origin,permissions:['clipboardReadWrite','clipboardSanitizedWrite']}).catch(()=>{})
 const still=async()=>{let last=null,same=0;await until(async()=>{const y=await ev('Math.round(scrollY)');same=y===last?same+1:0;last=y;return same>=8&&!(await ev('!!window._pendingVerseScroll'))},'page still')}
 const go=async u=>{await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+u});await until(()=>ev(`document.readyState==="complete"&&document.querySelectorAll('#book-2nephi .verse').length>0`),'page '+u);await zz(300);await still()}
 const copy=async()=>{await ev(`navigator.clipboard.writeText('-')`);await cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'c',code:'KeyC',windowsVirtualKeyCode:67,modifiers:2,commands:['copy']});await cmd('Input.dispatchKeyEvent',{type:'keyUp',key:'c',code:'KeyC',windowsVirtualKeyCode:67,modifiers:2});await zz(200);return ev(`navigator.clipboard.readText()`)}
 const clean=t=>String(t||'').replace(/\s+/g,' ').trim()
 // a note of each kind of link, found in the marks of 2 Nephi (the page writes a note out only while the notes are on)
 const KINDS={commentator:'^https://biblehub\\.com/commentaries/[a-z]+/isaiah/\\d+\\.htm$',verse:'^https://biblehub\\.com/commentaries/isaiah/\\d+-\\d+\\.htm$',kjv:'^https://biblehub\\.com/kjv/',webster:'^https://webstersdictionary1828\\.com/',site:'^#[a-z0-9]+-\\d+-\\d+$',self:'^#[a-z0-9]+-\\d+-\\d+$'}
 // at 390 px a tap on a link is Chrome's own touch (Input.dispatchTouchEvent): a touchstart, a touchend, the tap's click.
 // A finger's press on text is not driven that way: headless Chrome holds it as the start of a long press it never ends,
 // and every later input behind it. So a press on text at 390 px is a touchstart and touchend made in the page, at the
 // element under the point (as verse-address.mjs makes its swipes); a tap on a link stays Chrome's own
 const press=async(W,x,y)=>{if(W<800){await cmd('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await cmd('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[{x,y}]})}else{await cmd('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',clickCount:1});await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',x,y,button:'left',clickCount:1})}}
 const touchText=async(x,y)=>ev(`(()=>{const el=document.elementFromPoint(${x},${y}),t=new Touch({identifier:1,target:el,clientX:${x},clientY:${y}});el.dispatchEvent(new TouchEvent('touchstart',{touches:[t],changedTouches:[t],bubbles:true}));el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[t],bubbles:true}));return el.className})()`)
 for(const [W,H] of [[1280,800],[390,844]]){
  const tag=`${W} px`+(W<800?', touch':', mouse')
  await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:W<800})
  await cmd('Emulation.setTouchEmulationEnabled',W<800?{enabled:true,maxTouchPoints:1}:{enabled:false})
  await go('#2nephi-12'); await ev(`localStorage.setItem('bomreader-isaiah','1')`); await go('#2nephi-12')
  ok(await ev(`document.body.classList.contains('isa-on')`),`${tag}: the notes are on`)
  const found=await J(`(()=>{const K=${JSON.stringify(KINDS)},out={};for(const m of document.querySelectorAll('#book-2nephi .isa-mark')){const v=m.closest('.verse'),n=v&&v.querySelector('.verse-num');if(!n)continue;for(const r of JSON.parse(m.getAttribute('data-notes')))for(const l of (r[3]||[]))for(const k in K){const own='#'+m.closest('.book-content').id.slice(5)+'-'+n.textContent.trim().replace(':','-');if(!out[k]&&new RegExp(K[k]).test(l[2])&&(k==='site'?l[2]!==own:k==='self'?l[2]===own:true))out[k]={at:n.textContent.trim(),url:l[2],words:r[2].slice(l[0],l[1]),text:r[1]}}}return out})()`)
  ok(Object.keys(KINDS).every(k=>found[k]),`${tag}: the marks hold a link of each kind`,JSON.stringify(Object.keys(found)))
  // 1. a link of each kind, in its note: its own words; an outside one opens a new tab, a verse of this site opens there
  for(const k of Object.keys(KINDS)){const f=found[k];if(!f)continue;const [c,v]=f.at.split(':')
   await go(`#2nephi-${c}-${v}`)
   const a=`[...([...document.querySelectorAll('#ch-2nephi-${c} .verse-num')].find(n=>n.textContent.trim()==='${c}:${v}'&&n.closest('.verse').offsetHeight)?.closest('.verse').querySelectorAll('.isa-note .isa-src a')||[])].find(a=>a.offsetHeight&&a.getAttribute('href')===${JSON.stringify(f.url)})`
   const L=await J(`(()=>{const a=${a};if(!a)return null;a.scrollIntoView({block:'center'});const r=a.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2,text:a.textContent,target:a.target,rel:a.rel}})()`)
   if(!L){ok(false,`${tag}: the ${k} link is shown in the note at 2 Nephi ${f.at}`);continue}
   const before=await ev('location.hash'); opened.length=0
   await press(W,L.x,L.y); await zz(600)
   // the tab an outside link opened is closed, and this one brought back to the front: touch input to a tab behind
   // another gets no answer
   for(const x of await (await fetch(`http://127.0.0.1:${port}/json`)).json())if(x.type==='page'&&x.id!==t.id)await fetch(`http://127.0.0.1:${port}/json/close/${x.id}`)
   await cmd('Page.bringToFront')
   if(k==='self'){await still();const s=await J(`(()=>{const n=[...document.querySelectorAll('#ch-2nephi-${c} .verse-num')].find(n=>n.textContent.trim()==='${c}:${v}'&&n.closest('.verse').offsetHeight);return {top:Math.round(n.closest('.verse').getBoundingClientRect().top),line:verseLine(),hash:location.hash}})()`)
    ok(L.text===f.words&&!L.target&&Math.abs(s.top-s.line)<2&&s.hash===before,`${tag}: the link to ${f.words}, the verse the page is at (2 Nephi ${f.at}), puts it back at its line`,JSON.stringify(s))}
   else if(k!=='site'){ok(L.text===f.words&&L.target==='_blank'&&/noopener/.test(L.rel)&&opened.includes(f.url)&&(await ev('location.hash'))===before,`${tag}: the ${k} link ("${f.words}", 2 Nephi ${f.at}) opens ${f.url} in a new tab`,JSON.stringify({opened,target:L.target,hash:await ev('location.hash')}))}
   else{await still();const m=f.url.match(/^#([a-z0-9]+)-(\d+)-(\d+)$/)
    const p=await J(`(()=>{const n=[...document.querySelectorAll('#book-${'$'}{m[1]} .verse-num')].find(n=>n.textContent.trim()==='${'$'}{m[2]}:${'$'}{m[3]}'&&n.closest('.verse').offsetHeight);return n?{top:Math.round(n.closest('.verse').getBoundingClientRect().top),line:verseLine(),hash:location.hash}:null})()`.replace(/\$\{m\[(\d)\]\}/g,(x,i)=>m[i]))
    ok(L.text===f.words&&!L.target&&p&&Math.abs(p.top-p.line)<2&&p.hash===f.url,`${tag}: the link to ${f.words} (2 Nephi ${f.at}) opens the verse here`,JSON.stringify(p))
    await ev('history.back()');await zz(300);await still()
    const back=await J(`(()=>{const n=[...document.querySelectorAll('#ch-2nephi-${c} .verse-num')].find(n=>n.textContent.trim()==='${c}:${v}'&&n.closest('.verse').offsetHeight);return {hash:location.hash,top:n?Math.round(n.closest('.verse').getBoundingClientRect().top):null,h:innerHeight}})()`)
    ok(back.hash===before&&back.top!==null&&back.top>-200&&back.top<back.h,`${tag}: Back returns to 2 Nephi ${f.at}`,JSON.stringify(back))}}
  // 2. a note selected from inside it, copied whole with its citation
  const k0=found.verse||{at:'7:1',words:'Isaiah 50:1'}, [c0,v0]=k0.at.split(':')    // a build without links: its note at 2 Nephi 7:1
  await go(`#2nephi-${c0}-${v0}`)
  const note=`[...document.querySelectorAll('#ch-2nephi-${c0} .isa-note')].find(d=>d.offsetHeight&&d.textContent.includes(${JSON.stringify(k0.words)}))`
  const nb=await J(`(()=>{const d=${note};d.scrollIntoView({block:'center'});const r=d.getBoundingClientRect();return {x:r.left,y:r.top,r:r.right,b:r.bottom,text:d.innerText}})()`)
  if(W<800){await touchText(nb.x+8,nb.y+8);await ev(`(()=>{const d=${note},s=getSelection(),g=document.createRange();g.selectNodeContents(d);s.removeAllRanges();s.addRange(g)})()`)}
  else{await cmd('Input.dispatchMouseEvent',{type:'mousePressed',x:nb.x+3,y:nb.y+6,button:'left',clickCount:1});for(let i=1;i<=5;i++)await cmd('Input.dispatchMouseEvent',{type:'mouseMoved',x:nb.x+3+(nb.r-nb.x-6)*i/5,y:nb.y+6+(nb.b-nb.y-12)*i/5,button:'left',buttons:1});await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',x:nb.r-3,y:nb.b-6,button:'left',clickCount:1})}
  const got=clean(await copy()), want=clean(nb.text)
  ok(got.length>20&&want.includes(got.slice(0,Math.min(40,got.length)))&&got.includes(clean(k0.words)),`${tag}: a note selected from inside it is copied, its citation too`,JSON.stringify({got:got.slice(0,90),want:want.slice(0,90)}))
  ok(await ev(`!!(${note})&&(${note}).offsetHeight>0`),`${tag}: the note stays open after it is selected`)
  // 3. two verses copied across an open note: the copy has both verses and not the note
  const pair=await J(`(()=>{for(const d of document.querySelectorAll('#ch-2nephi-${c0} .isa-note.isa-note-l')){if(!d.offsetHeight)continue;const v=d.closest('.verse'),nx=v&&v.nextElementSibling;if(!nx||!nx.classList.contains('verse'))continue;v.scrollIntoView({block:'start'});scrollBy(0,-120);const a=v.querySelector('.line'),z=[...nx.querySelectorAll('.line')].pop(),ra=a.getBoundingClientRect(),rz=z.getBoundingClientRect();if(rz.bottom>innerHeight-4)continue;return {x0:ra.left+1,y0:ra.top+ra.height/2,x1:rz.right-2,y1:rz.top+rz.height/2,note:d.querySelector('.isa-note-row').childNodes[1].textContent,first:mid(v),last:mid(nx),ref:v.querySelector('.verse-num').textContent.trim(),before:only(v.previousElementSibling),after:only(nx.nextElementSibling)}
   function only(e){if(!e||!e.classList.contains('verse'))return null;const near=new Set(words(v).concat(words(nx))),w=words(e).filter(x=>!near.has(x));return w[Math.floor(w.length/2)]||null}}return null
   function words(e){return [...e.querySelectorAll('.line')].map(l=>l.textContent).join(' ').match(/\\b[a-z]{6,}\\b/g)||[]}
   function mid(e){const w=words(e);return w[Math.floor(w.length/2)]||null}})()`)
  if(!pair){ok(false,`${tag}: a verse with an open note and the next verse on one screen`)}else{
   if(W<800){await touchText(pair.x0+2,pair.y0)
    // the range is made from the shown text of the two verses, not from points (from a point it once ran to the footer)
    const ends=await J(`(()=>{const v=[...document.querySelectorAll('#ch-2nephi-${c0} .verse')].find(x=>x.offsetHeight&&x.querySelector('.verse-num')?.textContent.trim()===${JSON.stringify(pair.ref)}),nx=v.nextElementSibling
     const shown=e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.textContent.trim()&&n.parentElement.closest('.line')&&!n.parentElement.closest('.isa-note')&&n.parentElement.getClientRects().length?1:3}),a=[];while(w.nextNode())a.push(w.currentNode);return a}
     const A=shown(v),B=shown(nx),g=document.createRange();g.setStart(A[0],0);g.setEnd(B[B.length-1],B[B.length-1].length);const s=getSelection();s.removeAllRanges();s.addRange(g)
     return {start:v.contains(g.startContainer),end:nx.contains(g.endContainer)}})()`)
    ok(ends.start&&ends.end,`${tag}: the selection starts in ${pair.ref} and ends in the verse after it`,JSON.stringify(ends))}
   else{await cmd('Input.dispatchMouseEvent',{type:'mousePressed',x:pair.x0,y:pair.y0,button:'left',clickCount:1});for(let i=1;i<=8;i++)await cmd('Input.dispatchMouseEvent',{type:'mouseMoved',x:pair.x0+(pair.x1-pair.x0)*i/8,y:pair.y0+(pair.y1-pair.y0)*i/8,button:'left',buttons:1});await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',x:pair.x1,y:pair.y1,button:'left',clickCount:1})}
   const two=clean(await copy())
   ok(pair.first&&pair.last&&two.includes(pair.first)&&two.includes(pair.last)&&!two.includes(clean(pair.note).slice(0,30))&&!(pair.before&&new RegExp('\\\\b'+pair.before+'\\\\b').test(two))&&!(pair.after&&new RegExp('\\\\b'+pair.after+'\\\\b').test(two))&&!/Isaiah notes are ours/.test(two),`${tag}: two verses copied across an open note come without it`,JSON.stringify({first:pair.first,last:pair.last,before:pair.before,after:pair.after,copied:two.slice(0,60)+' ... '+two.slice(-60)}))}
  await ev(`getSelection().removeAllRanges()`)
  // 4. the introduction's links (written into the page by the build)
  const intro=await J(`(()=>{const a=document.querySelector('#book-2nephi .isa-intro .isa-src a');return a?{href:a.getAttribute('href'),target:a.target,rel:a.rel}:null})()`)
  ok(intro&&(intro.href[0]==='#'?!intro.target:intro.target==='_blank'&&/noopener/.test(intro.rel)),`${tag}: an introduction's citation is linked`,JSON.stringify(intro))
 }
 ok(!errors.length,'no script errors',errors.join(' / '))
}catch(e){console.log('FAIL stopped: '+e.message);fails++}
finally{ch.kill();await zz(300);try{rmSync(dir,{recursive:true,force:true})}catch{}}
console.log(fails?fails+' FAILED':'all passed');process.exit(fails?1:0)
