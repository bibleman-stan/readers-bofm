// Quick moves between verses, chapters and books keep the verse in place, and a book shown from the earlier saved copy
// is labelled as such. node rapid.mjs <work> <base url of site-new>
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
 const where=()=>ev(`location.pathname+location.hash`), J=async e=>JSON.parse(await ev(`JSON.stringify(${e})`))
 let fail=0;const ok=(c,n,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+n+(x!==''?' | '+x:''))}
 const verse=async(b,r)=>{const e=`(()=>{const v=[...document.querySelectorAll('#book-${b} .verse')].find(v=>v.querySelector('.verse-num')?.textContent.trim()==='${r}');return v&&v.getClientRects().length?Math.round(v.getBoundingClientRect().top):null})()`;let last,same=0,top=null;for(let i=0;i<200&&same<8;i++){top=await ev(e);same=top!==null&&top===last?same+1:0;last=top;await zz(50)}return top}
 const settled=async()=>{await still();await zz(1500);await still()}
 const lands=async(b,r,name)=>{const l=await verse(b,r);ok(l!==null&&l>=40&&l<200,name+': '+b+' '+r+' at the top','top '+l+', address '+await where());ok(await where()===`/1830/reader/#${b}-${r.replace(':','-')}`||(await where()).endsWith(`#${b}-${r.replace(':','-')}`),name+': the address keeps the verse',await where())}
 await cmd('Page.bringToFront')
 // CodBM's case: Alma 1:3 -> 2:3 -> 3:3 -> 2:3, about 1.15 s apart, in the same tab
 for(const gap of [1150,600,250]){
  await go('#alma-1-3',`document.querySelector('#book-alma .verse')`);await verse('alma','1:3')
  for(const h of ['alma-2-3','alma-3-3','alma-2-3']){await ev(`location.hash='#${h}'`);await zz(gap)}
  await settled();await lands('alma','2:3','jumps '+gap+' ms apart')
  await cmd('Page.reload');await ready(`document.querySelector('#book-alma .verse')`);await lands('alma','2:3','after reload ('+gap+' ms)')}
 // across books and back, then reload
 await go('#alma-2-3',`document.querySelector('#book-alma .verse')`);await verse('alma','2:3')
 for(const h of ['helaman-1-1','alma-2-3']){await ev(`location.hash='#${h}'`);await zz(1150)}
 await settled();await lands('alma','2:3','to Helaman and back')
 await cmd('Page.reload');await ready(`document.querySelector('#book-alma .verse')`);await lands('alma','2:3','to Helaman and back, after reload')
 // through the verse menu, quickly: Alma 5:3 then 7:3
 for(const c of [5,7]){await ev(`document.querySelector('[aria-label=Menu]').click()`);await zz(300);if(!await ev(`!!document.querySelector('#nav-ch-grid-alma.visible')`))await ev(`document.querySelector('.nav-book-row[data-book=alma]').click()`);await zz(200);await ev(`[...document.querySelectorAll('.nav-ch')].find(e=>e.getAttribute('aria-label')==='Alma ${c}').click()`);await until(()=>ev(`[...document.querySelectorAll('button,[tabindex]')].some(e=>e.getClientRects().length&&e.getAttribute('aria-label')==='Alma ${c}:3')`));await ev(`[...document.querySelectorAll('button,[tabindex]')].find(e=>e.getClientRects().length&&e.getAttribute('aria-label')==='Alma ${c}:3').click()`);await zz(400)}
 await settled();await lands('alma','7:3','verse menu twice in 0.4 s')
 // a search result opening a book shown from the earlier saved copy is labelled
 await ev(`document.getElementById('book-alma').classList.add('earlier')`)
 await ev(`openSearch()`);await until(()=>ev(`document.activeElement.id==='search-input'`));await cmd('Input.insertText',{text:'Korihor'})
 {const sig=()=>ev(`[...document.querySelectorAll('#search-results .search-result-ref')].map(e=>e.textContent).join('|')`);let a='',n=0;for(let i=0;i<200&&n<10;i++){const s=await sig();n=s&&s===a?n+1:0;a=s;await zz(100)}}
 const ref=await ev(`document.querySelector('#search-results .search-result-ref span').textContent`)
 await ev(`document.querySelector('#search-results .search-result').click()`);await settled()
 const flag=await J(`(()=>{const f=document.getElementById('earlier-flag'),r=f.getBoundingClientRect();return {text:f.textContent,shown:f.style.display,left:r.left,right:r.right,w:innerWidth}})()`)
 ok(flag.shown==='block'&&/Search used the new edition/.test(flag.text),'search into the earlier copy is labelled',ref+' | '+flag.text)
 ok(flag.left>=0&&flag.right<=flag.w,'the label fits the screen',JSON.stringify(flag))
 await ev(`location.hash='#helaman-1-1'`);await settled()
 const off=await J(`(()=>{const f=document.getElementById('earlier-flag');return {text:f.textContent,shown:f.style.display}})()`)
 ok(off.shown==='none'&&off.text==='Saved copy of the earlier edition','leaving that book hides the label and resets it',JSON.stringify(off))
 // CodBM's case: search into an earlier copy, then scroll on into the next book, also an earlier copy: the plain label
 await ev(`document.getElementById('book-alma').classList.add('earlier')`);await ev(`document.getElementById('book-helaman').classList.add('earlier')`)
 await ev(`openSearch()`);await until(()=>ev(`document.activeElement.id==='search-input'`));await ev(`document.getElementById('search-input').select()`);await cmd('Input.insertText',{text:'Hagoth'})
 {const sig=()=>ev(`[...document.querySelectorAll('#search-results .search-result-ref')].map(e=>e.textContent).join('|')`);let a='',n=0;for(let i=0;i<200&&n<10;i++){const s=await sig();n=s&&s===a?n+1:0;a=s;await zz(100)}}
 const ref2=await ev(`document.querySelector('#search-results .search-result-ref span').textContent`)
 await ev(`document.querySelector('#search-results .search-result').click()`);await settled()
 const f1=await J(`(()=>{const f=document.getElementById('earlier-flag');return {text:f.textContent,shown:f.style.display}})()`)
 ok(f1.shown==='block'&&/Search used/.test(f1.text),'searched into earlier Alma: the search wording',ref2+' | '+f1.text)
 const mid=()=>ev(`(()=>{const e=document.elementFromPoint(innerWidth/2,innerHeight/2);const b=e&&e.closest('.book-content');return b?b.id:''})()`)
 let m='';for(let i=0;i<120&&(m=await mid())!=='book-helaman';i++){await ev(`scrollBy(0,350)`);await zz(120)}
 await zz(400)
 const f2=await J(`(()=>{const f=document.getElementById('earlier-flag');return {text:f.textContent,shown:f.style.display}})()`)
 ok(m==='book-helaman'&&f2.shown==='block'&&f2.text==='Saved copy of the earlier edition','scrolled on into earlier Helaman: the plain label',m+' | '+JSON.stringify(f2))
 for(let i=0;i<120&&(m=await mid())!=='book-alma';i++){await ev(`scrollBy(0,-350)`);await zz(120)}
 await zz(400)
 const f3=await J(`(()=>{const f=document.getElementById('earlier-flag');return {text:f.textContent,shown:f.style.display}})()`)
 ok(m==='book-alma'&&f3.text==='Saved copy of the earlier edition','back in Alma by scrolling: still the plain label (the search is over)',m+' | '+JSON.stringify(f3))
 await ev(`document.getElementById('book-alma').classList.remove('earlier')`);await ev(`document.getElementById('book-helaman').classList.remove('earlier')`)
 // offline: books saved but a search file missing keeps Download All open, after a reload too
 await until(()=>ev(`!!navigator.serviceWorker.controller`))
 const st=()=>J(`({status:document.getElementById('offline-status').textContent,btn:document.getElementById('offline-btn').textContent,off:document.getElementById('offline-btn').disabled,note:(document.getElementById('offline-progress-text')||{}).textContent||''})`)
 const status=async want=>{let s;for(let i=0;i<100;i++){await ev(`checkOfflineStatus()`);await zz(150);s=await st();if(want(s))break}return s}
 await ev(`downloadAllForOffline()`);await until(()=>ev(`/Ready|could not/.test(document.getElementById('offline-progress-text').textContent)`))
 let s=await status(s=>s.off);ok(s.off&&s.btn==='Saved'&&/All 15 books saved$/.test(s.status),'all saved: Download All is done',JSON.stringify(s))
 const gone=await ev(`(async()=>{for(const k of await caches.keys()){const c=await caches.open(k);for(const r of await c.keys())if(/search_index/.test(r.url)){await c.delete(r);return r.url.replace(location.origin,'')}}return ''})()`)
 await cmd('Page.reload');await ready(`document.querySelector('.book-content .verse')`);await until(()=>ev(`!!navigator.serviceWorker.controller`))
 s=await status(s=>/search/.test(s.status));ok(gone&&!s.off&&s.btn==='Download All'&&/search not saved/.test(s.status),'search file missing, after reload: Settings says so and offers Download All','removed '+gone+' | '+JSON.stringify(s))
 await ev(`downloadAllForOffline()`);await until(()=>ev(`/Ready|could not/.test(document.getElementById('offline-progress-text').textContent)`))
 s=await status(s=>s.off);ok(s.off&&/All 15 books saved$/.test(s.status)&&/Ready/.test(s.note),'Download All again saves search and closes',JSON.stringify(s))
 console.log(fail?fail+' FAILED':'all passed');process.exitCode=fail?1:0;console.log('errors',errors.filter(e=>!/favicon/.test(e)));ws.close()
}finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
