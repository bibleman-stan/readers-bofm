// Every drawn line of every view, Modern on and off: no line split, glued or left alone where its rule does not allow it.
// Prints counts; compare with the same run on site-old. node joins.mjs <work> <base url of a site>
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
 const drawn=async e=>{await until(()=>ev(`document.readyState==="complete"&&(${e})`));await ev(`document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1)))))`)}
 const go=async(u,e)=>{await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+u});await (u.includes("#")?ready(e):drawn(e))}
 const click=async sel=>{const p=JSON.parse(await ev(`(()=>{const r=document.querySelector('${sel}').getBoundingClientRect();return JSON.stringify([r.x+r.width/2,r.y+r.height/2])})()`));for(const ty of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type:ty,x:p[0],y:p[1],button:'left',clickCount:1})}
 const where=()=>ev(`location.pathname+location.hash`)
 const look=sel=>ev(`(()=>{const q=[...document.querySelectorAll('${sel}')].filter(e=>e.getClientRects().length);const f=e=>{if(!e)return 'none found';const c=getComputedStyle(e);return c.color+' '+c.textDecorationLine+' '+c.textDecorationStyle};return 'ordinary: '+f(q.find(e=>!/quiet|\\bq\\b/.test(e.className)))+' | common: '+f(q.find(e=>/quiet|\\bq\\b/.test(e.className)))})()`)
 const J=async e=>JSON.parse(await ev(`JSON.stringify(${e})`)),size=(w,h)=>cmd('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:2,mobile:true})
 const over=()=>ev(`document.documentElement.scrollWidth-innerWidth`)

 await size(400,860);let fail=0;const check=(n,ok,x='')=>{if(!ok)fail++;console.log(ok?'ok  ':'FAIL',n,x)}
 const JO=`const J=new Set('and but or nor for yet that if because as soon wherefore therefore nevertheless moreover now then thus also again even yea inasmuch insomuch'.split(' '));const ws=s=>s.split(/\\s+|--|\\u2014/).map(w=>w.toLowerCase().replace(/[^a-z]/g,'')).filter(w=>w);const only=s=>{const w=ws(s);return w.length>0&&w.every(x=>J.has(x))};`
 // one row per drawn line of a verse: G = group selector, L = line selector, V = verse selector, on = Modern on
 const scan=(G,L,V,on,orig)=>J(`(()=>{${JO}const o={rows:0,groups:0,parts:0,split:0,glued:0,lone:0,loneKept:0,needless:0,notBlock:0};
  const plain=e=>{const c=e.cloneNode(true);c.querySelectorAll('${orig[0]}').forEach(u=>{u.textContent=u.getAttribute('${orig[1]}')??u.textContent});return c.textContent};
  document.querySelectorAll('${V}').forEach(v=>{if(!v.getClientRects().length)return;const ls=[...v.querySelectorAll('${G},${L}')].filter(e=>${on}?!(e.matches('${L}')&&!e.matches('${G}')&&e.closest('${G}')):!e.matches('${G}')).filter(e=>${on}&&e.matches('${G}')||e.getClientRects().length);
   ls.forEach((l,i)=>{o.rows++;const g=l.matches('${G}');
    if(g){o.groups++;const k=[...l.children].filter(c=>c.getClientRects().length);o.parts+=k.length;const it=l.innerText.replace(/\\u00a0/g,' ').trim();if(/\\n/.test(it))o.split++;
     if(ws(it).join(' ')!==k.map(c=>ws(c.textContent).join(' ')).filter(x=>x).join(' '))o.glued++;
     if(!only(k.slice(0,-1).map(c=>c.textContent).join(' ')))o.needless++}
    else if(getComputedStyle(l).display!=='block')o.notBlock++;
    if(i<ls.length-1&&only(l.textContent)){if(only(plain(l)))o.loneKept++;else o.lone++}})});return o})()`)
 const good=(n,r,on)=>check(n,!r.split&&!r.glued&&!r.needless&&!r.notBlock&&(on?!r.lone:!r.groups),JSON.stringify(r))
 await go('analysis/edu-trained/1-nephi.html','true');if(!await ev(`document.body.classList.contains('aid')`))await ev(`document.querySelector('.mod').click()`)
 await ev(`(()=>{const g=document.querySelector('.g');[...g.childNodes].forEach(n=>{if(n.nodeType===3)n.remove()})})()`);check('the test catches a missing space',(await scan('.g','.l','.v',true,['u.sw','data-o'])).glued===1)
 const books=['1-nephi','2-nephi','jacob','enos','jarom','omni','words-of-mormon','mosiah','alma','helaman','3-nephi','4-nephi','mormon','ether','moroni']
 for(const pg of ['clauses','edu-trained','discourse-units','speech-units','cola','predicted-pauses','printers-marks']){
  const T={},U={};let heights=0
  for(const bk of books){await go('analysis/'+pg+'/'+bk+'.html','true');if(await ev(`document.body.classList.contains('aid')`))await ev(`document.querySelector('.mod').click()`)
   const h0=await ev('document.body.scrollHeight');let r=await scan('.g','.l','.v',false,['u.sw','data-o']);for(const k in r)U[k]=(U[k]||0)+r[k]
   await ev(`document.querySelector('.mod').click()`);r=await scan('.g','.l','.v',true,['u.sw','data-o']);for(const k in r)T[k]=(T[k]||0)+r[k]
   await ev(`document.querySelector('.mod').click()`);if(await ev('document.body.scrollHeight')!==h0)heights++}
  good(pg+' Modern on',T,true);good(pg+' Modern off',U,false);check(pg+' turning Modern off puts every page back',heights===0)
 }
 // Compare, every version on
 await ev(`localStorage.setItem('bomreader-compare','clauses,discourse-units,edu-trained,cola,speech-units,printers-marks,predicted-pauses');localStorage.setItem('bomreader-modern','0')`)
 const C={},D={};let wrong=0
 for(const [bk,n] of [['1-nephi',22],['alma',12],['3-nephi',10]]){await cmd('Page.navigate',{url:'about:blank'});await go('analysis/compare/'+bk+'.html',"document.querySelectorAll('article').length>0")
  for(let c=1;c<=n;c++){await ev(`location.hash='c${c}'`);await until(()=>ev(`new RegExp(' ${c}$').test(document.querySelector('#title').textContent)`));
   let r=await scan('.g','.cols>div>div:not(.g),.g>div','article',false,['u.sw','data-o']);for(const k in r)D[k]=(D[k]||0)+r[k];const h=await ev('document.body.scrollHeight')
   await ev(`document.querySelector('.mod').click()`);
   r=await J(`(()=>{const o=[];document.querySelectorAll('.cols>div').forEach(d=>o.push(1));return o.length})()`);
   // each column is its own verse for the rule
   r=await scan('.g','.cols>div>div:not(.g),.g>div','.cols>div',true,['u.sw','data-o']);for(const k in r)C[k]=(C[k]||0)+r[k]
   await ev(`document.querySelector('.mod').click()`);if(await ev('document.body.scrollHeight')!==h)wrong++}}
 good('Compare Modern on',C,true);good('Compare Modern off',D,false);check('Compare goes back',wrong===0);check('Compare sideways',(await over())===0)
 await ev(`localStorage.setItem('bomreader-modern','1')`);await go('analysis/compare/1-nephi.html#v1-7',"document.querySelectorAll('article').length>0");check('Compare opens with Modern off',await ev(`document.querySelector('.mod').getAttribute('aria-pressed')!=='true'&&!document.querySelector('u.sw.on,.aid')`));await ev(`document.querySelector('.mod').click()`);check('Compare leaves the reader setting alone',await ev(`localStorage.getItem('bomreader-modern')`)==='1');await shot('join-compare.png')
 await go('analysis/edu-trained/1-nephi.html#v1-7','true');await shot('join-edu.png')
 // the preview
 await ev(`localStorage.setItem('bomreader-modern','0')`)
 for(const bk of ['1nephi','mosiah','alma','helaman','3nephi','ether']){await cmd('Page.navigate',{url:'about:blank'});await go('#'+bk,`document.querySelectorAll('#book-${bk} .verse').length>0`)
  await ev(`document.querySelectorAll('#book-${bk} .chapter-content').forEach(c=>c.style.display='block');document.body.classList.remove('transitions-enabled')`);await zz(300)
  // The gap between real lines is 1.5em of a line's own text (25.5 px at the default 17 px). The 1.5 is fixed here;
  // the pixels come from the line's computed font size (CodAM).
  // F228: every reading is taken with its chapter scrolled to the window top. Far down a long book (Alma, ~600,000
  // px) Chrome keeps positions to 1/16 px or coarser, so a verse read there rounds by where the book starts on the
  // page, not by its own lines (the e2165a5 short run: Mosiah above became shorter and one Alma verse fell 3/16 px
  // off). Each verse is read once; the count and the farthest reading from the window top are checked.
  // Joining two lines removes a gap. Check each mode against the target independently.
  const fontPx=await ev(`parseFloat(getComputedStyle(document.querySelector('#book-${bk} .line')).fontSize)`)
  const expectedGap=1.5*fontPx, gapTolerance=1/16, endTolerance=1/8
  const validGaps=xs=>xs.length>0&&xs.every(x=>Number.isFinite(x)&&Math.abs(x-expectedGap)<=gapTolerance)
  // The last block should meet the verse bottom. Bound both offsets and their change.
  const sameEnds=(a,b)=>a.length>0&&a.length===b.length&&a.every((x,i)=>
   Number.isFinite(x)&&Number.isFinite(b[i])&&Math.max(Math.abs(x),Math.abs(b[i]),Math.abs(x-b[i]))<=endTolerance)
  const range=a=>a.length ? [Math.min(...a),Math.max(...a)].join("..") : "empty"
  const V='#book-'+bk+' .verse'
  // byChapter runs a measure over each chapter's verses with that chapter at the window top, then puts the window back.
  // It returns the readings in verse order, how many verses it read, how many the book has, and the farthest reading.
  const byChapter=measure=>ev(`(()=>{const y0=scrollY,vs=[...document.querySelectorAll('${V}')],groups=new Map();let far=0,n=0;const o=[]
   vs.forEach(v=>{const c=v.closest('.chapter-content')||v;if(!groups.has(c))groups.set(c,[]);groups.get(c).push(v)})
   const at=r=>{far=Math.max(far,Math.abs(r.top),Math.abs(r.bottom));return r}
   for(const [c,list] of groups){window.scrollTo({top:scrollY+c.getBoundingClientRect().top,behavior:'instant'});list.forEach(v=>{n++;(${measure})(v,o,at)})}
   window.scrollTo({top:y0,behavior:'instant'});return {o,n,all:vs.length,far}})()`)
  const covered=m=>m.n===m.all&&m.all>0&&m.far<65536
  const gaps=()=>byChapter(`(v,o,at)=>{const on=document.body.classList.contains('aid-active');let p=null;[...v.querySelectorAll('.line-g,.line')].filter(e=>on?!(e.matches('.line')&&e.closest('.line-g')):e.matches('.line')).forEach(e=>{const b=at(e.getBoundingClientRect());if(p!==null){o.push(b.top-p)}p=b.bottom})}`)
  const last=()=>byChapter(`(v,o,at)=>{const e=[...v.querySelectorAll('.line,.line-g')].filter(x=>getComputedStyle(x).display==='block').pop();if(e){o.push(at(v.getBoundingClientRect()).bottom-at(e.getBoundingClientRect()).bottom)}}`)
  const r0=await scan('.line-g','.line',V,false,['.swap','data-orig']),G0=await gaps(),L0=await last(),g0=G0.o,l0=L0.o,h0=await ev(`document.querySelector('#book-${bk}').offsetHeight`)
  await ev('toggleAid()');await zz(300);const r1=await scan('.line-g','.line',V,true,['.swap','data-orig']),G1=await gaps(),L1=await last(),g1=G1.o,l1=L1.o;if(bk==='1nephi'){await ev(`document.querySelector('.line-g').scrollIntoView({block:'center'})`);await shot('join-reader.png')}
  await ev('toggleAid()');await zz(300);const h1=await ev(`document.querySelector('#book-${bk}').offsetHeight`)
  good('preview '+bk+' on',r1,true);good('preview '+bk+' off',r0,false);check('preview '+bk+' spacing',validGaps(g0)&&validGaps(g1)&&sameEnds(l0,l1)&&h0===h1,['expected '+expectedGap,range(g0),range(g1),range(l0),range(l1),h0,h1].join(' | '))
  check('preview '+bk+' every verse read near the window top',[G0,L0,G1,L1].every(covered),[G0,L0,G1,L1].map(m=>m.n+'/'+m.all+' far '+m.far).join(' | '))
 }
 console.log(fail?fail+' FAILED':'all passed');process.exitCode=fail?1:0
 console.log('errors:',errors.filter(e=>!/favicon|manifest|sw\.js/.test(e)).slice(0,6))
 ws.close()
}finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
