// The Analysis concordance under the reader's offline worker (F175): with the worker in control, the search page at
// /analysis/search/ finds verses, and nothing of it is kept in any store of the reader's: the worker leaves its addresses to
// the browser, so its 2.4 MB of book scripts never fill a reader's offline space. node search-page.mjs <work> <base url>
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync} from 'node:fs'; import {join} from 'node:path'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step and the time
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const base=process.argv[3]; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const pf=join(dir,'DevToolsActivePort')
const until=async(f,n='',tries=300)=>{for(let i=0;i<tries;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+(n||f))}
let fails=0;const ok=(c,what,info='')=>{console.log((c?'ok   ':'FAIL ')+what+(info!==''?' | '+info:''));if(!c)fails++}
try{
 const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0])
 const t=await until(async()=>(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'))
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const w={}, errors=[]
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result);delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
 const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
 const ev=async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value
 await cmd('Runtime.enable')
 await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true})
 // the reader first, until its worker controls the page
 await cmd('Page.navigate',{url:base});await until(()=>ev(`document.readyState==="complete"`),'the reader')
 await until(()=>ev(`navigator.serviceWorker.ready.then(()=>true)`),'the worker ready')
 await cmd('Page.reload');await until(()=>ev(`document.readyState==="complete"&&!!navigator.serviceWorker.controller`),'the worker in control')
 // the search page, a search in Mosiah, with the worker in control
 await cmd('Page.navigate',{url:base+'analysis/search/'});await until(()=>ev(`document.readyState==="complete"&&!!document.getElementById('q')`),'the search page')
 ok(await ev(`!!navigator.serviceWorker.controller`),'the reader\'s worker controls the search page')
 const book=await ev(`(()=>{const s=document.getElementById('book');const o=[...s.options].find(o=>/Mosiah/.test(o.textContent));if(!o)return '';s.value=o.value;s.dispatchEvent(new Event('change'));return o.value})()`)
 ok(!!book,'Mosiah can be chosen',book)
 await ev(`(()=>{const q=document.getElementById('q');q.value='faith';q.dispatchEvent(new Event('input'));const f=q.form;if(f&&f.requestSubmit)f.requestSubmit();else document.getElementById('search').click()})()`)
 const loaded=await until(()=>ev(`performance.getEntriesByType('resource').map(e=>e.name).filter(n=>/\\/analysis\\/search\\/book-\\d+-[0-9a-f]{12}\\.js$/.test(n)).length`),'the book script',400).catch(()=>0)
 const names=await ev(`performance.getEntriesByType('resource').map(e=>new URL(e.name).pathname.split('/').pop()).join(' ')`)
 ok(loaded>=1,'its book script was fetched',loaded+' | '+String(names).slice(0,300))
 const shown=await until(()=>ev(`/Mosiah \\d+:\\d+/.test(document.getElementById('results').textContent)`),'results',400).catch(()=>false)
 ok(shown,'a search for "faith" in Mosiah shows verses of Mosiah',(await ev(`document.getElementById('results').textContent`)||'').slice(0,160))
 // F189: the visual builder's proximity example, after the single-book check. At least one hit, and the count in the
 // status is the number of marks shown when it is 40 or fewer (one page); the exact count (11 under UD62) is atu-method's
 // to check against the text and trees of the day (combine-check.py, browser.cjs), so a corrected part of speech does
 // not stop a good data release here (ClAM)
 const built=await ev(`(()=>{const get=id=>document.getElementById(id);get('book').value='';get('build').click();get('proximity').click();get('apply').click();return true})()`)
 ok(built,'the editable proximity example is available')
 if(built){
   const matches=await until(()=>ev(`(()=>{const marks=[...document.querySelectorAll('.hit mark')];return document.getElementById('q').value==='printed:commanded near5(pos:ADJ)'&&(()=>{const n=+((document.querySelector('#status strong')||{}).textContent||'').replace(/[^0-9]/g,'');return n>=1&&marks.length>=1&&(n>40||marks.length===n)})()&&marks.every(m=>/^commanded$/i.test(m.textContent))&&document.activeElement===document.querySelector('#tabs [aria-pressed=true]')})()`),'proximity results',400).catch(()=>false)
   ok(matches,'commanded within five printed words of an adjective: at least one hit, the status count equal to the marks shown, the results focused')
 }
 // the address without its last slash, which the site sends on to the page (CodBM's case on 0de213b)
 const bare=await ev(`fetch('/analysis/search').then(r=>r.ok+' '+new URL(r.url).pathname).catch(e=>'error '+e.message)`)
 ok(/^true \/analysis\/search\/$/.test(String(bare)),'/analysis/search is sent on to the page',bare)
 await zz(1500)
 // every store on the site: nothing at /analysis/search or under it
 const kept=await ev(`(async()=>{const out=[];for(const k of await caches.keys()){for(const r of await (await caches.open(k)).keys()){const p=new URL(r.url).pathname;if(p==='/analysis/search'||p.startsWith('/analysis/search/'))out.push(k+' '+p)}}return out})()`)
 ok(Array.isArray(kept)&&kept.length===0,'no store holds a file of the search page, or its address without the slash',JSON.stringify(kept).slice(0,300))
 const stores=await ev(`caches.keys().then(k=>k.length)`)
 ok(stores>=1,'the reader\'s own store is there (the test looked in a real one)',stores)
 ok(!errors.length,'no script errors',errors.join(' / '))
}catch(e){console.log('FAIL stopped: '+e.message);fails++}
finally{ch.kill();await zz(300);try{rmSync(dir,{recursive:true,force:true})}catch{}}
console.log(fails?fails+' FAILED':'all passed');process.exit(fails?1:0)
