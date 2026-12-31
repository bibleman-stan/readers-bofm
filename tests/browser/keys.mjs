// The reader by keyboard alone: Tab reaches every control, a panel keeps the focus inside, Escape goes back.
// node keys.mjs <work> <base url of site-new>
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
 const key=async(n,c,x,m=0)=>{for(const ty of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type:ty,key:n,code:n,windowsVirtualKeyCode:c,modifiers:m,...(x?{text:x}:{})})}
 const tap=async(sel,txt)=>{const q=`[...document.querySelectorAll('${sel}')].find(e=>e.getClientRects().length&&(${txt===undefined?'true':`e.textContent.trim()==='${txt}'||e.title==='${txt}'`}))`;await until(()=>ev(`!!${q}`));
  const p=JSON.parse(await ev(`(()=>{const e=${q};e.scrollIntoView({block:'nearest'});const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,h=document.elementFromPoint(x,y);return JSON.stringify([x,y,h===e||e.contains(h)])})()`));
  if(!p[2])ok(false,'covered: '+sel+' '+txt);for(const ty of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type:ty,x:p[0],y:p[1],button:'left',clickCount:1});await zz(150)}

 const at=()=>ev(`(()=>{const e=document.activeElement;return e.id||e.getAttribute('aria-label')||e.textContent.trim().slice(0,30)})()`)
 const inside=id=>ev(`document.getElementById('${id}').contains(document.activeElement)`)
 const hop=async(name,max=120)=>{for(let n=0;n<max;n++){if(await at()===name)return true;await key('Tab',9)}ok(false,'Tab reaches '+name,await at());return false}
 const enter=()=>key('Enter',13,'\r'),press=async f=>{await f();await zz(60)}
 const behind=id=>ev(`(()=>{const p=document.getElementById('${id}');return [...document.body.children].filter(e=>e!==p&&!e.inert&&!/scrim/i.test(e.id)).length})()`)
 const round=async(id,n)=>{let bad=0;for(let i=0;i<n;i++){await key('Tab',9);if(!await inside(id)&&await ev(`document.activeElement!==document.body`))bad++}return bad}
 const verse=async(b,r)=>{const e=`(()=>{const v=[...document.querySelectorAll('#book-${b} .verse')].find(v=>v.querySelector('.verse-num')?.textContent.trim()==='${r}');return v&&v.getClientRects().length?Math.round(v.getBoundingClientRect().top):null})()`;let last,same=0,top=null;for(let i=0;i<200&&same<8;i++){top=await ev(e);same=top!==null&&top===last?same+1:0;last=top;await zz(50)}return top}
 await cmd('Page.bringToFront');await cmd('Accessibility.enable')
 const tree=async()=>(await cmd('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored).map(n=>({role:n.role?.value,name:n.name?.value,...Object.fromEntries((n.properties||[]).map(p=>[p.name,p.value.value]))}))
 for(const [w,h] of [[320,640],[1200,800]]){await size(w,h);console.log('---',w,'wide');await go('#alma-36-3',`document.querySelector('#book-alma .verse')`);await verse('alma','36:3')
  await ev(`setSize('large')`)
  let t=await tree();const has=(r,n)=>t.find(x=>x.role===r&&x.name===n)
  ok(!has('switch','Verse numbers')&&!has('dialog','Books'),'a closed panel is not offered');ok(has('button','Menu')?.expanded===false,'the menu button says it is closed');ok(has('button','Help')===undefined&&(await ev(`typeof openHelp`))==='undefined','no Help button, no openHelp: it only said coming soon (F21)')
  await ev(`document.getElementById('topbar-hamburger').focus()`);await press(enter);ok(await at()==='nav-panel','Enter on Menu: the focus goes into Books',await at());ok(await behind('nav-panel')===0,'nothing behind it can be reached')
  t=await tree();const A=t.filter(x=>x.role==='button').length;ok(has('dialog','Books')&&['1 Nephi','Words of Mormon','Moroni'].every(b=>has('button',b)),'Books is a dialog and its books are buttons',A)
  ok(await round('nav-panel',24)===0,'Tab stays in Books');await hop('Ether');await press(enter);ok(await ev(`document.activeElement.getAttribute('aria-expanded')`)==='true','Enter on Ether opens its chapters');await hop('Ether 12');await press(()=>key(' ',32,' '));
  ok(await at()==='verse-popover'&&await behind('verse-popover')===0,'Space on chapter 12: its verses, nothing behind',await at());if(w===320)await shot('keys-verses.png')
  await press(()=>key('Escape',27));ok(await at()==='Ether 12','Escape goes back to the chapter',await at());await press(enter);await hop('Ether 12:27');await press(enter);const e=await verse('ether','12:27');ok(e>=52&&e<160,'Enter on verse 27 opens it','top '+e);ok(await ev(`!document.querySelector('.nav-panel.open,.verse-popover.open')&&!document.getElementById('scripture-content').inert`),'the panels are shut and the page is back');ok(await at()==='topbar-hamburger','the focus is on the menu button',await at())
  await ev(`document.querySelector('[aria-controls=sheet]').focus()`);await press(enter);ok(await at()==='sheet'&&await behind('sheet')===0,'Enter on the gear: the focus goes into Settings');t=await tree()
  const sw=n=>has('switch',n);ok(['Verse numbers','Light mode'].every(sw)&&!sw('Section headings'),'two switches, by name; Section headings gone (F144)');ok(has('button','Settings')===undefined,'the page behind is not offered')
  const pressed=await ev(`[...document.querySelectorAll('.size-btn')].map(b=>b.textContent.replace(/\\s+/g,' ').trim()+':'+b.getAttribute('aria-pressed')).join()`);ok(/Small:false.*Medium:false.*Large:true/.test(pressed),'the chosen size is marked',pressed)
  await hop('versenum-toggle');const c0=await ev(`document.getElementById('versenum-toggle').checked`);await press(()=>key(' ',32,' '));ok(await ev(`document.getElementById('versenum-toggle').checked`)===!c0&&await ev(`document.body.classList.contains('hide-verse-num')`)===c0,'Space turns verse numbers');if(w===320)await shot('keys-settings.png');await press(()=>key(' ',32,' '))
  ok(await round('sheet',14)===0,'Tab stays in Settings');await press(()=>key('Escape',27));ok(await at()==='Settings','Escape goes back to the gear',await at())
  await tap('[aria-controls=sheet]');ok(await ev(`document.getElementById('sheet').classList.contains('open')`),'a tap opens Settings');await still();await zz(350);await tap('#versenum-toggle + .toggle-track');ok(await ev(`!document.getElementById('versenum-toggle').checked`),'a tap turns Verse numbers off');await tap('#versenum-toggle + .toggle-track')
  await cmd('Input.dispatchMouseEvent',{type:'mousePressed',x:w/2,y:60,button:'left',clickCount:1});await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',x:w/2,y:60,button:'left',clickCount:1});await zz(80);ok(await ev(`!document.getElementById('sheet').classList.contains('open')`),'a tap beside it shuts it')
  await ev(`document.querySelector('[aria-controls=search-overlay]').focus()`);await press(enter);await until(async()=>await at()==='search-input');await cmd('Input.insertText',{text:'harrowed'});await until(()=>ev(`document.querySelectorAll('#search-results .search-result').length&&document.querySelector('#search-count').textContent`));
  ok(await round('search-overlay',40)===0,'Tab stays in Search');await ev(`document.getElementById('search-input').focus()`);let n=0;while(!await ev(`document.activeElement.className==='search-result'`)&&n++<60)await key('Tab',9)
  const ref=await ev(`document.activeElement.querySelector('.search-result-ref span')?.textContent`);await press(enter);const m=/^(.*) (\d+:\d+)$/.exec(ref||''),top=m?await verse(m[1].toLowerCase().replace(/ /g,''),m[2]):null;ok(top>=52&&top<160,'Enter on a result opens it',ref+' top '+top);await zz(300);const want=m&&'#'+m[1].toLowerCase().replace(/ /g,'')+'-'+m[2].replace(':','-');ok(await ev('location.hash')===want,'the address names that verse',await ev('location.hash'))
  await ev(`openSearch()`);await until(async()=>await at()==='search-input');await hop('Small Plates');await press(enter);ok(await ev(`document.activeElement.getAttribute('aria-pressed')`)==='true','Enter sets a filter');await press(enter);await press(()=>key('Escape',27));ok(await behind('x')>0&&await ev(`document.getElementById('search-overlay').inert`),'Escape shuts Search')
  await ev(`openSearch()`);await until(()=>ev(`document.activeElement.id==='search-input'&&document.querySelectorAll('#search-results .search-result').length`));n=0;while(!await ev(`document.activeElement.className==='search-result'`)&&n++<60)await key('Tab',9);await press(enter);ok(await ev(`document.getElementById('search-input').value.length>1`),'Enter on a recent search runs it',await ev(`document.getElementById('search-input').value`));await press(()=>key('Escape',27))
  ok(await ev(`document.documentElement.scrollWidth<=innerWidth`),'no sideways scrolling');
  await ev(`localStorage.clear()`);await go('','document.querySelector(".landing-book")');await ev(`document.querySelector('.landing-book').focus()`);await hop('Enos');await hop('Alma');await press(enter);await hop('Alma 32');await press(enter);await hop('Alma 32:21');await press(enter);const l=await verse('alma','32:21');ok(l>=52&&l<160,'from the first page to Alma 32:21 by keyboard','top '+l)}
 // F103: an arrow key changes the chapter only alone and not handled already; two resting fingers, the second lifted
 // first, are no swipe (it was read against the first finger's start). Alt+Left is the browser's Back, so Right is used
 {await size(420,860);await go('#alma-5','document.querySelector("#ch-alma-5 .verse")')
  const ch=async()=>{await zz(400);await still();return ev(`document.getElementById('topbar-chap').textContent.trim()`)}
  for(const [m,n] of [[1,'Alt'],[2,'Ctrl'],[4,'Meta'],[8,'Shift']]){await key('ArrowRight',39,'',m);ok(await ch()==='5',`F103: ${n}+ArrowRight leaves Alma 5 as it is`,await ch())}
  await ev(`addEventListener('keydown',window._f103=e=>{if(e.key==='ArrowRight')e.preventDefault()},{capture:true})`);await key('ArrowRight',39)
  ok(await ch()==='5','F103: an ArrowRight handled already leaves the chapter',await ch());await ev(`removeEventListener('keydown',window._f103,{capture:true})`)
  await key('ArrowRight',39);ok(await ch()==='6','F103: ArrowRight alone still opens the next chapter',await ch())
  await ev(`(()=>{const el=document.getElementById('book-content-container'),T=(id,x)=>new Touch({identifier:id,target:el,clientX:x,clientY:400}),a=T(1,300),b=T(2,320);
   el.dispatchEvent(new TouchEvent('touchstart',{touches:[a],changedTouches:[a],bubbles:true}));el.dispatchEvent(new TouchEvent('touchstart',{touches:[a,b],changedTouches:[b],bubbles:true}))
   el.dispatchEvent(new TouchEvent('touchend',{touches:[a],changedTouches:[T(2,60)],bubbles:true}));el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[T(1,300)],bubbles:true}))})()`)
  ok(await ch()==='6','F103: two resting fingers, the second lifted first and far to the left, leave the chapter',await ch())
  await ev(`(()=>{const el=document.getElementById('book-content-container'),T=(id,x)=>new Touch({identifier:id,target:el,clientX:x,clientY:400}),a=T(1,300),b=T(2,320);
   el.dispatchEvent(new TouchEvent('touchstart',{touches:[a],changedTouches:[a],bubbles:true}));el.dispatchEvent(new TouchEvent('touchstart',{touches:[a,b],changedTouches:[b],bubbles:true}))
   el.dispatchEvent(new TouchEvent('touchend',{touches:[b],changedTouches:[T(1,60)],bubbles:true}));el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[T(2,320)],bubbles:true}))})()`)
  ok(await ch()==='6','F103: two resting fingers, the first lifted first and far to the left, leave the chapter',await ch())
  await ev(`(()=>{const el=document.getElementById('book-content-container'),T=x=>new Touch({identifier:1,target:el,clientX:x,clientY:400});el.dispatchEvent(new TouchEvent('touchstart',{touches:[T(300)],changedTouches:[T(300)],bubbles:true}));el.dispatchEvent(new TouchEvent('touchcancel',{touches:[],changedTouches:[T(60)],bubbles:true}))})()`)
  ok(await ch()==='6','F103: a touch the browser cancelled, far to the left, leaves the chapter',await ch())
  await ev(`(()=>{const el=document.getElementById('book-content-container'),T=x=>new Touch({identifier:1,target:el,clientX:x,clientY:400});el.dispatchEvent(new TouchEvent('touchstart',{touches:[T(300)],changedTouches:[T(300)],bubbles:true}));el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[T(60)],bubbles:true}))})()`)
  ok(await ch()==='7','F103: a one-finger swipe still opens the next chapter',await ch())}
 // the front page by keyboard (CodBM on 9d77386): Tab from "Brief summaries of each book" reaches "About this version", and
 // Enter on it opens About (an anchor without href was skipped by Tab)
 {await size(390,844);await go('','document.getElementById("landing")&&getComputedStyle(document.getElementById("landing")).display!=="none"')
  await ev(`[...document.querySelectorAll('#landing .landing-link')].find(e=>/Brief summaries/.test(e.textContent)).focus()`)
  ok(await at()==='Brief summaries of each book','front page: focus on Brief summaries of each book',await at())
  await key('Tab',9);ok(await at()==='About this version','front page: Tab from Brief summaries reaches About this version',await at())
  await enter();await zz(400);ok(await ev(`getComputedStyle(document.getElementById('about-page')).display!=='none'`),'front page: Enter on About this version opens About')}
 console.log(fail?fail+' FAILED':'all passed');process.exitCode=fail?1:0;console.log('errors',errors.filter(e=>!/favicon/.test(e)));ws.close()
}finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
