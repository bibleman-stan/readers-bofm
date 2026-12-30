// A change of view keeps the verse being read at the reading line (F164; ClWiki's plan). The reader at 1280 and 420 px,
// at chapter starts (by a verse's address and by a chapter's), at verses within a chapter, and inside a verse begun under
// the bars: from Paragraph, Lines, Modern, Lines, Modern, then Modern, Lines, Modern, Lines (every one of the four views
// to each one a button away, both ways), then verse numbers off and on. The bars' height is read from the page each
// time (#topbar and #layer-bar, the reading line 20 px below them), never taken from the reader's code. After each change:
// the verse at the line is the one before it; a verse whose start showed starts where it was (within 3 px); the
// address names that verse's chapter. Then each Analysis page's Modern button, on and off: the first verse below its bar
// (the bar's bottom + 8, read from the page) is the one before it, at the same place.
// node view-place.mjs <work> <base url of site-new>
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync} from 'node:fs'; import {join} from 'node:path'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command and the step
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdLost=(m,p,kill)=>{console.log(`STOPPED no reply in 30 s to ${m}${p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':''} at ${((Date.now()-CMD0)/1000).toFixed(1)} s, after: ${cmdSaid}`);try{kill()}catch{};process.exit(1)}
const base=process.argv[3]
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const pf=join(dir,'DevToolsActivePort'); const zz=ms=>new Promise(r=>setTimeout(r,ms))
const until=async(f,what='')=>{for(let i=0;i<400;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+(what||f))}
let fail=0;const ok=(c,n,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+n+(x!==''?' | '+x:''))}
try{
 const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0],'Chrome port')
 const t=await until(async()=>(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'),'tab')
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const w={},errors=[]
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result);delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
 const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 await cmd('Runtime.enable')
 const still=async()=>{let a=-1,n=0;for(let i=0;i<100;i++){const y=await ev("window._pendingVerseScroll?-1:scrollY");n=y!==-1&&y===a?n+1:0;a=y;if(n>=8)return;await zz(100)}}
 const settle=async()=>{await zz(300);await ev('document.fonts.ready.then(()=>1)');await still()}
 const click=async sel=>{const p=await ev(`(()=>{const r=document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2,r.width]})()`);if(!(p&&p[2]>0))throw Error(sel+' not shown');for(const ty of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type:ty,x:p[0],y:p[1],button:'left',clickCount:1})}
 // the reader: the bars as the page has them, the reading line 20 px below, the first verse whose bottom is below it
 const LOOK=`(()=>{const end=Math.max(0,...['topbar','layer-bar'].map(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length?e.getBoundingClientRect().bottom:0}));
  const line=Math.round(end)+20;let v=null;for(const x of document.querySelectorAll('#book-content-container .verse')){const r=x.getBoundingClientRect();if(r.height&&r.bottom>line){v=x;break}}
  const r=v&&v.getBoundingClientRect(),b=document.body.classList;
  return {bars:Math.round(end),line,verse:v?v.closest('.book-content').id.slice(5)+' '+v.querySelector('.verse-num').textContent.trim():null,top:r?Math.round(r.top*10)/10:null,h:r?Math.round(r.height):null,
   hash:location.hash,view:(b.contains('show-lines')?'Lines':'Paragraph')+(b.contains('aid-active')?'+Modern':'')+(b.contains('hide-verse-num')?' no numbers':'')}})()`
 const look=()=>ev(LOOK)
 const chapterOf=v=>v.replace(' ','-').replace(/:\d+$/,'')          // 'alma 32:1' -> 'alma-32'
 const CASES=[['alma-32-1'],['mosiah-18-1'],['ether-12-1'],['alma-32','chapter'],['alma-5-30'],['helaman-5-12'],['3nephi-11-10'],['1nephi-3-7'],['mosiah-18-10','inside'],['alma-32-28','inside']]
 const STEPS=[['Lines','#lines-pill'],['Modern','#aid-pill'],['Lines','#lines-pill'],['Modern','#aid-pill'],['Modern','#aid-pill'],['Lines','#lines-pill'],['Modern','#aid-pill'],['Lines','#lines-pill'],['numbers off','toggleVerseNumbers(false)'],['numbers on','toggleVerseNumbers(true)']]
 for(const [W,H] of [[1280,900],[420,860]]){
  await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:W<600})
  for(const [addr,kind] of CASES){
   const [b,c,v]=addr.split('-'),want=v?`${b} ${c}:${v}`:`${b} ${c}:1`,name=`${W} px #${addr}${kind?' ('+kind+')':''}`
   try{
    // Paragraph, Modern off, numbers shown, chosen before the page opens; then the address afresh
    await cmd('Page.navigate',{url:base+'#alma-1-1'});await until(()=>ev(`document.readyState==='complete'&&!!document.querySelector('#ch-alma-1 .verse')`),'page')
    await ev(`localStorage.setItem('bomreader-lines','0');localStorage.setItem('bomreader-modern','0');localStorage.setItem('bomreader-verse-num','1');1`)
    await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+'#'+addr})
    await until(()=>ev(`document.readyState==='complete'&&[...document.querySelectorAll('#book-${b} .verse')].some(x=>x.offsetHeight&&x.querySelector('.verse-num').textContent.trim()==='${want.split(' ')[1]}')`),'verse '+want);await settle()
    let s=await look()
    if(kind==='inside'){await cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:W/2,y:H/2,deltaX:0,deltaY:Math.round(s.h/3)+20});await settle();s=await look()}
    const atLine=kind==='inside'?s.top<s.bars-1:Math.abs(s.top-(kind==='chapter'?s.bars:s.line))<=1
    ok(s.verse===want&&s.view==='Paragraph'&&atLine,`${name}: opened in Paragraph with ${want} at the line${kind==='chapter'?' (its start at the bars)':kind==='inside'?' (begun under the bars)':''}`,JSON.stringify(s))
    if(s.verse!==want)continue
    for(const [step,how] of STEPS){
     const before=await look()
     if(how.startsWith('#'))await click(how);else await ev(how+';1')
     await settle();const after=await look()
     const starts=before.top>=before.bars-1,moved=Math.round((after.top-before.top)*10)/10
     ok(after.view!==before.view&&after.verse===before.verse&&(!starts||Math.abs(moved)<=3),`${name}: ${step}, ${before.view} to ${after.view}: ${after.verse} kept${starts?' at its start':''}`,`bars ${after.bars}, top ${before.top} to ${after.top}${after.verse!==before.verse?', was '+before.verse:''}`)
     ok(after.hash.slice(1)===chapterOf(after.verse||'')||after.hash.slice(1).startsWith(chapterOf(after.verse||'')+'-'),`${name}: ${step}: the address names its chapter`,after.hash)
    }
   }catch(e){ok(false,name+': '+e.message)}
  }
  // the Analysis pages: each page's own Modern button
  for(const [page,v] of [['analysis/alma.html','v32-1'],['analysis/alma.html','v5-30'],['analysis/mosiah.html','v18-10']]){
   const name=`${W} px ${page}#${v}`
   try{
    await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+page+'#'+v})
    await until(()=>ev(`document.readyState==='complete'&&!!document.querySelector('.mod')&&!!document.getElementById('${v}')`),'page');await settle()
    const A=`(()=>{const u=Math.round(document.querySelector('.ver').getBoundingClientRect().bottom)+8;let v=null;for(const x of document.querySelectorAll('.v[id]')){const r=x.getBoundingClientRect();if(r.height&&r.bottom>u){v=x;break}}
     return {under:u,verse:v&&v.id,top:v?Math.round(v.getBoundingClientRect().top*10)/10:null,on:document.querySelector('.mod').getAttribute('aria-pressed')}})()`
    for(const step of ['Modern on','Modern off']){
     const before=await ev(A);await click('.mod');await settle();const after=await ev(A)
     ok(after.on!==before.on&&after.verse===before.verse&&Math.abs(after.top-before.top)<=1,`${name}: ${step}: ${after.verse} kept`,`under ${after.under}, top ${before.top} to ${after.top}${after.verse!==before.verse?', was '+before.verse:''}`)
    }
   }catch(e){ok(false,name+': '+e.message)}
  }
 }
 ok(!errors.length,'no script errors',errors.join(' | '))
}catch(e){ok(false,'STOPPED '+e.message)}
finally{ch.kill();await zz(500);try{rmSync(dir,{recursive:true,force:true,maxRetries:10,retryDelay:150})}catch{}}
console.log(fail?`${fail} failed`:'all passed');process.exit(fail?1:0)
