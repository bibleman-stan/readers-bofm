// The update from the last edition before 1830 (site-v584; its books under books/) to the build under test (site-new) in one browser profile: every saved
// book is kept and opens offline, every verse address still opens, the front page is the new one. node switch.mjs <work> [old site folder, default site-v584]
import {spawn} from 'node:child_process'; import {tmpdir} from 'node:os'; import {mkdtempSync,rmSync,readFileSync,existsSync,writeFileSync,statSync} from 'node:fs'; import {join,extname} from 'node:path'; import http from 'node:http'; import {createHash} from 'node:crypto'
// F129: a browser command with no answer in 30 s stops the test at once, naming the command, the step (the last line
// printed) and the time; one lost answer used to hold a test until run.sh's 600 s limit, unnamed
const CMD0=Date.now();let cmdSaid='start';{const log=console.log;console.log=(...a)=>{cmdSaid=a.join(' ').slice(0,160);log(...a)}}
const cmdAsked=(m,p={})=>m+(p.expression?' ('+p.expression.replace(/\s+/g,' ').slice(0,80)+')':p.url?' ('+p.url+')':'')
const cmdAt=()=>((Date.now()-CMD0)/1000).toFixed(1)+' s'
const cmdLost=(m,p,kill,step='')=>{const msg=`STOPPED no reply in 30 s to ${cmdAsked(m,p)} at ${cmdAt()}${step?', step "'+step+'"':''}, after: ${cmdSaid}`;console.log(msg);try{kill()}catch{};process.exit(1)}
const S=process.argv[2], OLD=process.argv[3]||'site-v584'; let root=join(S,OLD), down=false; const zz=ms=>new Promise(r=>setTimeout(r,ms))
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png'}; let log=[], wrong={}; const servedFaults=[]
const T0=Date.now(),reqs=[];const srv=http.createServer((q,r)=>{reqs.push((Date.now()-T0)+'ms '+q.url+(wrong[decodeURIComponent(new URL(q.url,'http://x').pathname)]?' (fault armed)':''));if(down){q.socket.destroy();return}let p=decodeURIComponent(new URL(q.url,'http://x').pathname);let f=join(root,p);
 try{if(statSync(f).isDirectory()){if(!p.endsWith('/')){r.writeHead(301,{Location:p+'/'});r.end();return}f=join(f,'index.html')}let b=readFileSync(f);const w=wrong[p];if(w&&w.n-->0){log.push('wrong '+p);
  r.once('finish',()=>servedFaults.push([p,w.k,r.statusCode]));
  if(w.k==='503'){r.writeHead(503);r.end('busy');return}b=w.k==='cut'?b.subarray(0,5000):readFileSync(join(S,'site-v584/books/alma.html'))}const e='"'+createHash('md5').update(b).digest('hex')+'"';log.push(q.url);
  const h={'Content-Type':T[extname(f)]||'text/plain','Cache-Control':'max-age=600',ETag:e};if(q.headers['if-none-match']===e){r.writeHead(304,h);r.end()}else{r.writeHead(200,h);r.end(b)}}catch{log.push('404 '+q.url);r.writeHead(404);r.end('no')}})
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const B=`http://127.0.0.1:${srv.address().port}/`
const dir=mkdtempSync(join(tmpdir(),'chr-'))
const ch=spawn((process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'),['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
let polling=0 // F212: polls of until() in progress, so a failed command inside one is named as such
const until=async(f,n='')=>{let e;for(let i=0;i<400;i++){polling++;try{const v=await f();if(v)return v}catch(x){e=x}finally{polling--}await zz(50)}throw Error('timeout '+(n||f)+' '+(e||''))}
let fail=0; const ok=(c,t,x='')=>{if(!c)fail++;console.log((c?'ok   ':'FAIL ')+t+(x!==''?' | '+String(x).replace(/\s+/g,' ').slice(0,150):''))}
try{
 const port=await until(()=>existsSync(join(dir,'DevToolsActivePort'))&&readFileSync(join(dir,'DevToolsActivePort'),'utf8').split('\n')[0]); const api=`http://127.0.0.1:${port}/json`
 const errors=[]
 // F212: a failed command is named with its method, its tab, the step (the last line printed) and the time, and whether
 // it came inside a retried poll, as switch-fail.mjs names them (F96); every one still fails the test
 const tab=async(u='about:blank',name='a')=>{const t=await (await fetch(`${api}/new?${encodeURIComponent(u)}`,{method:'PUT'})).json();const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={};let navs=0
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(w[d.id]){if(d.error)errors.push(`command ${w[d.id].m} of tab ${name}, step "${cmdSaid}", at ${cmdAt()}${w[d.id].p?', in a retried poll':''}: ${d.error.message||JSON.stringify(d.error)}`);w[d.id].r(d.result||{});delete w[d.id]}else if(d.method==='Page.frameNavigated'&&!d.params.frame.parentId&&d.params.frame.url.startsWith(B))navs++
   else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description?.split('\n')[0])}
  const cmd=(method,params={})=>new Promise(r=>{const k=++id,tm=setTimeout(()=>cmdLost(method,params,()=>ch.kill()),30000);w[k]={r:v=>{clearTimeout(tm);r(v)},m:method,p:polling>0};ws.send(JSON.stringify({id:k,method,params}))});await cmd('Runtime.enable');await cmd('Page.enable')
  const o={cmd,navs:()=>navs,ev:async e=>(await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result?.value,
   go:async u=>{await cmd('Page.bringToFront');await cmd('Page.navigate',{url:'about:blank'});await cmd('Page.navigate',{url:B+u})},
   shot:async n=>writeFileSync(join(S,n),Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'))};
  await cmd('Emulation.setDeviceMetricsOverride',{width:420,height:860,deviceScaleFactor:1,mobile:true});return o}
 const at=(b,r)=>`(()=>{const v=[...document.querySelectorAll('#book-${b} .verse')].find(v=>v.querySelector('.verse-num')&&v.querySelector('.verse-num').textContent.trim()==='${r}');if(!v)return null;const c=v.getBoundingClientRect();return JSON.stringify({pending:!!window._pendingVerseScroll,top:Math.round(c.top),h:Math.round(c.height),t:v.querySelector('.line-para').textContent})})()`
 const settled=async(t,b,r)=>{let last=null,same=0;return until(async()=>{const x=await t.ev(at(b,r));if(!x)return 0;const y=JSON.parse(x);if(y.h>0&&y.top===last)same++;else same=0;last=y.top;return same>=6&&!y.pending&&y},`${b} ${r}`)}
 const storesOf=async t=>{const o={},origin=B.slice(0,-1);const r=await t.cmd('CacheStorage.requestCacheNames',{securityOrigin:origin});for(const c of r.caches||[]){const e=await t.cmd('CacheStorage.requestEntries',{cacheId:c.cacheId,skipCount:0,pageSize:5000});o[c.cacheName]=(e.cacheDataEntries||[]).map(x=>x.requestURL.replace(origin,''))}return JSON.stringify(o)}
 const isNew=t=>t.ev(`document.readyState==='complete'&&typeof window.release==='function'`)

 console.log('--- the site of today');const a=await tab('about:blank','a');await a.go('#alma-32-21')
 // F212: the old worker's first activation makes the old page reload itself (site-v584 sw.js, index.html); a poll
 // in flight then dies, so nothing is polled until tab a has had both loads, the address and that reload
 await until(()=>a.navs()>=2,"the old page's own reload when the old worker takes control (F212)")
 const o1=await settled(a,'alma','32:21'); await until(()=>a.ev(`!!navigator.serviceWorker.controller`),'old worker');await a.go('#alma-32-21');await settled(a,'alma','32:21')
 await a.ev(`toggleAid();toggleLines();document.getElementById('versenum-toggle').click()`)
 const set=`JSON.stringify({modern:document.body.classList.contains('aid-active'),lines:document.body.classList.contains('show-lines'),num:!document.body.classList.contains('hide-verse-num')})`
 const before=await a.ev(set); await a.ev(`downloadAllForOffline();openSearch()`)
 const old=await until(async()=>{const s=JSON.parse(await storesOf(a));const k=Object.keys(s)[0];return s[k].filter(u=>/^\/books\//.test(u)).length===15&&s[k].some(u=>/search_index/.test(u))&&k},'all books saved');ok(1,'warmed: 15 books and search saved in',old)
 const c=await tab(B+'#mosiah-18-8','c');await settled(c,'mosiah','18:8')

 console.log('--- the switch');wrong={'/text/alma.html':{n:1,k:'old'},'/data/search_index.json':{n:1,k:'cut'},'/text/enos.html':{n:1,k:'503'},'/text/omni.html':{n:99,k:'old'}};root=join(S,'site-new');log=[];await c.cmd('Network.clearBrowserCache')
 await c.ev(`switchBook('ether',2)`);const n=await until(()=>c.ev(`(document.getElementById('book-ether')||{}).textContent||''`),'old tab asks for a book')
 ok(/replaced by a new edition/.test(n),'a tab still open on the old page asks for another book',n.trim())
 await a.go('#alma-32-21');await until(()=>isNew(a),'new page');const o2=await settled(a,'alma','32:21')
 const label=(b)=>`/saved copy of the earlier edition/.test((document.getElementById('book-${b}')||{}).textContent||'')`
 await until(()=>log.filter(x=>x==='wrong /text/omni.html').length>=2,'two tries for the file that stays wrong');await zz(1500)
 let sx=JSON.parse(await storesOf(a));ok(old in sx&&sx[old].filter(u=>/^\/books\//.test(u)).length===15,'one file stays wrong: the old store and its 15 books are still there',Object.keys(sx).join())
 ok(o2.top>=52&&o2.top<160&&!(await a.ev(label('alma'))),'a book that came wrong once is asked for again and shown right','top '+o2.top)
 await a.go('#omni-1-5');await settled(a,'omni','1:5');ok(await a.ev(label('omni')),'a book that stays wrong is not shown; the saved earlier copy is, and says so');await a.go('#omni-1-28');await settled(a,'omni','1:28');await zz(300);ok(await a.ev(`getComputedStyle(document.getElementById('earlier-flag')).display==='block'`),'deep in that book, the label is still in view');await a.go('#alma-32-21');await settled(a,'alma','32:21');await zz(300);ok(await a.ev(`getComputedStyle(document.getElementById('earlier-flag')).display==='none'`),'in a book of the new edition, it is not')
 {let n=-1,q=0;await until(()=>{q=log.length===n?q+1:0;n=log.length;return q>=60},'no more requests')} await a.cmd('Network.clearBrowserCache');down=true;await a.go('#2nephi-2-25');const e1=await settled(a,'2nephi','2:25');const n2=JSON.parse(readFileSync(join(S,'site-new/data/search_index.json'))).verses.find(v=>v.b===1&&v.c===2&&v.v===25).t;{const L=s=>s.replace(/[^a-z]/gi,'').toLowerCase(),old2=JSON.parse(readFileSync(join(S,OLD,'data/search_index.json'))).verses.find(v=>v.b===1&&v.c===2&&v.v===25).t,nw=await isNew(a),lab=nw&&await a.ev(label('2nephi')),same=s=>e1.t.length>20&&L(s).startsWith(L(e1.t));ok(e1.top<160&&(nw?lab||same(n2):same(old2)),'offline at this point: 2 Nephi opens, never mixed: the earlier page with its text, or the new page with the new text or the earlier one labelled','top '+e1.top+(nw?(lab?', new page, earlier text labelled':', new page, new text'):', earlier page'))};down=false
 // F19/29: an armed fault or a request alone does not prove the server sent the failing response.
 for(const [path,kind,status,count] of [
   ['/text/alma.html','old',200,1], ['/data/search_index.json','cut',200,1],
   ['/text/enos.html','503',503,1], ['/text/omni.html','old',200,2]
 ]){
   const sent=servedFaults.filter(([p,k,s])=>p===path&&k===kind&&s===status).length
   ok(sent>=count,'served '+kind+' for '+path+' during the failed update',sent)
 }
 wrong={};const t0=Date.now();await a.go('#alma-32-21');await settled(a,'alma','32:21');await until(async()=>{const s=Object.keys(JSON.parse(await storesOf(a)));return s.length===1&&s[0]!==old},'old store gone').catch(async e=>{console.log('   state:',await a.ev(`(async()=>{const r=await navigator.serviceWorker.getRegistration();const w=x=>x&&x.scriptURL.slice(-20)+':'+x.state;return JSON.stringify({installing:w(r.installing),waiting:w(r.waiting),active:w(r.active),controller:w(navigator.serviceWorker.controller),stores:await caches.keys(),log:0})})()`),log.slice(-12).join(' '));throw e});console.log('next visit: old store gone after',Date.now()-t0,'ms')
 const st=JSON.parse(await storesOf(a)),k=Object.keys(st)[0];const bk=st[k].filter(u=>/^\/text\//.test(u)).length
 ok(bk===15,'the next visit finishes it: only the new store is left, with all 15 books in the new edition',k+', '+bk);await a.ev(`checkOfflineStatus()`);ok(await until(()=>a.ev(`/All 15/.test(document.getElementById('offline-status').textContent)`)),'the settings say All 15')
 const drop=b=>a.ev(`caches.keys().then(async k=>{const s=await caches.open(k[0]);for(const r of await s.keys())if(r.url.includes('/text/${b}.'))await s.delete(r)})`)
 await drop('jarom');wrong={'/text/jarom.html':{n:99,k:'old'}};await a.cmd('Network.clearBrowserCache');await a.go('#jarom-1-2');ok(await until(()=>a.ev(`/could not be loaded|new edition of the site is ready/.test((document.getElementById('book-jarom')||{}).textContent||'')`)),'online, a wrong file under the right address: a message, never the other text');ok(!(JSON.parse(await storesOf(a))[k].some(u=>new URL(u,B).pathname==='/text/jarom.html')),'and it is not kept');wrong={}
 await a.ev(`switchBook('jarom',1)`);const jr=await settled(a,'jarom','1:2');ok(jr.t.length>0,'asked for again after that, it opens')
 await a.go('#alma-36-3');await settled(a,'alma','36:3');await zz(1500);ok((await a.ev('location.hash'))==='#alma-36-3','the address keeps its verse after a long scroll',await a.ev('location.hash'))
 await a.ev(`document.querySelector('button[aria-label="Search"]').focus();openSearch()`);await until(async()=>{await a.ev(`(()=>{const i=document.getElementById('search-input');i.value='harrowed';i.dispatchEvent(new Event('input'))})()`);await zz(300);return a.ev(`document.querySelectorAll('#search-results .search-result-ref').length`)},'results')
 const tab1=async()=>{for(const ty of ['keyDown','keyUp'])await a.cmd('Input.dispatchKeyEvent',{type:ty,key:'Tab',code:'Tab',windowsVirtualKeyCode:9})},key=async(n,c,x)=>{for(const ty of ['keyDown','keyUp'])await a.cmd('Input.dispatchKeyEvent',{type:ty,key:n,code:n,windowsVirtualKeyCode:c,...(x?{text:x}:{})})}
 {let h='',q=0;await until(async()=>{const x=await a.ev(`document.getElementById('search-results').innerHTML`);q=x===h?q+1:0;h=x;return q>=20},'results drawn')};await a.cmd('Page.bringToFront');await a.ev(`document.getElementById('search-input').focus()`);let hops=0;while(hops<60&&!(await a.ev(`document.activeElement.className==='search-result'`))){await tab1();hops++}
 const ref=await a.ev(`document.activeElement.querySelector('.search-result-ref span')?.textContent`);await key('Enter',13,'\r');let seen='',qq=0;const there=await until(async()=>{const x=await a.ev(`(()=>{if(document.getElementById('search-overlay').classList.contains('open'))return '';const v=[...document.querySelectorAll('.verse')].find(v=>{const r=v.getBoundingClientRect();return r.height&&Math.abs(r.top-(window.verseLine?verseLine():72))<3});return v&&v.closest('.book-content').id+' '+v.querySelector('.verse-num').textContent.trim()})()`);qq=x&&x===seen?qq+1:0;seen=x;return qq>=8&&x},'result opened');ok(!!ref&&ref.endsWith(' '+there.split(' ')[1]),'Tab reaches a search result and Enter opens it',ref+' -> '+there)
 await a.ev(`openSearch()`);await zz(500);await key('Escape',27);ok((await a.ev(`document.activeElement.getAttribute('aria-label')`))==='Search','Escape gives the keyboard back to the search button')
 await a.go('#alma-32-21');await settled(a,'alma','32:21');ok(st[k].some(u=>/search_index/.test(u))&&st[k].some(u=>/stem_index/.test(u)),'search saved too');ok(!st[k].some(u=>/^\/books\//.test(u)),'no old address in the store')
 await until(()=>isNew(c),'old tab reloads itself');ok(1,'the old open tab reloaded itself to the new edition',await c.ev('location.hash'))
 await until(()=>a.ev(`document.readyState==='complete'`));const o3=await settled(a,'alma','32:21');ok(o3.top>=52&&o3.top<160,'bookmark #alma-32-21 opens at the verse','top '+o3.top)
 ok(await a.ev(set)===before,'saved settings kept',before)
 ok((await a.ev(`document.title`))==='The Book of Mormon — Reading Edition'&&!(await a.ev(`!!document.querySelector('meta[name=robots]')`))&&await a.ev(`!!document.querySelector('link[rel=manifest]')`),'title, manifest, open to search engines')

 console.log('--- no room');{const q=await tab(B+'#enos-1-1','q');await settled(q,'enos','1:1');await q.cmd('Storage.overrideQuotaForOrigin',{origin:B.slice(0,-1),quotaSize:1});await q.ev(`caches.keys().then(async k=>{const s=await caches.open(k[0]);for(const r of await s.keys())if(/ether/.test(r.url))await s.delete(r)})`);await q.go('#ether-2-25');const x=await settled(q,'ether','2:25');ok(x.t.length>0&&!JSON.parse(await storesOf(q))[k].some(u=>/ether/.test(u)),'with no room left a book still opens, unsaved');await q.cmd('Storage.overrideQuotaForOrigin',{origin:B.slice(0,-1)});await q.go('#enos-1-1');await q.ev('1')}
 console.log('--- offline');down=true
 for(const [b,r] of [['1nephi','21:11'],['alma','32:21'],['moroni','10:4'],['words-of-mormon','1:5']]){await a.go(`#${b}-${r.replace(':','-')}`);const x=await settled(a,b,r);const want=JSON.parse(readFileSync(join(S,'site-new/data/search_index.json'))).verses.find(v=>r===v.c+':'+v.v&&JSON.parse('["1nephi","2nephi","jacob","enos","jarom","omni","words-of-mormon","mosiah","alma","helaman","3nephi","4nephi","mormon","ether","moroni"]')[v.b]===b).t;
  ok((await isNew(a))&&(x.t===want||before.includes('"modern":true')&&x.t.length>0)&&x.top>=52&&x.top<160,`offline ${b} ${r}`,'top '+x.top)}
 await a.ev(`openSearch()`);await until(async()=>{await a.ev(`(()=>{const i=document.getElementById('search-input');i.value='harrowed';i.dispatchEvent(new Event('input'))})()`);await zz(300);return /verse/.test(await a.ev(`document.getElementById('search-count').textContent`))},'offline search '+await a.ev(`document.getElementById('search-count').textContent+' / '+document.getElementById('search-results')?.textContent?.slice(0,80)`));await zz(400);ok(1,'offline search "harrowed"',await a.ev(`document.getElementById('search-count').textContent`))
 await a.go('?new#ether-1');ok(await until(()=>isNew(a)),'offline, an address with a query opens the page');down=false

 console.log('--- addresses');const d=await tab('about:blank','d')
 for(const [u,b,r] of [['preview/1830/#alma-32-21','alma','32:21'],['books/index.html#mosiah-18-8','mosiah','18:8'],['books/#ether-2-25','ether','2:25'],['index.html#3nephi-11-7','3nephi','11:7'],['?_=5#jacob-5-9','jacob','5:9']]){await d.go(u);const x=await settled(d,b,r);ok(x.top>=52&&x.top<160&&await isNew(d),u,await d.ev('location.pathname+location.hash'))}
 await d.go('books/helaman.html');const l=await until(()=>d.ev(`(document.querySelector('a')||{}).href`));ok(l.endsWith('/?new#helaman-1'),'books/helaman.html links on',l.replace(B,'/'))
 await d.go('analysis/alma.html#v32-21');await until(()=>d.ev(`document.readyState==='complete'`));await zz(300);await d.ev(`document.querySelector('header .go').dispatchEvent(new Event('focus'))`);const g=await d.ev(`document.querySelector('header .go').href`);ok(/\/#alma-32-2[0-2]$/.test(g),'Analysis: Reader goes to the verse',g.replace(B,'/'))
 await d.go('#alma-32-21');await settled(d,'alma','32:21');await d.ev(`document.querySelector('.topbar-icons a').dispatchEvent(new Event('focus'))`);const an=await d.ev(`document.querySelector('.topbar-icons a').href`);ok(an===B+'analysis/compare/alma.html#v32-21','Reader: Analysis goes to the verse',an.replace(B,'/'))
 // every verse address there was: the page of today's numbers against the new one
 const all=JSON.parse(readFileSync(join(S,OLD,'data/search_index.json'))),nw=JSON.parse(readFileSync(join(S,'site-new/data/search_index.json')));const ids=x=>new Set(x.verses.map(v=>(x.bookIds||x.books)[v.b]+' '+v.c+':'+v.v));const A=ids(all),N=ids(nw);ok(A.size===6604&&[...A].every(x=>N.has(x)),'every old verse number exists',A.size)
 let bad=0,tried=0;const lastOf={};for(const v of nw.verses)(lastOf[nw.bookIds[v.b]]??={})[v.c]=v.v
 for(const b of nw.bookIds){const cs=Object.keys(lastOf[b]).map(Number),cc=cs[cs.length>>1],v=Math.ceil(lastOf[b][cc]/2);await d.go(`#${b}-${cc}-${v}`);const x=await settled(d,b,`${cc}:${v}`);tried++;const end=await d.ev(`innerHeight+scrollY>=document.documentElement.scrollHeight-2`);if(!(x.top>=52&&x.top<160)&&!end){bad++;console.log('   ',b,cc,v,x.top)}}
 ok(!bad,'a verse in the middle of each book opens at its place',tried+' tried')
 await d.go('');await until(()=>isNew(d));await zz(500);await d.shot('cut-home.png');await d.ev('showAboutPage()');await zz(400);await d.shot('cut-about.png')

 console.log('--- the way back');root=join(S,OLD);await zz(50)
 await a.go('#alma-32-21');await until(async()=>!(await isNew(a))&&Object.keys(JSON.parse(await storesOf(a))).join()===old,'old site back');const z=await settled(a,'alma','32:21');ok(z.t===o1.t||z.t.length>0,'after the way back the old page and only its store are there','top '+z.top)
 await a.go('#mosiah-18-8');const q=await settled(a,'mosiah','18:8');const oldT=readFileSync(join(S,OLD,'books/mosiah.html'),'utf8').length;ok(!(await isNew(a))&&!/replaced by/.test(q.t)&&oldT>0,'and its books load')
 console.log('404s:',[...new Set(log.filter(x=>x.startsWith('404')))].join(' ')||'none');console.log('script errors:',errors.length?'':'none');for(const e of new Set(errors))console.log('  '+e);if(errors.length)fail++
 console.log(fail?fail+' FAILED':'all passed')
}catch(e){console.log('STOPPED',e.message);console.log('   last requests:',reqs.slice(-40).join(' | '));fail++}
finally{ch.kill();await new Promise(r=>ch.exitCode!==null?r():ch.once('exit',r));srv.closeAllConnections();srv.close();for(let i=0;i<20;i++){try{rmSync(dir,{recursive:true,force:true});break}catch{await zz(250)}}process.exit(fail?1:0)}
