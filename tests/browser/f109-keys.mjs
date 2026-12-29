// F109's keyboard cases, kept in the suite (F165; CodBM's ask on 604ae95), from the five scripts its fix was checked with
// (CodBM's keys109, views109 in Lines and Paragraph, jumpE as jump-tab, bothE as scroll-tab, and strip-cover): Modern's
// changes are reached by Tab, walked by the arrows, opened by Enter and Space and closed by Escape, at 420 and 1280 px, in
// Lines and Paragraph; the first Tab lands at the verse read, also after a jump, a wheel scroll and Back; the strip never
// covers the word it opens. Then the Tab case at the reading line: a verse's bottom 2 px above it, Tab lands at the next
// verse's change. Each Chrome is fresh; a browser command with no answer in 30 s stops its case (F129).
// node f109-keys.mjs <work> <base url of site-new>
import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { mkdtempSync, readFileSync, rmSync, existsSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { setTimeout as wait } from 'node:timers/promises'
import assert from 'node:assert/strict'

const base = new URL(process.argv[3])
assert.equal(base.hostname, '127.0.0.1')
const chrome = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const budgets = [
  { width:420, height:860, rate:4, frame:1250, gap:950 },
  { width:1280, height:900, rate:1, frame:340, gap:240 }
]
const median = a => {
  assert.equal(a.length, 3)
  assert(a.every(v => Number.isFinite(v) && v > 0))
  return a.slice().sort((a,b) => a-b)[1]
}
async function until(fn, step) {
  const limit = Date.now()+20000
  do {
    const value = await fn()
    if (value) return value
    await wait(50)
  } while (Date.now()<limit)
  throw Error('timeout at '+step)
}

async function session({width,height,rate,start='#alma-5-51'}, body) {
  const dir = mkdtempSync(join(tmpdir(),'alma-speed-'))
  const child = spawn(chrome, ['--headless=new','--no-first-run','--remote-debugging-port=0',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir='+dir,'about:blank'], {stdio:'ignore'})
  const exited = once(child,'close').catch(e=>{errors.push(e.message)})
  const errors = [], pending = new Map()
  let ws, id=0
  try {
    const path = join(dir,'DevToolsActivePort')
    const port = await until(()=>existsSync(path) && readFileSync(path,'utf8').split('\n')[0].trim(),'Chrome port')
    const tabs = await (await fetch('http://127.0.0.1:'+port+'/json',{signal:AbortSignal.timeout(5000)})).json()
    ws = new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl)
    await once(ws,'open',{signal:AbortSignal.timeout(5000)})
    ws.onmessage = e => {
      const msg = JSON.parse(e.data)
      if (msg.method==='Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.text)
      pending.get(msg.id)?.(msg)
    }
    const cmd = (method, params={}) => new Promise((resolve,reject)=>{
      const key = ++id
      const timer = setTimeout(()=>reject(Error('no reply in 30 s to '+method+' '+(params.expression||'').slice(0,90))),30000)
      pending.set(key,msg=>{
        clearTimeout(timer)
        pending.delete(key)
        if (msg.error) reject(Error(method+' '+msg.error.message))
        else resolve(msg.result)
      })
      ws.send(JSON.stringify({id:key,method,params}))
    })
    const ev = async expression=>{
      const reply = await cmd('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true})
      if (reply.exceptionDetails) throw Error(reply.exceptionDetails.exception?.description || expression)
      return reply.result.value
    }
    const resize = (w,h)=>cmd('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:width<600})
    await cmd('Runtime.enable')
    await resize(width,height)
    await cmd('Emulation.setCPUThrottlingRate',{rate})
    await cmd('Page.navigate',{url:base.href+start})
    await until(()=>ev("document.readyState==='complete' && !!window.bookMeta"),'home')
    await wait(1600)
    await body({cmd,ev,resize})
    assert.deepEqual(errors,[])
  } finally {
    ws?.close()
    child.kill()
    await exited
    rmSync(dir,{recursive:true,force:true,maxRetries:10,retryDelay:150})
  }
}



let failed=0
const expected=['saith','unto','yea','crieth','unto','unto','ye','repent ye','unto']
{const name='keys109',f0=failed;console.log('--- '+name)
for(const b of budgets)for(const lines of [true,false]){
 console.log('start',b.width,lines)
 try{await session({...b,rate:1,start:'#alma-5-51'},async({cmd,ev})=>{
 const key=async(n,shift=false)=>{
  const k={Tab:9,Enter:13,Escape:27,Space:32,ArrowLeft:37,ArrowRight:39,ArrowUp:38,ArrowDown:40}[n]
  for(const type of ['keyDown','keyUp']) await cmd('Input.dispatchKeyEvent',{type,code:n,key:n==='Space'?' ':n,windowsVirtualKeyCode:k,modifiers:shift?8:0,...(type==='keyDown'&&n==='Space'?{text:' '}:type==='keyDown'&&n==='Enter'?{text:'\r'}:{})})
  await wait(90)
 }
 const state=()=>ev(`(()=>{const a=document.activeElement, v=a.closest('.verse'), rect=a.getBoundingClientRect(), tip=document.querySelector('#aid-tip')
 const stop=[...document.querySelectorAll('.swap[tabindex="0"]')]
 return {focus:a.id||a.getAttribute('aria-label')||a.className||a.tagName,stops:stop.length,ref:v?.querySelector('.verse-num').textContent.trim(),old:a.dataset.orig,mod:a.dataset.mod,
 idx:v?[...v.querySelectorAll('.swap')].filter(w=>w.dataset.mod&&w.getClientRects().length).indexOf(a):-1,
 role:a.getAttribute('role'),active:a.getAttribute('aria-expanded'),lines:document.body.classList.contains('show-lines'),modern:document.body.classList.contains('aid-active'),para:!!a.closest('.line-para'),
 top:Math.round(rect.top),visible:rect.height>0&&rect.top>=barsEnd()-1&&rect.bottom<=(tip.offsetHeight?tip.getBoundingClientRect().top:innerHeight)+1,
 hash:location.hash,history:history.length,tip:tip.offsetHeight?tip.innerText:'',y:scrollY}
 })()`)
 const check=(ok,reason,s)=>{if(!ok){failed++;console.log('FAIL',b.width,lines,reason,JSON.stringify(s))}}
 const tabs=async(sel,back=false)=>{
  for(let i=0;i<45;i++){
   if(await ev('document.activeElement.matches('+JSON.stringify(sel)+')'))return
   await key('Tab',back)
  }
  throw Error('unreachable '+sel+' '+JSON.stringify(await state()))
 }
 await until(()=>ev("location.hash.includes('alma-5')&&document.querySelector('#ch-alma-5')?.offsetHeight&&!window._pendingVerseScroll"),'landing')
 let s=await state()
 check(!s.stops&&!s.modern,'off',s)
 if(s.lines!==lines){await tabs('#lines-pill');await key('Enter');await wait(650)}
 await tabs('#aid-pill');await key('Enter');await wait(800)
 s=await state();console.log('enabled',s.stops,s.hash,s.y)
 if(s.stops!==1)throw Error('expected one stop '+s.stops)
 const hist=s.history
 await tabs('.swap')
 const word=async i=>{
  const a=await state()
  check(a.stops===1&&a.ref===(i===8?'5:52':'5:51')&&a.old===expected[i]&&a.idx===(i===8?0:i)&&a.para!==lines&&a.role==='button'&&a.focus.includes(a.mod)&&a.visible&&a.history===hist,'word '+(i+1),a)
  return a
 }
 const first=await word(0)
 console.log('first',JSON.stringify(first))
 await key('Enter')
 s=await state();check(s.tip.includes('1830:')&&s.tip.includes('saith')&&s.active==='true','enter',s)
 await key('Escape');s=await word(0);check(!s.tip&&s.active==='false','escape',s)
 for(let i=1;i<=8;i++){await key(i%2?'ArrowRight':'ArrowDown');await word(i)}
 for(let i=7;i>=0;i--){
  await key(i%2?'ArrowLeft':'ArrowUp');const current=await word(i)
  if(i===7){
   await key('Space');s=await state()
   check(s.tip.includes('repent ye')&&Math.abs(s.y-current.y)<=2&&s.visible,'space',s)
   await tabs('.tip-close');await key('Enter');await wait(300)
   s=await word(7);check(!s.tip,'close',s)
  }
 }
 await key('Tab');s=await state();check(!s.old,'tab out',s)
 await key('Tab',true);await word(0)
 await key('Tab',true);s=await state();check(!s.old,'backtab out',s)
 await tabs('#aid-pill',true);await key('Enter');await wait(600)
 s=await state();check(!s.modern&&!s.stops&&!s.tip,'disabled',s)
 console.log('completed',b.width,lines)
 })}catch(e){failed++;console.log('STOPPED',e.message)}
}
console.log(name+': '+(failed-f0)+' failures')}
{const name='views109-both',f0=failed;console.log('--- '+name)
for(const b of budgets)for(const lines of [true,false]){
 console.log('start',b.width,lines)
 try{await session({...b,rate:1,start:'#alma-32-1'},async({cmd,ev})=>{
 const key=async(n,shift=false)=>{
  const k={Tab:9,Enter:13,Escape:27,Space:32,ArrowLeft:37,ArrowRight:39,ArrowUp:38,ArrowDown:40}[n]
  for(const type of ['keyDown','keyUp']) await cmd('Input.dispatchKeyEvent',{type,code:n,key:n==='Space'?' ':n,windowsVirtualKeyCode:k,modifiers:shift?8:0,...(type==='keyDown'&&n==='Space'?{text:' '}:type==='keyDown'&&n==='Enter'?{text:'\r'}:{})})
  await wait(90)
 }
 const state=()=>ev(`(()=>{const a=document.activeElement, v=a.closest('.verse'), rect=a.getBoundingClientRect(), tip=document.querySelector('#aid-tip')
 const stop=[...document.querySelectorAll('.swap[tabindex="0"]')]
 return {focus:a.id||a.getAttribute('aria-label')||a.className||a.tagName,stops:stop.length,ref:v?.querySelector('.verse-num').textContent.trim(),old:a.dataset.orig,mod:a.dataset.mod,
 idx:v?[...v.querySelectorAll('.swap')].filter(w=>w.dataset.mod&&w.getClientRects().length).indexOf(a):-1,
 role:a.getAttribute('role'),active:a.getAttribute('aria-expanded'),lines:document.body.classList.contains('show-lines'),modern:document.body.classList.contains('aid-active'),para:!!a.closest('.line-para'),
 top:Math.round(rect.top),visible:rect.height>0&&rect.top>=barsEnd()-1&&rect.bottom<=(tip.offsetHeight?tip.getBoundingClientRect().top:innerHeight)+1,
 hash:location.hash,history:history.length,tip:tip.offsetHeight?tip.innerText:'',y:scrollY}
 })()`)
 const check=(ok,reason,s)=>{if(!ok){failed++;console.log('FAIL',b.width,lines,reason,JSON.stringify(s))}}
 const tabs=async(sel,back=false)=>{
  for(let i=0;i<45;i++){
   if(await ev('document.activeElement.matches('+JSON.stringify(sel)+')'))return
   await key('Tab',back)
  }
  throw Error('unreachable '+sel+' '+JSON.stringify(await state()))
 }
 await until(()=>ev("location.hash.includes('alma-32')&&document.querySelector('#ch-alma-32')?.offsetHeight&&!window._pendingVerseScroll"),'landing')
 let s=await state()
 check(!s.stops&&!s.modern,'off',s)
 if(s.lines!==lines){await tabs('#lines-pill');await key('Enter');await wait(650)}
 await tabs('#aid-pill');await key('Enter');await wait(800)
 s=await state();console.log('enabled',s.stops,s.hash,s.y)
 if(s.stops!==1)throw Error('expected one stop '+s.stops)
 const hist=s.history
 const entry=()=>ev(`(()=>{let a=document.querySelector('.swap[tabindex="0"]');return [document.elementFromPoint(innerWidth/2,verseLine()+25)?.closest('.verse')?.querySelector('.verse-num')?.textContent, a?.closest('.verse').querySelector('.verse-num').textContent, a?.getBoundingClientRect().top]})()`)
 console.log('before Tab',await entry())
 
 await tabs('.swap')
 s=await state();console.log('after tab',await entry(),s.old)
 await key('Enter'); s=await state()
 check(s.tip.includes('And it came to pass that'),'Alma 32:1 original',s)
 await key('Escape');await key('ArrowRight');s=await state()
 check(s.old==='did go','next did go',s)
 await tabs('#lines-pill',true);await key('Enter');await wait(650)
 console.log('layout changed',await entry())
 await tabs('.swap');s=await state()
 check(s.old==='did go'&&s.para===lines&&s.visible,'after Lines',s)
 await tabs('#aid-pill',true);await key('Enter');await wait(550)
 s=await state();check(!s.stops&&!s.modern&&!s.tip,'off',s)
 await tabs('[aria-controls=search-overlay]',true);await key('Enter');await wait(500)
 await key('ArrowRight');await key('Space')
 console.log('search',await ev("document.activeElement.id"),await ev("location.hash"))
 await key('Escape');await wait(500)
 await key('ArrowRight');await wait(1500)
 console.log('ordinary right arrow',await ev("location.hash"))
 })}catch(e){failed++;console.log('STOPPED',e.message)}
}
console.log(name+': '+(failed-f0)+' failures')}
{const name='jump-tab',f0=failed;console.log('--- '+name)
for(const b of budgets)for(const lines of [true,false]){
 console.log('start',b.width,lines)
 try{await session({...b,rate:1,start:'#alma-5-51'},async({cmd,ev})=>{
 const key=async(n,shift=false)=>{
  const k={Tab:9,Enter:13,Escape:27,Space:32,ArrowLeft:37,ArrowRight:39,ArrowUp:38,ArrowDown:40}[n]
  for(const type of ['keyDown','keyUp']) await cmd('Input.dispatchKeyEvent',{type,code:n,key:n==='Space'?' ':n,windowsVirtualKeyCode:k,modifiers:shift?8:0,...(type==='keyDown'&&n==='Space'?{text:' '}:type==='keyDown'&&n==='Enter'?{text:'\r'}:{})})
  await wait(60)
 }
 const state=()=>ev(`(()=>{const a=document.activeElement, v=a.closest('.verse'), rect=a.getBoundingClientRect(), tip=document.querySelector('#aid-tip')
 const stop=[...document.querySelectorAll('.swap[tabindex="0"]')]
 return {focus:a.id||a.getAttribute('aria-label')||a.className||a.tagName,stops:stop.length,ref:v?.querySelector('.verse-num').textContent.trim(),old:a.dataset.orig,mod:a.dataset.mod,
 idx:v?[...v.querySelectorAll('.swap')].filter(w=>w.dataset.mod&&w.getClientRects().length).indexOf(a):-1,
 role:a.getAttribute('role'),active:a.getAttribute('aria-expanded'),lines:document.body.classList.contains('show-lines'),modern:document.body.classList.contains('aid-active'),para:!!a.closest('.line-para'),
 top:Math.round(rect.top),visible:rect.height>0&&rect.top>=barsEnd()-1&&rect.bottom<=(tip.offsetHeight?tip.getBoundingClientRect().top:innerHeight)+1,
 hash:location.hash,history:history.length,tip:tip.offsetHeight?tip.innerText:'',y:scrollY}
 })()`)
 const check=(ok,reason,s)=>{if(!ok){failed++;console.log('FAIL',b.width,lines,reason,JSON.stringify(s))}}
 const tabs=async(sel,back=false)=>{
  for(let i=0;i<45;i++){
   if(await ev('document.activeElement.matches('+JSON.stringify(sel)+')'))return
   await key('Tab',back)
  }
  throw Error('unreachable '+sel+' '+JSON.stringify(await state()))
 }
 await until(()=>ev("location.hash.includes('alma-5')&&document.querySelector('#ch-alma-5')?.offsetHeight&&!window._pendingVerseScroll"),'landing')
 let s=await state()
 check(!s.stops&&!s.modern,'off',s)
 if(s.lines!==lines){await tabs('#lines-pill');await key('Enter');await wait(650)}
 await tabs('#aid-pill');await key('Enter');await wait(800)
 s=await state();console.log('enabled',s.stops,s.hash,s.y)
 if(s.stops!==1)throw Error('expected one stop '+s.stops)
 const hist=s.history
 await tabs('.swap')
 const entry=()=>ev(`(()=>{let a=document.querySelector('.swap[tabindex="0"]');return [document.elementFromPoint(innerWidth/2,verseLine()+25)?.closest('.verse')?.querySelector('.verse-num')?.textContent, a?.closest('.verse').querySelector('.verse-num').textContent, a?.getBoundingClientRect().top]})()`)

 await key('ArrowRight')
 for(const mode of ['Enter','Space','click']){
 const xy=await ev("(()=>{window.coverWord=document.activeElement;scrollBy(0,coverWord.getBoundingClientRect().bottom-(innerHeight-20));const r=coverWord.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()")
 await wait(400)
 const before=await state()
 if(mode==='click'){for(const type of ['mousePressed','mouseReleased'])await cmd('Input.dispatchMouseEvent',{type,...xy,button:'left',clickCount:1})}else await key(mode)
 await wait(400)
 s=await state()
 const [bottom,top]=await ev("[coverWord.getBoundingClientRect().bottom,document.querySelector('#aid-tip').getBoundingClientRect().top]")
 console.log(b.width,mode,bottom,top,s.y-before.y,s.tip)
 check(s.tip.includes(before.old)&&top>=bottom&&top-bottom<11,'cover',s)
 await key('Escape');check(await ev('document.activeElement===coverWord'),'focus',await state())
 }
 await tabs('#aid-pill',true)
 await ev("location.hash='#alma-32-1'");await wait(1800)
 console.log('jump',await entry());await tabs('.swap');s=await state();console.log('tab',await entry(),s.old)
 check(s.ref==='32:1'&&s.visible,'jump',s)

 await key('ArrowRight')
 await ev("location.hash='#alma-5-51'");await wait(1800)
 console.log('focused jump',await entry(),(await state()).ref)
 await key('ArrowRight');s=await state();console.log('after right',await entry(),s.ref,s.hash)
 check(s.ref==='5:51'&&s.visible,'focused jump arrow',s)
 })}catch(e){failed++;console.log('STOPPED',e.message)}
}
console.log(name+': '+(failed-f0)+' failures')}
{const name='scroll-tab',f0=failed;console.log('--- '+name)
for(const b of budgets)for(const lines of [true,false]){
 console.log('start',b.width,lines)
 try{await session({...b,rate:1,start:'#alma-5-51'},async({cmd,ev})=>{
 const key=async(n,shift=false)=>{
  const k={Tab:9,Enter:13,Escape:27,Space:32,ArrowLeft:37,ArrowRight:39,ArrowUp:38,ArrowDown:40}[n]
  for(const type of ['keyDown','keyUp']) await cmd('Input.dispatchKeyEvent',{type,code:n,key:n==='Space'?' ':n,windowsVirtualKeyCode:k,modifiers:shift?8:0,...(type==='keyDown'&&n==='Space'?{text:' '}:type==='keyDown'&&n==='Enter'?{text:'\r'}:{})})
  await wait(60)
 }
 const state=()=>ev(`(()=>{const a=document.activeElement, v=a.closest('.verse'), rect=a.getBoundingClientRect(), tip=document.querySelector('#aid-tip')
 const stop=[...document.querySelectorAll('.swap[tabindex="0"]')]
 return {focus:a.id||a.getAttribute('aria-label')||a.className||a.tagName,stops:stop.length,ref:v?.querySelector('.verse-num').textContent.trim(),old:a.dataset.orig,mod:a.dataset.mod,
 idx:v?[...v.querySelectorAll('.swap')].filter(w=>w.dataset.mod&&w.getClientRects().length).indexOf(a):-1,
 role:a.getAttribute('role'),active:a.getAttribute('aria-expanded'),lines:document.body.classList.contains('show-lines'),modern:document.body.classList.contains('aid-active'),para:!!a.closest('.line-para'),
 top:Math.round(rect.top),visible:rect.height>0&&rect.top>=barsEnd()-1&&rect.bottom<=(tip.offsetHeight?tip.getBoundingClientRect().top:innerHeight)+1,
 hash:location.hash,history:history.length,tip:tip.offsetHeight?tip.innerText:'',y:scrollY}
 })()`)
 const check=(ok,reason,s)=>{if(!ok){failed++;console.log('FAIL',b.width,lines,reason,JSON.stringify(s))}}
 const tabs=async(sel,back=false)=>{
  for(let i=0;i<45;i++){
   if(await ev('document.activeElement.matches('+JSON.stringify(sel)+')'))return
   await key('Tab',back)
  }
  throw Error('unreachable '+sel+' '+JSON.stringify(await state()))
 }
 await until(()=>ev("location.hash.includes('alma-5')&&document.querySelector('#ch-alma-5')?.offsetHeight&&!window._pendingVerseScroll"),'landing')
 let s=await state()
 check(!s.stops&&!s.modern,'off',s)
 if(s.lines!==lines){await tabs('#lines-pill');await key('Enter');await wait(650)}
 await tabs('#aid-pill');await key('Enter');await wait(800)
 s=await state();console.log('enabled',s.stops,s.hash,s.y)
 if(s.stops!==1)throw Error('expected one stop '+s.stops)
 const hist=s.history
 const entry=()=>ev(`(()=>{let a=document.querySelector('.swap[tabindex="0"]');return [document.elementFromPoint(innerWidth/2,verseLine()+25)?.closest('.verse')?.querySelector('.verse-num')?.textContent, a?.closest('.verse').querySelector('.verse-num').textContent, a?.getBoundingClientRect().top]})()`)


 await cmd('Input.dispatchMouseEvent',{type:'mouseWheel',x:200,y:400,deltaX:0,deltaY:2400})
 await wait(1300)
 const before=await entry(),y=(await state()).y
 console.log('reading',before,y)
 await tabs('.swap');s=await state();console.log('after Tab',await entry(),s.ref,s.y-y)
 check(s.visible&&s.y>=y-150,'Tab after scrolling',s)

 await tabs('#aid-pill',true)
 await ev("location.hash='#alma-32-1'");await wait(1700);await tabs('.swap');await key('ArrowRight')
 await ev("history.back()");await wait(1700)
 console.log('back',await entry(),(await state()).ref,await ev('location.hash'))
 await key('ArrowRight');await wait(750)
 console.log('after right',await entry(),(await state()).ref,await ev('location.hash'))
 s=await state();check(!!s.ref&&!s.ref.startsWith('32:')&&s.visible&&!s.hash.includes('alma-32'),'Back then arrow',s)   // stays where Back went
 })}catch(e){failed++;console.log('STOPPED',e.message)}
}
console.log(name+': '+(failed-f0)+' failures')}
{const name='strip-cover',f0=failed;console.log('--- '+name)
try{await session({width:420,height:860,rate:1,start:'#alma-5-51'},async({cmd,ev})=>{
  const key = async (n, code) => { for (const type of ['keyDown', 'keyUp']) await cmd('Input.dispatchKeyEvent', { type, code: n, key: n, windowsVirtualKeyCode: code, ...(type === 'keyDown' && n === 'Enter' ? { text: '\r' } : {}) }); await wait(150) }
  await until(() => ev("document.readyState==='complete'&&!!window.bookMeta&&!!document.querySelector('#ch-alma-5')?.offsetHeight&&!window._pendingVerseScroll"), 'landing')
  if (!(await ev("document.body.classList.contains('show-lines')"))) { await ev("document.getElementById('lines-pill').click()"); await wait(700) }
  await ev("document.getElementById('aid-pill').click()"); await wait(900)
  // a change shown in Lines, placed 20 px above the bottom of the screen
  const place = `(()=>{const w=[...document.querySelectorAll('#book-content-container .swap')].find(w=>w.dataset.mod&&!w.closest('.line-para')&&w.getBoundingClientRect().top>innerHeight*.5);
    if(!w)return null; w.id='probe-swap'; const r=w.getBoundingClientRect(); scrollBy(0,r.bottom-(innerHeight-20)); return Math.round(w.getBoundingClientRect().bottom)})()`
  const look = `(()=>{const w=document.getElementById('probe-swap'),t=document.getElementById('aid-tip'),r=w.getBoundingClientRect(),tr=t.getBoundingClientRect();
    return {bottom:Math.round(r.bottom),top:Math.round(r.top),strip:t.style.display!=='none'?Math.round(tr.top):null,says:t.innerText.replace(/\\s+/g,' ').trim(),orig:w.dataset.orig,bars:Math.round(barsEnd())}})()`
  for (const how of ['Enter', 'click']) {
    await ev("(()=>{const t=document.getElementById('aid-tip');if(t.style.display!=='none')t.querySelector('.tip-close').click()})()"); await wait(200)
    const at = await ev(place); await wait(300)
    if (at === null) { failed++; console.log('FAIL', how, 'no change found below half the screen'); continue }
    if (how === 'Enter') { await ev("(()=>{const w=document.getElementById('probe-swap');w.tabIndex=0;w.focus({preventScroll:true})})()"); await key('Enter', 13) }
    else { const c = await ev("(()=>{const r=document.getElementById('probe-swap').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
      for (const type of ['mousePressed', 'mouseReleased']) await cmd('Input.dispatchMouseEvent', { type, x: c[0], y: c[1], button: 'left', clickCount: 1 }); await wait(200) }
    const s = await ev(look)
    const ok = s.strip !== null && s.bottom <= s.strip && s.top >= s.bars && s.says.includes(s.orig)
    if (!ok) failed++
    console.log(ok ? 'ok  ' : 'FAIL', how, 'placed at bottom', at, JSON.stringify(s))
  }
})}catch(e){failed++;console.log('STOPPED',name,e.message)}
console.log(name+': '+(failed-f0)+' failures')}
{const name='tab-at-the-line',f0=failed;console.log('--- '+name)
// CodBM's ask on 604ae95: Modern on, a verse A with a change and a next verse B with one, A's bottom put 2 px above the
// reading line (the bars' bottom + 20, read from the page), then Tab into the words: the stop is the first change at or
// after B, as the verse read is B. (At this boundary a change in A's last row stands above the bars, so the code before
// F165 also passed it; a planted copy, kept privately, shows a wrong verseRead failing it.)
for(const b of budgets)for(const lines of [true,false]){
 try{await session({...b,rate:1,start:'#alma-32-1'},async({cmd,ev})=>{
  const key=async(n,shift=false)=>{for(const type of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type,code:n,key:n,windowsVirtualKeyCode:{Tab:9}[n],modifiers:shift?8:0});await wait(90)}
  await until(()=>ev("!!document.querySelector('#ch-alma-32')?.offsetHeight&&!window._pendingVerseScroll"),'landing')
  if(await ev("document.body.classList.contains('show-lines')")!==lines){await ev("document.getElementById('lines-pill').click();1");await wait(700)}
  await ev("document.getElementById('aid-pill').click();1");await wait(900)
  const SHOWN="const L=document.body.classList.contains('show-lines'),shown=w=>w.dataset.mod&&!!w.closest('.line-para')!==L&&w.getClientRects().length>0;"
  const LINE="const end=Math.max(0,...['topbar','layer-bar'].map(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length?e.getBoundingClientRect().bottom:0})),line=Math.round(end)+20;"
  const P=await ev(`(()=>{${SHOWN}${LINE}const vs=[...document.querySelectorAll('#ch-alma-32 .verse')].filter(v=>v.getBoundingClientRect().height);
   for(let i=0;i+1<vs.length;i++){const A=vs[i],B=vs[i+1];if([...A.querySelectorAll('.swap')].some(shown)&&[...B.querySelectorAll('.swap')].some(shown)){
    A.dataset.f165='a';B.dataset.f165='b';scrollBy(0,A.getBoundingClientRect().bottom-(line-2));return {a:A.querySelector('.verse-num').textContent.trim(),b:B.querySelector('.verse-num').textContent.trim()}}}return null})()`)
  if(!P)throw Error('no verse pair with changes in Alma 32')
  await wait(800)
  const S=await ev(`(()=>{${SHOWN}${LINE}const A=document.querySelector('[data-f165="a"]'),B=document.querySelector('[data-f165="b"]');
   const list=[...document.querySelectorAll('#book-content-container .swap')].filter(shown),want=list.find(w=>w.closest('.verse')===B||(B.compareDocumentPosition(w)&Node.DOCUMENT_POSITION_FOLLOWING));
   if(want)want.dataset.f165want='1';return {line,bottom:Math.round(A.getBoundingClientRect().bottom*10)/10,want:want&&want.dataset.orig}})()`)
  if(!(S.bottom>108&&S.bottom<=S.line&&S.want)){failed++;console.log('FAIL',b.width,lines,'placing',JSON.stringify(P),JSON.stringify(S));return}
  await ev("document.getElementById('aid-pill').focus({preventScroll:true});1")
  for(let i=0;i<45;i++){if(await ev("document.activeElement.matches('.swap')"))break;await key('Tab')}
  const R=await ev(`(()=>{const a=document.activeElement;return {swap:a.matches('.swap'),want:a.dataset.f165want==='1',verse:a.closest('.verse')?.querySelector('.verse-num').textContent.trim(),orig:a.dataset.orig}})()`)
  const good=R.swap&&R.want
  if(!good)failed++
  console.log(good?'ok  ':'FAIL',b.width,lines?'Lines':'Paragraph',`${P.a} bottom at ${S.bottom} (line ${S.line}): Tab lands on the first change at or after ${P.b}`,JSON.stringify(R))
 })}catch(e){failed++;console.log('STOPPED',name,b.width,lines,e.message)}
}
console.log(name+': '+(failed-f0)+' failures')}
console.log(failed?failed+' failed':'all passed')
process.exitCode=failed?1:0
