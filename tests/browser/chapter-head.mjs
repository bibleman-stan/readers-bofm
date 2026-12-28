// A chapter opens with its head below the fixed bars, and a verse with its number below them (F110): from a chapter
// address on a fresh page, from showChapter (the menu's way in), and from both arrows; in a chapter with the Isaiah help,
// "Help with Isaiah", or the introduction when the help is on; 2 Nephi 27 by its address and the arrows into it and on. The top bar names the chapter shown, also after a 1 px
// scroll either way (F48). At 320, 390 and 1280 px, and with the large text size. node chapter-head.mjs <work> <base url>
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync} from 'node:fs'; import {join} from 'node:path'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const base=process.argv[3]; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const pf=join(dir,'DevToolsActivePort')
const until=async(f,n='')=>{for(let i=0;i<300;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+(n||f))}
let fails=0;const ok=(c,what,info='')=>{console.log((c?'ok   ':'FAIL ')+what+(info!==''?' | '+info:''));if(!c)fails++}
try{
 const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0])
 const t=await until(async()=>(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'))
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const w={}, errors=[]
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result);delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
 const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 const J=async e=>JSON.parse(await ev(`JSON.stringify(${e})`))
 await cmd('Runtime.enable')
 // the bars measured here on their own, not by the page's barsEnd
 const bars=`Math.max(...['topbar','layer-bar'].map(i=>document.getElementById(i)).filter(e=>e&&e.getClientRects().length).map(e=>e.getBoundingClientRect().bottom))`
 const box=(c,sel)=>`(()=>{const e=[...document.querySelectorAll('#ch-2nephi-${c} ${sel}')].find(e=>e.getClientRects().length);if(!e)return null;const r=e.getBoundingClientRect();return {top:Math.round(r.top),bottom:Math.round(r.bottom),bars:Math.round(${bars}),chap:document.getElementById('topbar-chap').textContent.trim()}})()`
 const num=(c,v)=>`(()=>{const e=[...document.querySelectorAll('#ch-2nephi-${c} .verse-num')].find(e=>e.textContent.trim()==='${c}:${v}'&&e.getClientRects().length);if(!e)return null;const r=e.getBoundingClientRect();return {top:Math.round(r.top),bottom:Math.round(r.bottom),bars:Math.round(${bars}),chap:document.getElementById('topbar-chap').textContent.trim()}})()`
 const still=async()=>{let last=null,same=0;await until(async()=>{const y=await ev('Math.round(scrollY)');same=y===last?same+1:0;last=y;return same>=8&&!(await ev('!!window._pendingVerseScroll'))},'page still')}
 const go=async u=>{await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+u});await until(()=>ev(`document.readyState==="complete"`+(u?`&&document.querySelectorAll('#ch-2nephi-12 .verse').length>0`:'')),'page '+(u||'front'));await still()}
 const head=async(c,sel,what)=>{const b=await J(box(c,sel));ok(b&&b.top>=b.bars&&b.bottom<=await ev('innerHeight')&&b.chap===String(c),what,JSON.stringify(b))
  for(const dy of [1,-1]){await ev(`scrollBy(0,${dy})`);await zz(250);const c2=await ev(`document.getElementById('topbar-chap').textContent.trim()`);if(c2!==String(c)){ok(false,what+`: the top bar after a ${dy} px scroll`,c2);return}}}
 for(const [W,H,size] of [[320,640,''],[390,844,''],[1280,800,''],[390,844,'large']]){
  const tag=`${W} px${size?', '+size+' text':''}`
  await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:2,mobile:W<800})
  await go('');await ev(`localStorage.clear()`)
  if(size){await ev(`setSize('${size}')`);await zz(300);ok(await ev(`[...document.querySelectorAll('.size-btn.active')].some(b=>/${size}/i.test(b.textContent))`),`${tag}: the text size is set`)}
  await go('#2nephi-12');await head(12,'.isa-invite',`${tag}: the address of 2 Nephi 12 opens with "Help with Isaiah" below the bars`)
  await go('#2nephi-11');const n=await J(num(11,1));ok(n&&n.top>=n.bars&&n.chap==='11',`${tag}: the address of 2 Nephi 11 opens with "11:1" below the bars`,JSON.stringify(n))
  await go('#2nephi-11-2');const v=await J(num(11,2));ok(v&&v.top>=v.bars&&v.chap==='11',`${tag}: the address of 2 Nephi 11:2 shows "11:2" below the bars`,JSON.stringify(v))
  await ev(`showChapter('2nephi',13)`);await still();await head(13,'.isa-invite',`${tag}: showChapter (the menu's way in) opens 2 Nephi 13 at its head`)
  await ev(`document.getElementById('float-next').click()`);await still();await head(14,'.isa-invite',`${tag}: the next arrow opens 2 Nephi 14 at its head`)
  await ev(`document.getElementById('float-prev').click()`);await still();await head(13,'.isa-invite',`${tag}: the back arrow opens 2 Nephi 13 at its head`)
  await ev(`document.querySelector('#ch-2nephi-13 .isa-invite').click()`);await still()
  ok(await ev(`document.body.classList.contains('isa-on')`),`${tag}: the help is on`)
  await go('#2nephi-14');await head(14,'.isa-intro',`${tag}: with the help on, the address of 2 Nephi 14 opens with the introduction below the bars`)
  await ev(`document.getElementById('float-next').click()`);await still();await head(15,'.isa-intro',`${tag}: with the help on, the next arrow opens 2 Nephi 15 at its introduction`)
  // 2 Nephi 27 (Isaiah 29, notes since the Text 10 release): its address, the arrow into it from 26 and on to 28
  await go('#2nephi-27');await head(27,'.isa-intro',`${tag}: with the help on, the address of 2 Nephi 27 opens with the introduction below the bars`)
  await ev(`showChapter('2nephi',26)`);await still()
  await ev(`document.getElementById('float-next').click()`);await still();await head(27,'.isa-intro',`${tag}: with the help on, the next arrow from 26 opens 2 Nephi 27 at its introduction`)
  await ev(`document.getElementById('float-next').click()`);await still();const n28=await J(num(28,1));ok(n28&&n28.top>=n28.bars&&n28.chap==='28',`${tag}: the next arrow from 27 opens 2 Nephi 28 with "28:1" below the bars`,JSON.stringify(n28))
 }
 ok(!errors.length,'no script errors',errors.join(' / '))
}catch(e){console.log('FAIL stopped: '+e.message);fails++}
finally{ch.kill();await zz(300);try{rmSync(dir,{recursive:true,force:true})}catch{}}
console.log(fails?fails+' FAILED':'all passed');process.exit(fails?1:0)
