// A book saved by the release readers have now, shown by the new page (w405: the earlier copy, when the new one cannot be
// had): each book of <work>/site-old that carries any Isaiah help is taken in by the loader's own steps (a div from its
// html, isaSync on it, into the page) with the Isaiah notes on and a book of the new release showing its notes. It goes
// in without an error, keeps every verse, shows no help of the old kind (no dots, no old help line), nothing after a
// chapter's last verse (no list of other differences, no line on the headings: F127), says nothing of AI
// or a language model, and the new book's notes are untouched (CodBM's hold on 7d994c1: f50b7b7's 2 Nephi threw).
// F144: so is each book that holds the editorial section titles, which were taken off the reader: none of them shows,
// also with the class of the old switch (show-sections) on the page.
// node old-book.mjs <work> <base url of the new site>
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,readdirSync,existsSync} from 'node:fs'; import {join} from 'node:path'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const W=process.argv[2], base=process.argv[3]; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const oldDir=join(W,'site-old','text')
const books=readdirSync(oldDir).filter(f=>f.endsWith('.html')).map(f=>[f.slice(0,-5),readFileSync(join(oldDir,f),'utf8')]).filter(([,h])=>/class="isa-|class="pericope-header/.test(h))
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
const pf=join(dir,'DevToolsActivePort')
const until=async(f,n='')=>{for(let i=0;i<300;i++){try{const v=await f();if(v)return v}catch{}await zz(50)}throw Error('timeout '+(n||f))}
let fails=0;const ok=(c,what,info='')=>{console.log((c?'ok   ':'FAIL ')+what+(info!==''?' | '+info:''));if(!c)fails++}
try{
 console.log(`${books.length} book(s) of the release before carry Isaiah help or section titles: ${books.map(b=>b[0]).join(', ')||'none'}`)
 const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0])
 const t=await until(async()=>(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'))
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const w={}, errors=[]
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){w[d.id](d.result);delete w[d.id]}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
 const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]=v=>{clearTimeout(tm);r(v)};ws.send(JSON.stringify({id:k,method,params}))})
 const ev=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)return 'THREW: '+(r.exceptionDetails.exception?.description||r.exceptionDetails.text).split('\n')[0];return r.result?.value}
 await cmd('Runtime.enable')
 await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true})
 for(const [bid,html] of books){
  // a new book with notes, other than this one, is shown first, with the notes on
  const other=bid==='1nephi'?'mosiah':'1nephi', otherCh=other==='1nephi'?20:14
  await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+`#${other}-${otherCh}`})
  await until(()=>ev(`document.querySelectorAll('#ch-${other}-${otherCh} .verse').length>0`),other)
  await ev(`localStorage.setItem('bomreader-isaiah','1')`)
  await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:base+`#${other}-${otherCh}`})
  await until(()=>ev(`document.querySelectorAll('#ch-${other}-${otherCh} .verse').length>0`),other);await zz(1200)
  const newNotes=await ev(`document.querySelectorAll('#book-${other} .isa-note').length`)
  const oldVerses=(html.match(/class="verse"/g)||[]).length
  const r=await ev(`(()=>{const temp=document.createElement('div');temp.innerHTML=${JSON.stringify(html)};const b=temp.firstElementChild;isaSync(b);document.getElementById('book-content-container').appendChild(b);return b.id})()`)
  ok(r==='book-'+bid,`${bid}: the earlier copy goes in by the loader's steps without an error`,r)
  if(r!=='book-'+bid)continue
  const s=JSON.parse(await ev(`(()=>{const b=document.getElementById('book-${bid}');return JSON.stringify({verses:b.querySelectorAll('.verse').length,dots:b.querySelectorAll('.isa-mark[role], .isa-mark[tabindex], .isa-tip').length,end:b.querySelectorAll('.isa-end, .isa-sources').length,ai:/\\bAI\\b|language model/i.test(b.innerHTML)})})()`))
  ok(s.verses===oldVerses,`${bid}: all its ${oldVerses} verses are there`,s.verses)
  ok(s.dots===0,`${bid}: no help of the old kind is left: no dot, no old help line`,s.dots)
  ok(s.end===0,`${bid}: nothing follows a chapter's last verse: no list of other differences, no line on the headings`,s.end)
  ok(!s.ai,`${bid}: nothing in it speaks of AI or a language model, in its text or its markup`)
  const held=(html.match(/class="pericope-header/g)||[]).length
  if(held){const shown=await ev(`(()=>{const vis=()=>[...document.querySelectorAll('#book-${bid} .pericope-header')].filter(e=>e.getClientRects().length).length;const a=vis();document.body.classList.add('show-sections');const b=vis();document.body.classList.remove('show-sections');return a+b})()`)
   ok(shown===0,`${bid}: none of its ${held} section titles shows, also with the old switch's class on (F144)`,shown)}
  const tg=await ev(`(toggleIsaiah(),toggleIsaiah(),'done')`)
  ok(tg==='done','the switch turns off and on again with it in the page',tg)
  ok(newNotes>0&&await ev(`document.querySelectorAll('#book-${other} .isa-note').length`)===newNotes,`${other} keeps its ${newNotes} notes`)
 }
 if(!books.length)ok(true,'nothing to take in: no book of the release before carries Isaiah help or section titles')
 ok(!errors.length,'no script errors',errors.join(' | '))
}catch(e){console.log('FAIL stopped: '+e.message);fails++}
finally{ch.kill();await zz(300);try{rmSync(dir,{recursive:true,force:true})}catch{}}
console.log(fails?fails+' FAILED':'all passed');process.exit(fails?1:0)
