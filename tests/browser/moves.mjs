// Every short sequence of the reader's moves, in order, then random walks (F74, F75, F76; ClAM's walk.mjs, atu-method
// reviews/2026-12-23-site-e507f2f, gave the checks). node moves.mjs <work> <site folder> <group>
// Groups, each a test of its own in run.sh so that each stays within its time: quick-front, quick-verse, quick-intro,
// late-front, late-verse, walks. Each runs itself as 6 parts at once; node moves.mjs <work> <site> <group> <part> <of>
// runs one part.
// Moves: open a verse from the menu, Home, About, "Back to reading", a book's Intro, its Back button, "Read BOOK",
// the browser's Back and Forward, reload, and (with a late book) waiting. After every settled move: one view is shown (a
// book, the front page, About or the introductions); the address and the top bar name it; the reader holds the
// history entry it is on; a move that opens a book adds one entry, and Back and Forward return to the place they left.
// quick: every sequence of 4 moves at 764 px and of 3 at 420 px, from the front page, from a verse and from
//        #introductions (a shared address), books on time.
// late:  every sequence of 4 moves after a book asked for 2.5 s late, from the front page and from a verse, with
//        waiting as a move (once), at 764 px; the book must be shown, or the place left for, once it has come.
// walks: fixed seeds, books 0 to 7 s late, at 764 and 420 px.
//        quick and late, from the front page and a verse, also run the named longer sequences (NAMED): Intro, its Back, Back, Intro, Read.
// mix:   ClAM's mixed walks (atu-method reviews/2026-12-23-site-d996556/mix.mjs, its mix() taken verbatim): 24 seeds
//        at 764 and 420 px, 16 moves each from six starting addresses (some with a "?" part), with verse jumps, held
//        arrow keys, a query, Back twice, Forward then Back; books on time, late, or with their body sent late (F83,
//        F84). SEEDS=n and ONLYSEEDS=5,7 narrow it.
// KNOWN lists faults the live site has too, by their number in the shared register; they are counted, not failed.
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'
import {fileURLToPath} from 'node:url'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const W0=process.argv[2], SITE=process.argv[3]||'site-new', GROUP=process.argv[4], PARTS=6; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const GROUPS=['quick-front','quick-verse','quick-intro','late-front','late-verse','walks','mix']
if(!W0||!GROUPS.includes(GROUP)){console.log('node moves.mjs <work> <site folder> <'+GROUPS.join('|')+'>');process.exit(2)}
if(process.argv[5]===undefined){    // the whole group: its parts at once, each in its own Chrome
 const kids=[...Array(PARTS).keys()].map(p=>new Promise(r=>{const c=spawn(process.execPath,[fileURLToPath(import.meta.url),W0,SITE,GROUP,String(p),String(PARTS)],{stdio:['ignore','pipe','inherit']});let o='';c.stdout.on('data',d=>o+=d);c.on('close',code=>r({code,o}))}))
 const res=await Promise.all(kids);for(const r of res)process.stdout.write(r.o)
 // a part counts only with exit 0 and its whole closing line, for its group and number, every run done and none failed:
 // six parts ending with exit 0 and no output must not make "all passed" (CodBM, F134); read once its output has closed
 const bad=res.filter((r,p)=>r.code!==0||!new RegExp(`^${GROUP} part ${p} of ${PARTS}: (\\d+) runs of \\1, \\d+ checks, 0 failed(, known \\(live too\\): .*)?$`,'m').test(r.o)).length
 console.log(bad?`${bad} of ${PARTS} parts failed`:'all passed');process.exit(bad?1:0)}
const PART=+process.argv[5], OF=+process.argv[6]
const KNOWN=[]    // [F-number, what, test(where, fault, state)]: none yet
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}
let delay=()=>0, bodyDelay=()=>0
const srv=http.createServer(async(q,r)=>{const p=decodeURIComponent(new URL(q.url,'http://x').pathname);const d=delay(p);if(d)await zz(d)
 let f=join(W0,SITE,p);try{if(statSync(f).isDirectory())f=join(f,'index.html');const bd=bodyDelay(p);r.writeHead(200,{'Content-Type':T[extname(f)]||'application/octet-stream','Cache-Control':'no-store'});if(bd){r.flushHeaders();await zz(bd)}r.end(readFileSync(f))}catch{r.writeHead(404);r.end()}})
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const B=`http://127.0.0.1:${srv.address().port}/`

