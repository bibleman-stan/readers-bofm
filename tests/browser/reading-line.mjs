// Every place in the reader that names the verse being read takes the verse at the reading line, the bars' bottom + 20
// px as the page has them (F165; they used a fixed 108 px, so near a verse boundary they named the verse before). At 1280
// and 420 px a verse is put with its bottom 2 px above the reading line (so above it at 108 px it is still below): the
// verse being read is then the next one, read here from the page, never from the reader's code. Then: the Compare link
// names it; Back after the next chapter (ArrowRight) returns to it; a text size change keeps its top (within 3 px); a
// change of width (a phone turned) keeps it at the line and its top where it was (within 3 px); a tall verse with the
// line through its middle keeps its fraction (within 0.05) across a width change and back; and with the last verse of
// 2 Nephi 11 put so, 2 Nephi 12 is the chapter being read and its Isaiah button is shown.
// node reading-line.mjs <work> <base url of site-new>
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
 const key=async k=>{for(const ty of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type:ty,key:k,code:k,windowsVirtualKeyCode:{ArrowRight:39}[k]})}
 // the reading line as the page has it, the verse at it (the first shown verse whose bottom is below it), and its place
 const LOOK=`(()=>{const end=Math.max(0,...['topbar','layer-bar'].map(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length?e.getBoundingClientRect().bottom:0}));
  const line=Math.round(end)+20;let v=null;for(const x of document.querySelectorAll('#book-content-container .verse')){const r=x.getBoundingClientRect();if(r.height&&r.bottom>line){v=x;break}}
  const r=v&&v.getBoundingClientRect(),p=document.getElementById('isa-pill');
  return {line,verse:v?v.closest('.book-content').id.slice(5)+'-'+v.querySelector('.verse-num').textContent.trim().replace(':','-'):null,top:r?Math.round(r.top*10)/10:null,
   part:r&&r.top<line?Math.round((line-r.top)/r.height*1000)/1000:0,hash:location.hash,pill:p?!p.hidden:null,width:innerWidth}})()`
 const look=()=>ev(LOOK)
 // the verse named by its address put with its bottom 2 px above the reading line; returns what is then read
 const put=async(addr)=>{const [b,c,v]=addr.split('-')
  const d=await ev(`(()=>{const x=[...document.querySelectorAll('#book-${b} .verse')].find(x=>x.offsetHeight&&x.querySelector('.verse-num').textContent.trim()==='${c}:${v}');if(!x)return null;
   const end=Math.max(0,...['topbar','layer-bar'].map(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length?e.getBoundingClientRect().bottom:0}));
   const line=Math.round(end)+20,r=x.getBoundingClientRect();scrollBy(0,r.bottom-(line-2));const r2=x.getBoundingClientRect();return {line,bottom:Math.round(r2.bottom*10)/10}})()`)
  if(!d)throw Error(addr+' not shown');await settle();return d}
 const open=async(addr)=>{const [b,c,v]=addr.split('-')
  await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+'#'+addr})
  await until(()=>ev(`document.readyState==='complete'&&[...document.querySelectorAll('#book-${b} .verse')].some(x=>x.offsetHeight&&x.querySelector('.verse-num').textContent.trim()==='${c}:${v}')`),'verse '+addr);await settle()
  // a wheel turn of the reader's own, so the address is the reader's and a move marks the place (F61)
  await cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:200,y:400,deltaX:0,deltaY:40});await settle()}
 for(const [W,H] of [[1280,900],[420,860]]){
  await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:W<600})
  await cmd('Page.navigate',{url:base+'#alma-1-1'});await until(()=>ev(`document.readyState==='complete'&&!!document.querySelector('#ch-alma-1 .verse')`),'page')
  await ev(`localStorage.setItem('bomreader-lines','0');localStorage.setItem('bomreader-modern','0');localStorage.setItem('bomreader-verse-num','1');localStorage.removeItem('bomreader-size');1`)
  for(const addr of ['alma-32-21','mosiah-18-8','3nephi-11-10']){
   const name=`${W} px ${addr}`
   try{
    await open(addr);const d=await put(addr);const s=await look()
    ok(d.line>110&&d.bottom>108&&d.bottom<=d.line&&s.verse&&s.verse!==addr,`${name}: its bottom at ${d.bottom}, between 108 and the line ${d.line}: the verse read is the next, ${s.verse}`,JSON.stringify(s))
    if(!s.verse||s.verse===addr)continue
    // the Compare link, made on pointerdown
    const href=await ev(`(()=>{const a=document.querySelector('.topbar-icons a');a.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));return a.getAttribute('href')})()`)
    ok(href&&href.endsWith('#v'+s.verse.split('-').slice(1).join('-')),`${name}: the Compare link names ${s.verse}`,href)
    // a text size change keeps that verse's top
    await ev(`setSize('large');1`);await settle();const L=await look();await ev(`setSize('medium');1`);await settle()
    ok(L.verse===s.verse&&Math.abs(L.top-s.top)<=3,`${name}: text size large: ${s.verse} kept at its place`,`top ${s.top} to ${L.top}, verse ${L.verse}`)
    // a phone turned: another width, then back; the verse stays at the line
    await put(addr);const s2=await look()
    await cmd('Emulation.setDeviceMetricsOverride',{width:W<600?860:1000,height:W<600?420:900,deviceScaleFactor:1,mobile:W<600});await settle();const R=await look()
    await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:W<600});await settle()
    ok(R.verse===s2.verse&&Math.abs(R.top-s2.top)<=3,`${name}: turned to ${W<600?860:1000} px: ${s2.verse} still the verse at the line, at its place`,`verse ${R.verse}, top ${s2.top} to ${R.top}, part ${s2.part} to ${R.part}`)
    // Back after the next chapter returns to the verse read
    await open(addr);await put(addr);const s3=await look()
    await key('ArrowRight');await settle();await ev('history.back();1');await zz(500);await settle();const B=await look()
    ok(B.verse===s3.verse,`${name}: next chapter, then Back: ${s3.verse} again`,`verse ${B.verse}, address ${B.hash}`)
   }catch(e){ok(false,name+': '+e.message)}
  }
  // mid-verse: the tallest verse of Alma 32 (4 rows or more) put with the reading line through its middle, at a fraction
  // read from the page between 0.2 and 0.8; a width change and back keeps it at the line, the fraction within 0.05 and
  // its top within 3 px (at the boundaries above the fraction is 0, so this is the case that tries reading()'s fraction)
  try{
   await open('alma-32-21')
   const M=await ev(`(()=>{const end=Math.max(0,...['topbar','layer-bar'].map(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length?e.getBoundingClientRect().bottom:0}));
    const line=Math.round(end)+20;let v=null,h=0;for(const x of document.querySelectorAll('#ch-alma-32 .verse')){const r=x.getBoundingClientRect();if(r.height>h){h=r.height;v=x}}if(!v)return null;
    const cs=getComputedStyle(v),lh=parseFloat(cs.lineHeight)||1.6*parseFloat(cs.fontSize);const r=v.getBoundingClientRect();scrollBy(0,r.top-(line-0.5*r.height));
    return {verse:'alma-'+v.querySelector('.verse-num').textContent.trim().replace(':','-'),rows:Math.round(h/lh*10)/10,height:Math.round(h)}})()`)
   if(!M)throw Error('no verse in Alma 32');await settle();const m0=await look()
   ok(M.rows>=4&&m0.verse===M.verse&&m0.part>=0.2&&m0.part<=0.8,`${W} px mid-verse: ${M.verse} (${M.rows} rows, ${M.height} px) at the line, fraction ${m0.part}`,JSON.stringify(m0))
   await cmd('Emulation.setDeviceMetricsOverride',{width:W<600?860:1000,height:W<600?420:900,deviceScaleFactor:1,mobile:W<600});await settle()
   await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:W<600});await settle();const m1=await look()
   ok(m1.verse===m0.verse&&Math.abs(m1.part-m0.part)<=0.05&&Math.abs(m1.top-m0.top)<=3,`${W} px mid-verse: turned to ${W<600?860:1000} px and back: ${m0.verse} still at the line, its fraction and top kept`,`verse ${m1.verse}, fraction ${m0.part} to ${m1.part}, top ${m0.top} to ${m1.top}`)
  }catch(e){ok(false,`${W} px mid-verse: `+e.message)}
  // the chapter being read for the Isaiah button: the last verse of 2 Nephi 11 (no Isaiah notes) put so, 2 Nephi 12's
  // verse 1 is the verse read and the button shows
  try{
   await open('2nephi-11-8');const has=await ev(`[!!document.querySelector('#ch-2nephi-11 .isa-invite'),!!document.querySelector('#ch-2nephi-12 .isa-invite')]`)
   ok(has&&!has[0]&&has[1],`${W} px: 2 Nephi 11 has no Isaiah button and 2 Nephi 12 has one`,JSON.stringify(has))
   await put('2nephi-11-8');await zz(200);const P=await look()
   ok(P.verse==='2nephi-12-1'&&P.pill===true,`${W} px: 2 Nephi 11:8 just above the line: 12:1 read and the Isaiah button shown`,JSON.stringify(P))
  }catch(e){ok(false,`${W} px 2 Nephi 11/12: `+e.message)}
 }
 ok(!errors.length,'no script errors',errors.join(' | '))
}catch(e){ok(false,'STOPPED '+e.message)}
finally{ch.kill();await zz(500);try{rmSync(dir,{recursive:true,force:true,maxRetries:10,retryDelay:150})}catch{}}
console.log(fail?`${fail} failed`:'all passed');process.exit(fail?1:0)
