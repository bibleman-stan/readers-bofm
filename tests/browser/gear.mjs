// The settings (gear) on the reader and the Analysis pages: the same choices and defaults, and each view hides what the
// reader hides. node gear.mjs <work> <base url of site-new>
// <work>/layers.json is editions/layers.json of the build under test (run.sh writes it): the Cola page equals the
// reader except in the chapters Stan has finished, where the reader shows his lines (w378, w379), and those of the
// predicted lines (w454), where it shows them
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
 const J=async e=>JSON.parse(await ev(`JSON.stringify(${e})`)),size=(w,h)=>cmd('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:2,mobile:true})
 const over=()=>ev(`document.documentElement.scrollWidth-innerWidth`)
 let fail=0;const ok=(c,n,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+n+(x!==''?' | '+x:''))}
 await size(400,860)
 await go('analysis/','true');await ev('localStorage.clear()');await go('analysis/','true');await shot('g-index.png');{const o=await over();ok(o===0,'the index: no sideways scrolling',o)}
 await click('.books a[title="Alma"]');await zz(200);await shot('g-index-open.png');{const n=await ev(`document.querySelectorAll('.books div a').length`),u=await where();ok(n===63&&u==='/analysis/','Alma shows its 63 chapters in place',n+' '+u)}
 await click('.books div a:nth-child(32)');await zz(150);await click('#pick>a');await zz(900);{const u=await where(),y=await ev(`Math.round(document.querySelector('#c32').getBoundingClientRect().top)`);ok(u==='/analysis/alma.html#c32'&&y>=0&&y<200,'chapter 32 opens at its head',u+' '+y)}
 await go('analysis/','true');await click('.books a[title="Enos"]');await zz(150);await click('#pick>a');await zz(900);{const u=await where();ok(u==='/analysis/enos.html','Enos (one chapter) opens',u)}
 await go('analysis/cola/1-nephi.html#v3-7','true');await shot('g-cola.png')
 const vis=`(()=>{const all=[...document.querySelectorAll('.v')],u=document.querySelector('.ver').getBoundingClientRect().bottom+8;const v=all.find(x=>x.getBoundingClientRect().bottom>u);return [v.id,Math.round(v.getBoundingClientRect().top)]})()`
 const v0=await J(vis);console.log('verse in view',v0);await click('#gear');await zz(500);await shot('g-sheet.png')
 for(const [n,s] of [['punctuation on','[data-k=punct]'],['numbers off','[data-k=verse-num]'],['light','[data-k=light]'],['large','[data-size=large]']]){await ev(`document.querySelector('${s}').click()`);await zz(150);{const v=await J(vis),c=await ev(`document.documentElement.className`);ok(v[0]===v0[0]&&Math.abs(v[1]-v0[1])<3,n+': the verse stays in place',JSON.stringify(v)+' '+c)}}
 await shot('g-sheet-light.png');await cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape'});await zz(400);await shot('g-cola-light.png');{const s=await ev(`getComputedStyle(document.querySelector('#sheet')).visibility`),f=await ev('document.activeElement.id');ok(s==='hidden'&&f==='gear','Escape shuts the settings and the focus goes back to the gear',s+' '+f)}
 await go('analysis/compare/1-nephi.html#v3-7','document.querySelectorAll("article").length>0');{const c=await ev(`document.documentElement.className`),o=await over();ok(/\bnonum\b/.test(c)&&/\blight\b/.test(c)&&o===0,'numbers off and light are kept on Compare, no sideways scrolling',c+' '+o);console.log('switches',await J(`[...document.querySelectorAll('#sheet input')].map(x=>x.dataset.k+x.checked)`))}
 await ev('localStorage.clear()');await go('analysis/compare/1-nephi.html#v3-7','document.querySelectorAll("article").length>0');await shot('g-compare.png')
 await ev(`document.querySelector('.mod').click()`);await zz(300);await shot('g-compare-modern.png')
 await ev('scrollTo(0,0)');await click('#books');await zz(300);await shot('g-toc.png');await click('#toc .books div a:nth-child(9)');await zz(150);await click('#pick>a');await zz(700);{const u=await where(),t=(await ev(`document.querySelector('#title').textContent`)).trim(),c=await ev(`document.querySelector('#toc').className`);ok(u==='/analysis/compare/1-nephi.html#c9'&&t==='1 Nephi 9'&&!/open/.test(c),'the Books panel opens chapter 9 and shuts',u+' '+t+' '+c)}
 await click('#books');await zz(200);await click('#toc .books a[title="Words of Mormon"]');await zz(150);await click('#pick>a');await zz(900);{const u=await where();ok(u==='/analysis/compare/words-of-mormon.html','the Books panel opens Words of Mormon',u)}await size(360,740);await zz(200);await shot('g-wom360.png');{const o=await over(),r=await ev(`document.querySelector('header .right').getBoundingClientRect().right`);ok(o===0&&r<=360,'at 360 px: no sideways scrolling, the header inside',o+' '+r)}
 // F200: the longest title at 320 px beside Reader and the search icon (CodAM, CodBM): it shortens, nothing overlaps
 await size(320,740);for(const pg of ['compare/words-of-mormon.html','words-of-mormon.html'])for(const big of [0,1]){
  await go('analysis/'+pg,'true');await ev(`localStorage.setItem('bomreader-size','${big?'large':'medium'}')`);await go('analysis/'+pg,'true');await zz(200)
  const h=JSON.parse(await ev(`(()=>{const b=document.querySelector('#books'),s=b.querySelector('svg').getBoundingClientRect(),t=b.querySelector('.t').getBoundingClientRect(),g=document.querySelector('header .go').getBoundingClientRect(),q=document.querySelector('#search').getBoundingClientRect(),e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return JSON.stringify({svg:s.width,tr:t.right,gl:g.left,hit:!!e&&!!e.closest('#search'),o:document.documentElement.scrollWidth-innerWidth})})()`))
  ok(h.svg===18&&h.tr<=h.gl&&h.hit&&h.o===0,`at 320 px, ${pg}, ${big?'large':'normal'} text: the title ends before Reader, the menu icon 18 px, search takes the click (F200)`,JSON.stringify(h))}
 await ev('localStorage.clear()')
 await size(400,860);await ev('localStorage.clear()')
 // the Cola page hides what the reader hides
 const slug={'1nephi':'1-nephi','jacob':'jacob','3nephi':'3-nephi','moroni':'moroni','mosiah':'mosiah'}
 const seen=`function T(e){let s='';(function go(n,low){for(const c of n.childNodes){if(c.nodeType===3){s+=low?c.textContent.toLowerCase():c.textContent;continue}if(c.nodeType!==1)continue;const g=getComputedStyle(c);if(g.display==='none'||c.classList.contains('nt'))continue;if(g.fontSize==='0px'){if(/--|\u2014/.test(c.textContent))s+=' ';continue}go(c,low||g.textTransform==='lowercase')}})(e,false);return s.replace(/\\s+/g,' ').trim()}`
 let cmpd=0,bad=[]
 for(const b in slug)for(const mod of ['0','1']){
  await go('analysis/cola/'+slug[b]+'.html','true');await ev(`localStorage.setItem('bomreader-modern','1')`);await go('analysis/cola/'+slug[b]+'.html','true')
  if(await ev(`document.body.classList.contains('aid')||document.querySelector('.mod').getAttribute('aria-pressed')==='true'`))bad.push([b,mod,'opened with Modern on'])
  if(mod==='1'){await ev(`localStorage.setItem('bomreader-modern','x');document.querySelector('.mod').click()`);if(await ev(`localStorage.getItem('bomreader-modern')`)!=='x')bad.push([b,mod,'Analysis wrote the reader setting'])}
  const a=await J(`(()=>{${seen};const o={};document.querySelectorAll('.v').forEach(v=>o[v.id.slice(1).replace('-',':')]=[...v.querySelectorAll('.l')].filter(l=>!l.hidden).map(T));return o})()`)
  await go('#'+b,`document.querySelectorAll('#book-${b} .verse').length>0`)
  const r=await J(`(()=>{${seen};if(document.body.classList.contains('aid-active')!==${mod==='1'})toggleAid();document.querySelectorAll('#book-${b} .chapter-content').forEach(c=>c.style.display='block');const o={};document.querySelectorAll('#book-${b} .verse').forEach(v=>o[v.querySelector('.verse-num').textContent.trim()]=[...v.querySelectorAll('.line')].map(T).filter(x=>x));return o})()`)
  for(const k in a){cmpd++;if(JSON.stringify(a[k])!==JSON.stringify(r[k]))bad.push([b,mod,k,a[k].find((x,i)=>x!==(r[k]||[])[i]),(r[k]||[]).find((x,i)=>x!==a[k][i])])}
 }
 console.log('Cola against the reader:',cmpd,'verses,',bad.length,'differ',JSON.stringify(bad.slice(0,8)));{const f=join(S,'layers.json'),L=existsSync(f)?JSON.parse(readFileSync(f,'utf8')):null,done=L?L.stan.chapters.concat(...Object.values(L).filter(v=>v.reader==='lines-predicted').map(v=>v.chapters)):null,name={'1nephi':'1 Nephi','jacob':'Jacob','3nephi':'3 Nephi','moroni':'Moroni','mosiah':'Mosiah'};ok(done,'the list of Stan\'s finished chapters is in <work>/layers.json',f);const other=bad.filter(x=>x.length<5||!(done||[]).includes(name[x[0]]+' '+x[2].split(':')[0]));ok(cmpd>5000&&other.length===0,'the Cola page equals the reader outside Stan\'s finished chapters and the predicted ones, both wordings',cmpd+' verses, '+(bad.length-other.length)+' differ in those chapters, '+other.length+' elsewhere '+JSON.stringify(other.slice(0,8)))}
 // F19/03,04: keep an actual verse through size changes and a phone turn with Settings open.
 await ev('localStorage.clear()')
 await size(390,844)
 await go('#alma-32-21',"document.querySelector('#book-alma .verse')")
 await ev('document.fonts.ready.then(()=>true)')
 const anchor=`(()=>{const v=[...document.querySelectorAll('#book-alma .verse')].find(e=>e.querySelector('.verse-num').textContent.trim()==='32:21')
   const r=v.getBoundingClientRect();return [r.top,r.height,parseFloat(getComputedStyle(v.querySelector('.line')).fontSize)]})()`
 const gear='[aria-controls=sheet]'
 // the reading line from the page itself, the larger bottom of the two bars + 20, as reading-line.mjs takes it (ClAM)
 const LINE=`Math.round(Math.max(0,...['topbar','layer-bar'].map(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length?e.getBoundingClientRect().bottom:0})))+20`
 for(const lines of [true,false]){
   await ev(`setLinesMode(${lines});setSize('medium')`)
   await still()
   await ev(`scrollBy(0,(${anchor})[0]-96)`)
   await still()
   const before=await J(anchor)
   ok(Math.abs(before[0]-96)<3&&before[1]>12,'32:21 under the bars, Lines '+lines,before)
   await ev(`document.querySelector('${gear}').focus();document.querySelector('${gear}').click()`)
   await until(()=>ev("document.getElementById('sheet').contains(document.activeElement)"))
   await ev("document.querySelector('#sheet .size-btn[onclick*=large]').click()")
   await still()
   const after=await J(anchor),La=await ev(LINE)
   ok(Math.abs(after[0]-before[0])<3&&after[2]>before[2],'larger type keeps 32:21, Lines '+lines,after)
   // the place is the share of 32:21 above the reading line, read in each shape (F165;
   // a fixed 108 before), none when the verse starts below the line: after turning, its top is the new line less that share, or where it was when
   // there is none, as reading() does (CodAM)
   const part=Math.max(0,(La-after[0])/after[1])
   for(const [w,h] of [[844,390],[390,844]]){
     await size(w,h);await still()
     const cur=await J(anchor),Lc=await ev(LINE)
     ok(await ev("innerWidth==="+w+"&&document.getElementById('sheet').contains(document.activeElement)"),'Settings retains focus at '+w)
     ok(cur[1]>0&&Math.abs(cur[0]-(part?Lc-part*cur[1]:after[0]))<4,'same place in 32:21 at '+w,cur.concat([Lc,La]))
   }
   for(const type of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type,key:'Escape',code:'Escape',windowsVirtualKeyCode:27})
   await zz(400)
   ok(await ev(`document.activeElement===document.querySelector('${gear}')`),'Escape returns focus to Settings after rotation')
 }
 // F19/05: check a real gap, even though the hidden punctuation has zero font size.
 await ev('localStorage.clear()')
 await go('analysis/clauses/alma.html#v22-6',"document.querySelector('#v22-6')")
 const gap=await ev(`(()=>{const dash=document.querySelector('#v22-6 .p.d')
   return dash&&document.documentElement.classList.contains('bare')&&getComputedStyle(dash).fontSize==='0px'&&dash.getBoundingClientRect().width})()`)
 ok(gap>0,'hidden dash in Alma 22:6 still separates words',gap)
 // the verse gap (Mosiah 15:10-11, 2027-01-01): verse numbers off, a layer page draws one even gap, 1.5 times its text
 // size, between every two lines of Mosiah 15, inside a verse and before the next one, at 390 and 1280 px, Modern off and
 // on (Tags has no Modern), as the reader does. Every layer with lines is measured: layers.json without the reader's own
 // entries and the paragraphs, which are verse prose (CodBM)
 {const f=join(S,'layers.json'),LJ=existsSync(f)?JSON.parse(readFileSync(f,'utf8')):{},L=Object.keys(LJ).filter(k=>!LJ[k].reader&&!LJ[k].paragraphs),seen=[]
  ok(L.length>=8,'the layers with lines, from layers.json ('+L.length+')',L.join(', '))
  for(const [W,H] of [[390,844],[1280,900]]){await size(W,H)
  for(const lay of L)for(const mod of [0,1]){
   await go('analysis/','true');await ev(`localStorage.clear();localStorage.setItem('bomreader-verse-num','0')`)
   await go(`analysis/${lay}/mosiah.html#v15-10`,"document.querySelector('#v15-11')")
   if(mod&&LJ[lay].tags&&!await ev(`!!document.querySelector('.mod')`))continue
   if(mod){await ev(`document.querySelector('.mod').click()`);await zz(300)}
   const g=await J(`(()=>{const vs=[...document.querySelectorAll('p.v[id^="v15-"]')],inside=[],across=[];let last=null
     for(const v of vs){const rows=[...v.querySelectorAll('.l,.g')].filter(e=>getComputedStyle(e).display==='block'&&e.getClientRects().length)
      rows.forEach((r,i)=>{const b=r.getBoundingClientRect();if(i)inside.push(b.top-last);else if(last!==null)across.push(b.top-last);last=b.bottom})}
     const all=inside.concat(across),r=x=>Math.round(x*10)/10
     return {aid:document.body.classList.contains('aid'),nonum:document.documentElement.classList.contains('nonum'),verses:vs.length,
       inside:inside.length,across:across.length,want:r(1.5*parseFloat(getComputedStyle(document.querySelector('p.v .l')).fontSize)),
       min:r(Math.min(...all)),max:r(Math.max(...all)),minAcross:r(Math.min(...across))}})()`)
   seen.push(W+' '+lay+(mod?' Modern':''))
   ok(g.aid===!!mod&&g.nonum&&g.verses>20&&g.inside>20&&g.across>20&&g.min>=g.want-1&&g.max<=g.want+1,
      `${W} px, ${lay}, Mosiah 15, numbers off, Modern ${mod?'on':'off'}: every gap between lines, the one before a verse too, is 1.5 times the text size`,JSON.stringify(g))
  }}
  const want=2*(2*L.length-L.filter(k=>LJ[k].tags).length)
  ok(seen.length===want,`even gaps measured on every layer page with lines (${seen.length} of ${want})`,seen.join(', '))
  await ev('localStorage.clear()')}
 // the same gaps in the reader's Lines view, and the two sides alike (F237's loop, 2027-01-01): the reader's numbers-off
 // rule was there first and the Analysis pages never got it, with nothing to notice. Mosiah 15 at 390 and 1280 px, Modern
 // off and on, numbers off and on, in the reader and on the Cola page (the Analysis view that equals the reader): numbers
 // off, every gap 1.5 times the text size on both sides and the two the same within 1 px; numbers on, on both sides the gap
 // before a verse is not smaller than the largest gap inside one (the number stands on a line of its own). A spacing change
 // on one side alone fails here until the other side has it too
 {const rows=(verses,sel)=>`(()=>{const vs=[...document.querySelectorAll('${verses}')],inside=[],across=[];let last=null
    for(const v of vs){const rs=[...v.querySelectorAll('${sel}')].filter(e=>getComputedStyle(e).display==='block'&&e.getClientRects().length&&e.getBoundingClientRect().height>0)
     rs.forEach((r,i)=>{const b=r.getBoundingClientRect();if(i)inside.push(b.top-last);else if(last!==null)across.push(b.top-last);last=b.bottom})}
    const r=x=>Math.round(x*10)/10,fs=parseFloat(getComputedStyle(document.querySelector('${verses} ${sel.split(',')[0]}')).fontSize)
    return {verses:vs.length,inside:inside.length,across:across.length,want:r(1.5*fs),minIn:r(Math.min(...inside)),maxIn:r(Math.max(...inside)),
      minAcross:r(Math.min(...across)),maxAcross:r(Math.max(...across))}})()`
  let n=0
  for(const [W,H] of [[390,844],[1280,900]]){await size(W,H)
  for(const num of ['0','1'])for(const mod of [0,1]){
   await go('analysis/','true');await ev(`localStorage.clear();localStorage.setItem('bomreader-verse-num','${num}')`)
   await go('analysis/cola/mosiah.html#v15-10',"document.querySelector('#v15-11')")
   if(mod){await ev(`document.querySelector('.mod').click()`);await zz(300)}
   const a=await J(rows('p.v[id^="v15-"]','.l,.g'))
   await go('','true');await ev(`localStorage.clear();localStorage.setItem('bomreader-verse-num','${num}')`)
   await go('#mosiah',`document.querySelectorAll('#book-mosiah .verse').length>0`)
   await ev(`(()=>{if(document.body.classList.contains('aid-active')!==${mod===1})toggleAid();document.querySelectorAll('#book-mosiah .chapter-content').forEach(c=>c.style.display='block')})()`);await zz(300)
   const lines=await ev(`document.body.classList.contains('show-lines')&&document.body.classList.contains('hide-verse-num')===${num==='0'}`)
   const r=await J(rows('#ch-mosiah-15 .verse','.line,.line-g'))
   const full=g=>g.verses>20&&g.inside>20&&g.across>20, even=g=>g.minIn>=g.want-1&&g.maxAcross<=g.want+1&&g.maxIn<=g.want+1&&g.minAcross>=g.want-1
   const good=num==='0'?full(a)&&full(r)&&even(a)&&even(r)&&Math.abs(a.minAcross-r.minAcross)<=1&&Math.abs(a.maxIn-r.maxIn)<=1
                       :full(a)&&full(r)&&a.minAcross>=a.maxIn-1&&r.minAcross>=r.maxIn-1
   n++;ok(lines&&good,`${W} px, Mosiah 15, numbers ${num==='0'?'off':'on'}, Modern ${mod?'on':'off'}: the reader's gaps and the Cola page's ${num==='0'?'even and alike':'never smaller before a verse'}`,JSON.stringify({cola:a,reader:r}))
  }}
  ok(n===8,'the reader and Cola gaps compared in all 8 settings ('+n+')')
  await ev('localStorage.clear()')}
 {const e=errors.filter(e=>!/favicon|manifest|sw\.js/.test(e));ok(e.length===0,'no errors on the pages',JSON.stringify(e.slice(0,6)))}
 console.log(fail?fail+' FAILED':'all passed');process.exitCode=fail?1:0
 ws.close()
}finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