// the sequences, from a model of the views and the history entries (an About entry shows the front page again)
function choices(m,late){const v=m.e[m.i],o=[];if(v!=='intro')o.push('open');if(v==='book')o.push('home');if(v==='home')o.push('about')
 if(v==='about')o.push('backread','home');if(v==='home'||v==='book')o.push('intro');if(v==='intro')o.push('introback','readintro')
 if(m.i>0)o.push('back');if(m.i<m.e.length-1)o.push('forward');if(late){if(!m.waited)o.push('wait')}else o.push('reload');return o}
function step(m,mv){const e=m.e.slice();let i=m.i;const add=v=>{e.length=i+1;e.push(v);i++}
 if(mv==='backread'&&!m.asked)e[i]='home';else if(mv==='open'||mv==='readintro'||mv==='backread')add('book');else if(mv==='home'||mv==='about'||mv==='intro')e[i]=mv
 else if(mv==='introback')e[i]=m.under||'home';else if(mv==='back')i--;else if(mv==='forward')i++
 if(e[i]==='about'&&(mv==='back'||mv==='forward'||mv==='reload'))e[i]='home';return {e,i,under:mv==='intro'?m.e[m.i]:m.under,waited:m.waited||mv==='wait',asked:m.asked||mv==='open'||mv==='readintro'}}
function sequences(start,late,n){const all=[];const go=(m,s)=>{if(s.length===n)return all.push(s);for(const mv of choices(m,late))go(step(m,mv),[...s,mv])}
 go(late?{e:[start,'book'],i:1,asked:true}:{e:[start],i:0,asked:start==='book'},[]);return all}

const OPEN=[['alma',5,1],['ether',3,6],['enos',1,5],['jacob',5,40],['mosiah',18,8]], INTRO=['ether','enos','omni'], READ=['enos','ether','jarom']
const STATE=`(()=>{const sh=e=>!!e&&e.getClientRects().length>0&&e.offsetHeight>40;const vs=[...document.querySelectorAll('#book-content-container .verse')].filter(x=>x.getBoundingClientRect().height);let at=null,bk=null
 // the verse read: the first whose bottom is below the reading line, taken from the page (the larger bottom of the two bars,
 // rounded, + 20, as reading-line.mjs takes it; F165, a fixed 108 before)
 const line=Math.round(Math.max(0,...['topbar','layer-bar'].map(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length?e.getBoundingClientRect().bottom:0})))+20
 for(const x of vs){if(x.getBoundingClientRect().bottom>line){at=x.querySelector('.verse-num')?.textContent.trim()||null;bk=x.closest('.book-content')?.id.slice(5)||null;break}}
 const views=[];if(sh(document.getElementById('landing')))views.push('home');if(sh(document.getElementById('about-page')))views.push('about');if(sh(document.getElementById('nav-intro-view')))views.push('intro')
 if(vs.length&&sh(document.getElementById('book-content-container')))views.push('book');const tb=document.getElementById('topbar')
 return JSON.stringify({url:location.protocol,views,hash:location.hash.slice(1),bar:(document.getElementById('topbar-chap')||{}).textContent?.trim()||'',top:!!tb&&tb.offsetHeight>0,bk,at,len:history.length,held:window._holdsEntry?window._holdsEntry():null,pending:!!window._pendingVerseScroll,arr:window._arriving||null})})()`

