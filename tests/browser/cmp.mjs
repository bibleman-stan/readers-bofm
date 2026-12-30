// The Compare pages: each column equals that version's own page, whole chapter, both wordings; the choices are kept.
// node cmp.mjs <work> <base url of site-new>. Lines are read as each page shows them: a group of lines (.g) is one line
// only while Modern is on.
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync} from 'node:fs'; import {join} from 'node:path'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const S=process.argv[2], base=process.argv[3]
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const pf=join(dir,'DevToolsActivePort'); const zz=ms=>new Promise(r=>setTimeout(r,ms))
const until=async f=>{for(let i=0;i<200;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+f)}
try{
 const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0])
 const t=await until(async()=>(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'))
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const w={}, errors=[]
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result);delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0]);else if(d.method==='Log.entryAdded'&&d.params.entry.level==='error')errors.push((d.params.entry.url||d.params.entry.text))}
 const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 await cmd('Runtime.enable');await cmd('Log.enable')
 await cmd('Emulation.setDeviceMetricsOverride',{width:420,height:860,deviceScaleFactor:1,mobile:true})
 const shot=async n=>writeFileSync(join(S,n),Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))
 const still=async()=>{let a=-1,n=0;for(let i=0;i<80;i++){const y=await ev("scrollY");n=y===a?n+1:0;a=y;if(n>=8)return;await zz(100)}}
 const ready=async e=>{await until(()=>ev(`document.readyState==="complete"&&(${e})`));await zz(600);await still()}
 const go=async(u,e)=>{await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+u});await ready(e)}
 const click=async sel=>{const p=JSON.parse(await ev(`(()=>{const r=document.querySelector('${sel}').getBoundingClientRect();return JSON.stringify([r.x+r.width/2,r.y+r.height/2])})()`));for(const ty of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type:ty,x:p[0],y:p[1],button:'left',clickCount:1})}
 const where=()=>ev(`location.pathname+location.hash`)
 const look=sel=>ev(`(()=>{const q=[...document.querySelectorAll('${sel}')].filter(e=>e.getClientRects().length);const f=e=>{if(!e)return 'none found';const c=getComputedStyle(e);return c.color+' '+c.textDecorationLine+' '+c.textDecorationStyle};return 'ordinary: '+f(q.find(e=>!/quiet|\\bq\\b/.test(e.className)))+' | common: '+f(q.find(e=>/quiet|\\bq\\b/.test(e.className)))})()`)
 const size=(w,h,m)=>cmd('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:m})
 const J=async e=>JSON.parse(await ev(`JSON.stringify(${e})`))
 let fail=0;const ok=(c,n,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+n+(x!==''?' | '+x:''))}
 await go('analysis/','true');await ev('localStorage.clear()')
 await size(1500,1000,false);await go('analysis/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0')
 {const a=await J(`[location.hash,document.querySelector('#title').textContent,document.querySelector('#v1-6').getBoundingClientRect().top,document.querySelector('.ver').getBoundingClientRect().bottom,document.querySelectorAll('#v1-6 .cols>div').length]`);ok(a[0]==='#v1-6'&&a[1].trim()==='1 Nephi 1'&&a[2]>=a[3]&&a[4]>0,'1 Nephi 1:6 opens below the bar, with its columns',JSON.stringify(a))}
 console.log('count line',await ev(`document.querySelector('#v1-6 .ref').textContent`),'| credit:',await ev(`document.querySelector('#credit').textContent.slice(0,60)`))
 await shot('c-dark.png')
 // the columns against each version's own page, whole chapter, both wordings
 const same=async()=>ev(`(async()=>{const on=document.body.classList.contains('aid');let bad=[],n=0;for(const b of document.querySelectorAll('.tg'))if(b.getAttribute('aria-pressed')!=='true')b.click();
  const ks=[...document.querySelectorAll('.tg')].map(b=>b.dataset.k);for(let i=0;i<ks.length;i++){const d=new DOMParser().parseFromString(await (await fetch('../'+ks[i]+'/1-nephi.html')).text(),'text/html');
  for(const a of document.querySelectorAll('article')){const col=a.querySelectorAll('.cols>div')[i],tx=x=>x.textContent.trim().replace(/\\s+/g,' '),gt=(g,s)=>[...g.querySelectorAll(s)].filter(y=>!y.hidden).map(tx).filter(Boolean).join(' '),mine=[...col.querySelectorAll(':scope>div')].flatMap(x=>x.classList.contains('g')&&!on?[...x.children]:[x]).filter(x=>!x.hidden).map(x=>x.classList.contains('g')?gt(x,':scope>div'):tx(x)).filter(Boolean);
  const p=d.getElementById(a.id);if(on)p.querySelectorAll('.sw').forEach(u=>u.textContent=u.dataset.m);const his=[...p.querySelectorAll('.l,.g')].filter(x=>on?(x.classList.contains('g')||!x.closest('.g')):x.classList.contains('l')).map(x=>x.classList.contains('g')?gt(x,'.l'):tx(x)).filter(Boolean);
  n++;if(JSON.stringify(mine)!==JSON.stringify(his))bad.push([ks[i],a.id,mine,his])}}return JSON.stringify([on,n,bad.length,bad.slice(0,2)])})()`)
 const sm=async(w,mod)=>{const r=JSON.parse(await same());ok(r[0]===mod&&r[1]===140&&r[2]===0,'each column equals its version\'s own page, '+w+' (Modern '+(mod?'on':'off')+', 7 versions by 20 verses)',JSON.stringify(r).slice(0,300))};await sm('1830 wording',false);await shot('c-all.png')
 await ev(`document.querySelector('.mod').click()`);await sm('Modern',true);await shot('c-modern.png')
 console.log('flow text in Modern',await ev(`document.querySelector('#v1-6 .flow').textContent.slice(0,200)`))
 // choices are kept; none chosen; marks only; only where they differ
 await go('analysis/compare/1-nephi.html','document.querySelectorAll("article").length>0');{const c=await ev(`document.querySelectorAll('.tg[aria-pressed=true]').length`),n=await ev(`document.querySelectorAll('.tg').length`),m=await ev(`document.body.classList.contains('aid')`);ok(c===n&&n>0&&m===false,'after a reload every chosen version is kept, and Modern is off',c+' of '+n+', Modern '+m)}
 await ev(`document.querySelectorAll('.tg').forEach(b=>b.click())`);{const r=await J(`[document.querySelectorAll('.cols').length,document.querySelector('#v1-1 .flow').textContent.length,document.querySelector('#credit').textContent.length]`);ok(r[0]===0&&r[1]>0&&r[2]===0,'none chosen: the text alone, no columns and no credit',JSON.stringify(r))}await shot('c-none.png')
 await ev(`localStorage.clear()`);await go('analysis/compare/jacob.html#v5-40','document.querySelectorAll("article").length>0')
 const top=`document.querySelector('#v5-40').getBoundingClientRect().top`;const t0=await ev(top)
 await ev(`document.querySelector('.tg[data-k=cola]').click()`);const t1=await ev(top);await ev(`(()=>{const s=document.querySelector('#show');s.value='marks';s.dispatchEvent(new Event('change',{bubbles:true}))})()`);const t2=await ev(top)
 await ev(`document.querySelector('.mod').click()`);const t3=await ev(top);await ev(`document.querySelector('#differ').click()`);const t4=await ev(`document.querySelector('#v5-40')?${top}:'verse hidden'`)
 ok([t1,t2,t3,t4].every(t=>t==='verse hidden'||Math.abs(t-t0)<3),'Jacob 5:40 stays in place through four changes',[t0,t1,t2,t3,t4].join(' '))
 await ev(`(()=>{const s=document.querySelector('#chapter');s.selectedIndex=5;s.dispatchEvent(new Event('change',{bubbles:true}))})()`);await zz(300);{const r=await J(`[location.hash,document.querySelector('#title').textContent]`);ok(r[0]==='#c6'&&r[1].trim()==='Jacob 6','the chapter menu opens Jacob 6',JSON.stringify(r))}
 await ev(`history.back()`);await zz(400);{const r=await J(`[location.hash,document.querySelector('#title').textContent]`);ok(r[0]==='#v5-40'&&r[1].trim()==='Jacob 5','Back returns to Jacob 5:40',JSON.stringify(r))}
 await ev(`document.querySelector('header .go').dispatchEvent(new Event('focus'))`);{const h=await ev(`document.querySelector('header .go').getAttribute('href')`);ok(h==='../../#jacob-5-40','the Reader link names the verse',h)}await ev(`document.querySelectorAll('.whole a')[2].dispatchEvent(new Event('focus'))`);{const h=await ev(`document.querySelectorAll('.whole a')[2].getAttribute('href')`);ok(h==='../clauses/jacob.html#v5-40','a whole-book link names the verse',h)}
 await ev(`localStorage.clear();localStorage.setItem('bomreader-light','1')`);await go('analysis/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0');await shot('c-light.png')
 await size(400,860,true);await go('analysis/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0');await shot('c-phone-light.png');{const o=await ev(`document.documentElement.scrollWidth-innerWidth`);ok(o===0,'phone width: no sideways scrolling',o)}
 await ev('localStorage.clear()');await go('analysis/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0');await shot('c-phone.png')
 await go('#1nephi-3-7',`document.querySelectorAll('#book-content-container .verse').length>0`);const L=`document.querySelector('.topbar-icons a')`;await ev(`${L}.dispatchEvent(new Event('focus'))`);{const h=await ev(`${L}.getAttribute('href')`);ok(h==='analysis/compare/1-nephi.html#v3-7','the reader\'s Analysis link names the verse',h)}
 await go('analysis/cola/1-nephi.html','true');console.log('tabs',await ev(`[...document.querySelectorAll('.ver .list>*')].map(x=>x.textContent).join(' ')`));await go('analysis/compare/','true');await shot('c-index.png')
 {const e=errors.filter(e=>!/favicon|manifest|sw\.js/.test(e));ok(e.length===0,'no errors on the pages',JSON.stringify(e.slice(0,6)))}
 console.log(fail?fail+' FAILED':'all passed');process.exitCode=fail?1:0
 ws.close()
}finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
