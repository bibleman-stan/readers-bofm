// The Analysis pages' verse menu and panels: nothing covers the text, panels shut, a one-chapter book, no sideways
// scrolling, and the keyboard path through Books, chapters and verses. node vm.mjs <work> <base url of site-new>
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
 const open=()=>ev(`['toc','sheet','pick'].filter(i=>document.getElementById(i)&&document.getElementById(i).classList.contains('open')).join()+(document.querySelector('.scrim').classList.contains('open')?' shade':'')`)
 const under=()=>ev(`Math.round(document.querySelector('.ver').getBoundingClientRect().bottom)`)
 const top=id=>ev(`Math.round(document.getElementById('${id}').getBoundingClientRect().top)`)
 const landed=async(n,path,id)=>{await until(()=>ev(`document.readyState==='complete'&&location.pathname.endsWith('${path}')&&location.hash==='#${id}'&&!!document.getElementById('${id}')`)).catch(()=>{});await still();
  const t=await top(id),u=await under();ok(t>=u-1&&t<u+110,n,(await where())+' verse at '+t+', bar ends '+u)}
 const V=['','compare/','cola/','edu-trained/','predicted-pauses/','paragraphs/','grammar-tags/','clauses/','printers-marks/','discourse-units/','speech-units/']
 for(const [w,h] of [[390,844],[1200,800]]){await size(w,h);console.log('---',w,'wide')
  for(const v of V){await go('analysis/'+v,'document.querySelector(".books")');await tap('.books a','Alma');await tap('.books div a','32');
   const o=await open();if(v===''||v==='compare/')await shot(`vm-first-${w}${v.slice(0,3)}.png`);const n=await ev(`document.querySelectorAll('#pick div a').length`);if(n!==43||o!=='pick shade')ok(false,v+' box',n+' '+o);
   await tap('#pick div a','21');await landed((v||'verses')+': first page, Alma 32:21',v+'alma.html','v32-21');
   await tap('#books');const o2=await open();await tap('#toc .books a','Ether');await tap('#toc .books div a','12');const o3=await open();if(v==='compare/')await shot(`vm-toc-${w}.png`);if(o2!=='toc shade'||o3!=='toc,pick shade')ok(false,v+' panels',o2+' / '+o3);
   await tap('#pick div a','27');await landed((v||'verses')+': books panel, Ether 12:27',v+'ether.html','v12-27');ok(await open()==='','panels shut')
   await tap('#books');await tap('#toc .books div a','12');await tap('#pick div a','6');await landed('same book, 12:6',v+'ether.html','v12-6');ok(await open()==='','panels shut')
   await ev('scrollBy(0,900)');await zz(100);await tap('#books');await tap('#toc .books div a','12');await tap('#pick div a','6');await landed('the same verse again after scrolling away',v+'ether.html','v12-6')
   await tap('#books');await tap('#toc .books div a','3');await tap('#pick>a');await until(()=>ev(`location.hash==='#c3'`));await still();console.log('     whole chapter ->',await where(),await ev('scrollY>0||location.pathname.includes("compare")'))}
  await tap('#books');await tap('#toc .books a','Enos');ok(await ev(`document.querySelector('#pick>a').textContent+' '+document.querySelectorAll('#pick div a').length`)==='Chapter 1 27','a one-chapter book goes to its verses');await tap('#pick div a','18');await landed('Enos 1:18','enos.html','v1-18')
  ok(await ev(`document.documentElement.scrollWidth<=innerWidth`),'no sideways scrolling')}
 console.log('--- keyboard, panels');await cmd('Page.bringToFront');await go('analysis/cola/alma.html','true');await ev(`document.getElementById('books').focus()`);await key('Enter',13,'\r');await zz(200);
 const at=()=>ev(`(()=>{const e=document.activeElement;return (e.id||e.getAttribute('aria-label')||e.title||e.tagName)})()`)
 ok(await at()==='toc','Enter opens Books and focus goes in',await at());let n=0;while(await at()!=='Alma 5'&&n++<80)await key('Tab',9);await key('Enter',13,'\r');await zz(100);ok(await at()==='pick','Enter on chapter 5 opens its verses')
 await key('Tab',9,undefined,8);ok(await at()==='Alma 5:62','Shift+Tab goes round inside',await at());await key('Tab',9);ok(await ev(`document.activeElement.textContent`)==='Chapter 5','Tab goes round inside')
 await key('Escape',27);ok(await at()==='Alma 5'&&await open()==='toc shade','Escape goes back to the chapters',await open());await key('Escape',27);ok(await at()==='books'&&await open()==='','Escape again closes Books')
await go('analysis/cola/alma.html','true');await tap('#books');await tap('#toc .books div a','5');await cmd('Input.dispatchMouseEvent',{type:'mousePressed',x:1190,y:700,button:'left',clickCount:1});await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',x:1190,y:700,button:'left',clickCount:1});await zz(100);ok(await open()==='toc shade','a tap outside closes only the verses',await open())
 await ev(`document.documentElement.classList.add('light')`);await tap('#toc .books div a','5');await shot('vm-light.png')
 console.log('--- every chapter of every book: the box against the page');await go('analysis/','true');
 console.log(await ev(`(async()=>{let bad=0,n=0;for(const a of document.querySelectorAll('.books a[data-n]')){const d=new DOMParser().parseFromString(await (await fetch(a.href)).text(),'text/html'),want={};for(const v of d.querySelectorAll('.v[id]')){const q=v.id.slice(1).split('-');want[q[0]]=Math.max(want[q[0]]||0,+q[1]);n++}
  a.dataset.n.split(' ').forEach((x,i)=>{if(want[i+1]!==+x)bad++});if(Object.keys(want).length!==a.dataset.n.split(' ').length)bad++}return n+' verses, '+bad+' chapters wrong'})()`))
 console.log(fail?fail+' FAILED':'all passed');process.exitCode=fail?1:0;console.log('errors',errors.filter(e=>!/favicon/.test(e)));ws.close()
}finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}}