let fail=0,checks=0,runs=0,known={}; const BY={}
const no=(where,t,x)=>{for(const [f,what,test] of KNOWN)if(test(where,t,x)){known[f+' '+what]=(known[f+' '+what]||0)+1;return}fail++;if(fail<=40)console.log(`FAIL ${where}: ${t} | ${x}`)}
async function browser(W,body){const dir=mkdtempSync(join(tmpdir(),'chr-'))
 const ch=spawn(process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--disable-gpu','--no-first-run','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
 const until=async(f,n,k=400)=>{let e;for(let i=0;i<k;i++){try{const v=await f();if(v)return v}catch(x){e=x}await zz(50)}throw Error('timeout '+n+' '+(e||''))}
 try{const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0],'port'),api=`http://127.0.0.1:${port}/json`
  const tab=async()=>{const t=await(await fetch(`${api}/new?about:blank`,{method:'PUT'})).json();const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r)
   let id=0;const w={},errs=[];ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result||{});delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errs.push(d.params.exceptionDetails.exception?.description?.split('\n')[0]||d.params.exceptionDetails.text)}
   const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
   const ev=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||'eval');return r.result?.value}
   await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Network.enable');await cmd('Network.setBypassServiceWorker',{bypass:true})
   await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:W<600?860:800,deviceScaleFactor:1,mobile:W<600})
   const state=async()=>JSON.parse(await ev(STATE))
   const calm=async(k=300)=>{let last=null,same=0;return JSON.parse(await until(async()=>{const s=await ev(STATE);same=s===last?same+1:0;last=s;return same>=8&&!JSON.parse(s).pending&&s},'calm',k))}
   return {cmd,ev,errs,calm,state,close:async()=>{ws.close();await fetch(`${api}/close/${t.id}`).catch(()=>{})}}}
  await body(tab)}
 finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}}

const loaded=t=>t.calm().then(()=>t.ev(`document.readyState==='complete'&&!!window.bookMeta`))
async function move(t,mv,k){const [b,c,v]=OPEN[k%OPEN.length]
 if(mv==='open'){await t.ev(`openNavPanel();showVersePopover('${b}',${c});document.querySelectorAll('#verse-popover-grid .verse-popover-num')[${v-1}].click();1`);return `open ${b}-${c}-${v}`}
 if(mv==='home'){await t.ev('showWelcome();1');return mv}
 if(mv==='about'){await t.ev(`[...document.querySelectorAll('#landing .landing-link')].find(a=>/About this version/.test(a.textContent)).click();1`);return mv}
 if(mv==='backread'){await t.ev(`document.querySelector('#about-page .about-back-link').click();1`);return mv}
 if(mv==='intro'){const i=INTRO[k%INTRO.length];await t.ev(`openNavPanel();document.querySelector('#nav-ch-grid-${i} .nav-ch-intro').click();1`);return 'intro '+i}
 if(mv==='introback'){await t.ev(`document.querySelector('.nav-intro-back').click();1`);return mv}
 if(mv==='readintro'){const i=READ[k%READ.length];await t.ev(`document.querySelector('#intro-${i} .nav-intro-read-btn').click();1`);return 'read '+i}
 if(mv==='back'){await t.ev('history.back();1');return mv}
 if(mv==='forward'){await t.ev('history.forward();1');return mv}
 if(mv==='reload'){await t.cmd('Page.reload');await zz(300);await loaded(t);return mv}
 if(mv==='wait'){await zz(3000);return mv}}

// one view, the address and the top bar name it, the entry held is the one the browser is on
function consistent(a,where,arriving){checks++
 // an earlier build has no window._holdsEntry: there only this check is left out; the build under test must have it
 if(a.held!==true&&!(a.held===null&&SITE!=='site-new'))return no(where,'the reader does not hold the entry it is on',JSON.stringify(a))
 if(arriving&&a.arr)return    // a book still on its way: not settled; the check after it comes decides
 if(a.views.length!==1)return no(where,'not one view shown',JSON.stringify(a))
 const v=a.views[0]
 if(v==='home'||v==='about'){if(a.hash)no(where,v+' with an address',JSON.stringify(a));return}
 if(v==='intro'){if(a.hash!=='introductions')no(where,'introductions under another address',JSON.stringify(a));return}
 const m=a.hash.match(/^([a-z0-9-]+?)-(\d+)(?:-(\d+))?$/)
 if(!m||!a.top)return no(where,'a book without its address or top bar',JSON.stringify(a))
 if(a.bar!==m[2]||(a.bk&&a.bk!==m[1]))no(where,'the address, the top bar and the text differ',JSON.stringify(a))}
const view=a=>a.views[0]==='about'?'home':a.views[0]
const same=(w,a)=>view(w)===view(a)&&(view(w)!=='book'||(w.bk===a.bk&&(w.at===a.at||w.hash===a.hash)))

