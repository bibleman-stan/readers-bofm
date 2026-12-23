// The Compare pages: each column equals that version's own page, whole chapter, both wordings; the choices are kept.
// node cmp.mjs <work> <base url of site-new>
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync} from 'node:fs'; import {join} from 'node:path'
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
 const cmd=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))})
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
 await go('1830/','true');await ev('localStorage.clear()')
 await size(1500,1000,false);await go('1830/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0')
 console.log('arrive',await J(`[location.hash,document.querySelector('#title').textContent,document.querySelector('#v1-6').getBoundingClientRect().top,document.querySelector('.ver').getBoundingClientRect().bottom,document.querySelectorAll('#v1-6 .cols>div').length]`))
 console.log('count line',await ev(`document.querySelector('#v1-6 .ref').textContent`),'| credit:',await ev(`document.querySelector('#credit').textContent.slice(0,60)`))
 await shot('c-dark.png')
 // the columns against each version's own page, whole chapter, both wordings
 const same=async()=>ev(`(async()=>{const on=document.body.classList.contains('aid');let bad=[],n=0;for(const b of document.querySelectorAll('.tg'))if(b.getAttribute('aria-pressed')!=='true')b.click();
  const ks=[...document.querySelectorAll('.tg')].map(b=>b.dataset.k);for(let i=0;i<ks.length;i++){const d=new DOMParser().parseFromString(await (await fetch('../'+ks[i]+'/1-nephi.html')).text(),'text/html');
  for(const a of document.querySelectorAll('article')){const col=a.querySelectorAll('.cols>div')[i],mine=[...col.querySelectorAll(':scope>div')].filter(x=>!x.hidden).map(x=>x.textContent.trim().replace(/\\s+/g,' '));
  const p=d.getElementById(a.id);if(on)p.querySelectorAll('.sw').forEach(u=>u.textContent=u.dataset.m);const his=[...p.querySelectorAll('.l')].map(x=>x.textContent.trim().replace(/\\s+/g,' ')).filter(Boolean);
  n++;if(JSON.stringify(mine)!==JSON.stringify(his))bad.push([ks[i],a.id,mine,his])}}return JSON.stringify([on,n,bad.length,bad.slice(0,2)])})()`)
 console.log('columns = version pages',await same());await shot('c-all.png')
 await ev(`document.querySelector('.mod').click()`);console.log('with Modern',await same());await shot('c-modern.png')
 console.log('flow text in Modern',await ev(`document.querySelector('#v1-6 .flow').textContent.slice(0,200)`))
 // choices are kept; none chosen; marks only; only where they differ
 await go('1830/compare/1-nephi.html','document.querySelectorAll("article").length>0');console.log('after reload: chosen',await ev(`document.querySelectorAll('.tg[aria-pressed=true]').length`),'modern',await ev(`document.body.classList.contains('aid')`))
 await ev(`document.querySelectorAll('.tg').forEach(b=>b.click())`);console.log('none chosen:',await J(`[document.querySelectorAll('.cols').length,document.querySelector('#v1-1 .flow').textContent.length,document.querySelector('#credit').textContent.length]`));await shot('c-none.png')
 await ev(`localStorage.clear()`);await go('1830/compare/jacob.html#v5-40','document.querySelectorAll("article").length>0')
 const top=`document.querySelector('#v5-40').getBoundingClientRect().top`;const t0=await ev(top)
 await ev(`document.querySelector('.tg[data-k=cola]').click()`);const t1=await ev(top);await ev(`(()=>{const s=document.querySelector('#show');s.value='marks';s.dispatchEvent(new Event('change',{bubbles:true}))})()`);const t2=await ev(top)
 await ev(`document.querySelector('.mod').click()`);const t3=await ev(top);await ev(`document.querySelector('#differ').click()`);const t4=await ev(`document.querySelector('#v5-40')?${top}:'verse hidden'`)
 console.log('verse 5:40 stays at',t0,t1,t2,t3,t4,'shown',await ev(`document.querySelectorAll('article').length`))
 await ev(`(()=>{const s=document.querySelector('#chapter');s.selectedIndex=5;s.dispatchEvent(new Event('change',{bubbles:true}))})()`);await zz(300);console.log('chapter menu',await J(`[location.hash,document.querySelector('#title').textContent,scrollY]`))
 await ev(`history.back()`);await zz(400);console.log('back',await J(`[location.hash,document.querySelector('#title').textContent]`))
 await ev(`document.querySelector('header .go').dispatchEvent(new Event('focus'))`);console.log('Reader link',await ev(`document.querySelector('header .go').getAttribute('href')`));await ev(`document.querySelectorAll('.whole a')[2].dispatchEvent(new Event('focus'))`);console.log('whole-book link',await ev(`document.querySelectorAll('.whole a')[2].getAttribute('href')`))
 await ev(`localStorage.clear();localStorage.setItem('bomreader-light','1')`);await go('1830/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0');await shot('c-light.png')
 await size(400,860,true);await go('1830/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0');await shot('c-phone-light.png');console.log('phone sideways overflow',await ev(`document.documentElement.scrollWidth-innerWidth`))
 await ev('localStorage.clear()');await go('1830/compare/1-nephi.html#v1-6','document.querySelectorAll("article").length>0');await shot('c-phone.png')
 await go('#1nephi-3-7',`document.querySelectorAll('#book-content-container .verse').length>0`);const L=`document.querySelector('.topbar-icons a')`;await ev(`${L}.dispatchEvent(new Event('focus'))`);console.log('Analysis link from the reader',await ev(`${L}.getAttribute('href')`))
 await go('1830/cola/1-nephi.html','true');console.log('tabs',await ev(`[...document.querySelectorAll('.ver .list>*')].map(x=>x.textContent).join(' ')`));await go('1830/compare/','true');await shot('c-index.png')
 console.log('errors:',errors.filter(e=>!/favicon|manifest|sw\.js/.test(e)).slice(0,6))
 ws.close()
}finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