async function sequence(tab,W,start,seq,late){const t=await tab();runs++;const where=`${W} ${start?'#'+start:'front'}${late?' late':''}: ${seq.join(' > ')}`,log=[]
 try{await t.cmd('Storage.clearDataForOrigin',{origin:B.slice(0,-1),storageTypes:'local_storage,session_storage'})
  delay=()=>0;await t.cmd('Page.navigate',{url:B+(start?'#'+start:'')});await loaded(t)
  let st=[await t.calm()],i=0,k=0
  consistent(st[0],where+' @0',false)
  if(late){const [b]=OPEN[0];delay=p=>p==='/text/'+b+'.html'?2500:0;log.push(await move(t,'open',k++));await zz(300)}
  for(const mv of seq){const before=await t.state();log.push(await move(t,mv,mv==='open'?k++:mv==='intro'||mv==='readintro'?k++:k))
   if(mv==='wait')continue
   const a=await t.calm().catch(e=>({err:e.message}));const at=where+' @'+log.length;if(a.err){no(at,'never settles',a.err);return}
   if(a.url!=='http:'){if(late)return;no(at,'left the site',JSON.stringify(a));return}
   consistent(a,at,late)
   if(late)continue
   if(mv==='back'||mv==='forward'){i+=mv==='back'?-1:1;const w=st[i];checks++;if(w&&!same(w,a))no(at,mv+' is not where the reader was',`was ${JSON.stringify(w)} now ${JSON.stringify(a)}`);st[i]=a}
   else if(mv==='reload'){checks++;if(!same(st[i],a))no(at,'reload is not where the reader was',`was ${JSON.stringify(st[i])} now ${JSON.stringify(a)}`);st[i]=a}
   else if(mv==='backread'&&a.views[0]==='home'){st[i]=a;checks++;if(a.len!==before.len)no(at,'Back to reading with no book asked for added an entry',JSON.stringify(a))}
   else if(['open','readintro','backread'].includes(mv)&&a.views[0]==='book'&&!(before.views[0]==='book'&&before.hash===a.hash)){checks++
    if(a.len>before.len+1)no(at,'more than one entry for one move',JSON.stringify(a))
    else if(a.len<=before.len&&i===st.length-1&&a.len<50)no(at,'a move to another place added no entry',JSON.stringify(before)+' -> '+JSON.stringify(a))
    st.length=i+1;st.push(a);i++}
   else st[i]=a}
  if(late){await t.calm().catch(()=>0);const a=await t.ev(`new Promise(r=>{const g=()=>window._arriving?setTimeout(g,100):r(1);g()})`).then(()=>t.calm()).catch(e=>({err:e.message}))
   if(a.err)no(where,'never settles at the end',a.err);else if(a.url==='http:')consistent(a,where+' at the end',false)}
  if(t.errs.length)no(where,'script errors',[...new Set(t.errs)].join(' ; ').slice(0,200))}
 catch(e){no(where,'stopped',e.message)}finally{await t.close()}}

async function walk(tab,W,seed,N){let s=seed*7919+1;const rnd=()=>{s=(s*1103515245+12345)&0x7fffffff;return (s>>8)/0x7fffff};const t=await tab();runs++
 const where=`walk ${seed} ${W}`,log=[];const slow={}
 try{delay=p=>p.startsWith('/text/')?(slow[p]??=rnd()<.4?0:Math.floor(rnd()*7000)):0
  await t.cmd('Page.navigate',{url:B+(seed%2?'':'#enos-1-5')});await loaded(t)
  for(let k=0;k<N;k++){const a0=await t.state();const v=a0.arr?'book':view(a0)||'book'
   const o=choices({e:[v,'x'],i:0},false).filter(x=>x!=='forward'&&x!=='reload');o.push('back','forward');if(rnd()<.3)o.push('reload');const mv=o[Math.floor(rnd()*o.length)%o.length]
   log.push(await move(t,mv,Math.floor(rnd()*15)));if(k%4===3||k===N-1){const a=await t.calm().catch(e=>({err:e.message}));if(a.err){no(where,'never settles',log.slice(-6).join(' > '));break}if(a.url==='http:')consistent(a,where+' after '+log.slice(-6).join(' > '),true)}
   else await zz(Math.floor(rnd()*900))
   if((await t.state()).url!=='http:'){await t.cmd('Page.navigate',{url:B+'#enos-1-5'});await loaded(t);log.push('(reopened)')}}
  await t.ev(`new Promise(r=>{const g=()=>window._arriving?setTimeout(g,100):r(1);g()})`).catch(()=>0);const a=await t.calm().catch(e=>({err:e.message}))
  if(a.err)no(where,'never settles at the end','');else consistent(a,where+' at the end: '+log.slice(-6).join(' > '),false)
  if(t.errs.length)no(where,'script errors',[...new Set(t.errs)].join(' ; ').slice(0,200))}
 catch(e){no(where,'stopped',e.message+' after '+log.slice(-6).join(' > '))}finally{await t.close()}}

async function mix(tab,W,seed,N){let s=seed*104729+7;const rnd=()=>{s=(s*1103515245+12345)&0x7fffffff;return (s>>8)/0x7fffff};const R=n=>Math.floor(rnd()*n)%n
 const t=await tab();runs++;const where=`mix ${seed} ${W}`,log=[];const last=()=>log.slice(-7).join(' > ')
 const START=['?fbclid=abc','?a=1#alma-5-3','#ether-3-4','?_=9#introductions','','#enos-1-5'],bk=[['alma',63],['ether',15],['mosiah',29],['helaman',16],['jacob',7],['omni',1]]
 const key=async(k,n)=>{const c=k==='ArrowRight'?39:37;for(let i=0;i<n;i++){await t.cmd('Input.dispatchKeyEvent',{type:'keyDown',key:k,code:k,windowsVirtualKeyCode:c,autoRepeat:i>0});await zz(33)}await t.cmd('Input.dispatchKeyEvent',{type:'keyUp',key:k,code:k,windowsVirtualKeyCode:c})}
 const mode=seed%3;delay=p=>mode===1&&p.startsWith('/text/')&&rnd()<.5?R(4000):0;bodyDelay=p=>mode===2&&p.startsWith('/text/')&&rnd()<.6?R(4000):0
 const settle=()=>t.ev(`new Promise(r=>{const g=()=>window._arriving?setTimeout(g,100):r(1);g()})`).catch(()=>0)
 try{await t.cmd('Page.navigate',{url:B+START[seed%START.length]});await loaded(t)
  for(let k=0;k<N;k++){const a0=await t.state();const v=a0.views[0]||'book';const o=['pick','pick','pick2','back','back','back2','forward','fwdback']
   if(v==='book')o.push('home','intro','right','left','hold','hold','query');if(v==='home')o.push('about','intro');if(v==='about')o.push('backread','home');if(v==='intro')o.push('introback','readintro');if(rnd()<.15)o.push('reload')
   const mv=o[R(o.length)]
   const pick=async()=>{const [b,n]=bk[R(bk.length)],c=1+R(n);await t.ev(`openNavPanel();showVersePopover('${b}',${c});document.getElementById('verse-popover-title').click();1`);return [b,c,n]}
   if(mv==='pick')log.push('pick '+(await pick()).slice(0,2).join(' '))
   else if(mv==='pick2'){const [b,c,n]=await pick();await zz(R(500));const d=1+R(n);await t.ev(`openNavPanel();showVersePopover('${b}',${d});document.getElementById('verse-popover-title').click();1`);log.push(`pick ${b} ${c} then ${d}`)}
   else if(mv==='back2'){await t.ev('history.back();setTimeout(()=>history.back(),'+R(120)+');1');log.push(mv)}
   else if(mv==='fwdback'){await t.ev('history.forward();setTimeout(()=>history.back(),'+R(120)+');1');log.push(mv)}
   else if(mv==='right'||mv==='left'){await key(mv==='right'?'ArrowRight':'ArrowLeft',1);log.push(mv)}
   else if(mv==='hold'){const n=3+R(12),k2=rnd()<.5?'ArrowRight':'ArrowLeft';await key(k2,n);log.push('hold '+k2+' '+n)}
   else if(mv==='query'){await t.cmd('Page.navigate',{url:B+'?q='+k+'#jacob-5-40'});await loaded(t);log.push(mv)}
   else log.push(await move(t,mv,R(15)))
   await zz(R(700))
   if((await t.state().catch(()=>({url:''}))).url!=='http:'){await t.cmd('Page.navigate',{url:B+'?z=1#enos-1-5'});await loaded(t);log.push('(reopened)')}
   if(k%4===3||k===N-1){await settle();const a=await t.calm().catch(e=>({err:e.message}));if(a.err){no(where,'never settles',last()+' '+a.err);break}if(a.url==='http:'){const f0=fail;consistent(a,where+' after '+last(),false);if(fail>f0){console.log('   all moves: '+log.join(' > '));for(const w of [2000,4000]){await zz(w);const z=await t.state();console.log('   '+w+' ms on: '+JSON.stringify({hash:z.hash,bar:z.bar,views:z.views,bk:z.bk,at:z.at,held:z.held}))}}}}}
  // it still writes addresses, and a reload keeps the place
  await zz(1500);delay=bodyDelay=()=>0;const a1=await t.state();if(a1.url==='http:'){await t.ev(`openNavPanel();showVersePopover('ether',3);document.querySelectorAll('#verse-popover-grid .verse-popover-num')[3].click();1`);await settle();const a=await t.calm();checks++;if(a.hash!=='ether-3-4'||a.at!=='3:4')no(where,'last move has not its address',last()+JSON.stringify(a))
   await t.cmd('Page.reload');await zz(300);await loaded(t);const b=await t.calm();checks++;if(b.hash!=='ether-3-4'||b.at!=='3:4')no(where,'reload lost it',last()+JSON.stringify(b))}
  if(t.errs.length)no(where,'script errors',[...new Set(t.errs)].join(' ; ').slice(0,200))}
 catch(e){no(where,'stopped',e.message+' after '+last())}finally{await t.close()}}

// the work, dealt round the parts
const jobs=[], START={front:'',verse:'enos-1-5',intro:'introductions'}, VIEW={front:'home',verse:'book',intro:'intro'}
const [kind,from]=GROUP.split('-')
if(kind==='quick'){for(const seq of sequences(VIEW[from],false,4))jobs.push({W:764,start:START[from],seq})
 for(const seq of sequences(VIEW[from],false,3))jobs.push({W:420,start:START[from],seq})}
if(kind==='late')for(const seq of sequences(VIEW[from],true,4))jobs.push({W:764,start:START[from],seq,late:true})
// named longer sequences, run in their group on time and late (ClWiki 2026-12-24: the one that was in doubt)
// (late: after the late book is asked for; on time: after a book is opened, so that there is an entry to go Back to)
const NAMED=[['intro','introback','back','intro','readintro']]
if((kind==='quick'||kind==='late')&&from!=='intro')for(const seq of NAMED)jobs.push({W:764,start:START[from],seq:kind==='late'?seq:['open',...seq],late:kind==='late'})
if(kind==='walks')for(const W of [764,420])for(const seed of [1,2,3,4,5,6])jobs.push({W,seed})
const onlySeeds=(process.env.ONLYSEEDS||'').split(',').filter(Boolean).map(Number)
if(kind==='mix')for(const W of [764,420])for(let q=1;q<=+(process.env.SEEDS||24);q++)if(!onlySeeds.length||onlySeeds.includes(q))jobs.push({W,mix:q})
// ONLY=<moves> runs the sequences that hold them, as written in a failure ("readintro > back"): for finding a fault
const only=process.env.ONLY||'', mine=jobs.filter(j=>!only||(j.seq||[]).join(' > ').includes(only)).filter((_,j)=>j%OF===PART)
try{for(const W of [764,420]){const js=mine.filter(j=>j.W===W);if(!js.length)continue
  await browser(W,async tab=>{for(const j of js)if(j.mix)await mix(tab,W,j.mix,16);else if(j.seed)await walk(tab,W,j.seed,40);else await sequence(tab,W,j.start,j.seq,j.late)})}}
catch(e){no('part '+PART,'stopped',e.message)}
srv.closeAllConnections();srv.close()
const kn=Object.entries(known).map(([k,n])=>k+': '+n).join('; ')
console.log(`${GROUP} part ${PART} of ${OF}: ${runs} runs of ${mine.length}, ${checks} checks, ${fail} failed${kn?', known (live too): '+kn:''}`);process.exit(fail||runs!==mine.length?1:0)
