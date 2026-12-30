// F201. node tests/browser/forward.mjs <assembled site> <base url>
// Run against the same local HTTP server as search-page.mjs, with a fresh Chrome profile.
import {spawn} from 'node:child_process'
import {existsSync, mkdtempSync, readFileSync, readdirSync, rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join, sep} from 'node:path'
import {setTimeout as sleep} from 'node:timers/promises'

const [site,base]=process.argv.slice(2)
if(!site || !/^http:\/\/(localhost|127\.0\.0\.1):\d+\/$/.test(base))
  throw Error('Give the assembled site and its local base URL with trailing slash')
let failures=0
function check(pass,name,info=''){
  if(!pass) failures++
  console.log((pass?'ok   ':'FAIL ')+name+(info?' | '+info:''))
}

// Checking both trees catches a missing old file as well as a dangling target.
// A directory index may point to the directory itself. The older clause-pieces
// bookmarks should go directly to clauses without another forwarding page.
function pages(dir){
  return readdirSync(join(site,dir),{recursive:true}).filter(p=>p.endsWith('.html')).map(p=>p.split(sep).join('/'))
}
const canonical=new Set(pages('analysis')), old=new Set(pages('1830'))
const retired=[...canonical].filter(p=>p.startsWith('clauses/')).map(p=>'clause-pieces/'+p.slice(8))
const bad=[]
for(const file of new Set([...canonical,...retired,...old])){
  const target=file.replace(/^clause-pieces\//,'clauses/')
  if(!old.has(file)||!canonical.has(target)){bad.push(file+' missing source or target');continue}
  const html=readFileSync(join(site,'1830',file),'utf8')
  const calls=[...html.matchAll(/<script\b[^>]*>\s*(?:window\.)?location\.replace\(\s*(['"])([^'"]+)\1\s*\+\s*location\.search\s*\+\s*location\.hash\s*\)\s*;?\s*<\/script>/gi)]
  const want=new URL('analysis/'+target,base).href
  const got=calls.length===1?new URL(calls[0][2],base+'1830/'+file).href:''
  if(got!==want && !(got.endsWith('/')&&got+'index.html'===want))bad.push(file)
}
check(old.size>0&&!bad.length,'all '+old.size+' old HTML addresses forward directly to existing Analysis pages',bad.slice(0,6).join(', '))

const dir=mkdtempSync(join(tmpdir(),'forward-'))
const chrome=spawn(process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',
  ['--headless=new','--no-first-run','--disable-gpu','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'})
let step='start Chrome',ws
const errors=[]
async function until(fn){
  for(let i=0;i<240;i++){
    const value=await fn()
    if(value)return value
    await sleep(50)
  }
  throw Error('timeout at '+step)
}
try{
  const pf=join(dir,'DevToolsActivePort')
  const port=await until(()=>existsSync(pf)&&readFileSync(pf,'utf8').split('\n')[0])
  const page=await until(async()=>(await (await fetch('http://127.0.0.1:'+port+'/json')).json()).find(t=>t.type==='page'))
  ws=new WebSocket(page.webSocketDebuggerUrl)
  await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject})
  let id=0
  const pending=new Map()
  ws.onmessage=m=>{
    const d=JSON.parse(m.data)
    if(d.id)pending.get(d.id)?.(d)
    if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text)
  }
  function cmd(method,params={}){
    return new Promise((resolve,reject)=>{
      const k=++id, timer=setTimeout(()=>reject(Error('no reply in 30 s to '+method+' at '+step)),30000)
      pending.set(k,d=>{
        clearTimeout(timer);pending.delete(k)
        if(d.error)reject(Error(d.error.message));else resolve(d.result)
      })
      ws.send(JSON.stringify({id:k,method,params}))
    })
  }
  async function ev(expression){
    const reply=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true})
    if(reply.exceptionDetails)throw Error(reply.exceptionDetails.exception?.description||reply.exceptionDetails.text)
    return reply.result.value
  }
  await cmd('Runtime.enable')
  await cmd('Network.enable')
  await cmd('Network.setCacheDisabled',{cacheDisabled:true})
  async function visit(from,to,ready){
    step=from+' -> '+to
    const nav=await cmd('Page.navigate',{url:base+from})
    if(nav.errorText)throw Error(nav.errorText+' at '+step)
    await until(()=>ev('location.href==='+JSON.stringify(base+to)+' && document.readyState==="complete" && ('+ready+')'))
  }
  const history=()=>cmd('Page.getNavigationHistory')
  // Use a real preceding document. A second navigation instead of replace()
  // would leave the forwarding page in history, even if Back skips it.
  async function trip(from,to,ready,controlled){
    const marker='analysis/about.html'
    await visit(marker,marker,'!!document.querySelector("header")')
    const before=await history(),entry=before.entries[before.currentIndex]
    await visit(from,to,ready)
    const after=await history()
    check(await ev('!!navigator.serviceWorker.controller')===controlled,step+' worker='+controlled)
    check(after.entries[after.currentIndex-1]?.id===entry.id,'no extra history entry for '+from)
    step='one Back from '+to
    await ev('history.back()')
    await until(()=>ev('location.href==='+JSON.stringify(base+marker)+' && document.readyState==="complete"'))
    const back=await history()
    check(back.entries[back.currentIndex].id===entry.id,step)
  }
  const search='analysis/search/', field='!!document.getElementById("q")'
  const result=tab=>'typeof tab!=="undefined" && tab==='+JSON.stringify(tab)+' && hits.length>0 && !document.getElementById("results").hidden'
  const q='#q=faith', comparison=q+'&compare=ABBBBBBBBBBBBBB&k=100&by=form&min=2'
  const profile='#q=lemma%3Acome&profile=%5B%5D&unit=&p=0'
  for(const controlled of [false,true]){
    if(controlled){
      await visit('','','!!navigator.serviceWorker.controller')
      check(await ev('caches.keys().then(names=>names.some(n=>n.startsWith("bomreader-")))'),'reader store exists')
    }
    for(const prefix of ['1830/','analysis/']){
      await trip(prefix+'search',search,field,controlled)
      await trip(prefix+'search?x=1#q',search+'?x=1#q',field,controlled)
    }
    await trip('1830/search/'+q,search+q,result('Concordance'),controlled)
    await trip('1830/search/'+comparison,search+comparison,result('Compare books')+' && comparisonData?.min===2',controlled)
    await trip('1830/search/'+profile,search+profile,result('Profile')+' && !!document.querySelector("#profile a")',controlled)
    if(controlled){
      // Inspect all stores after real searches, including book downloads.
      await sleep(500)
      const kept=await ev(`(async()=>{
        const found=[]
        for(const name of await caches.keys()){
          const c=await caches.open(name)
          for(const r of await c.keys()){
            const p=new URL(r.url).pathname
            if(/^\\/(1830|analysis)\\/search(\\/|$)/.test(p))found.push(name+' '+p)
          }
        }
        return found
      })()`)
      check(!kept.length,'no store holds either search path or its files',kept.slice(0,5).join(', '))
    }
  }
  for(const [from,to] of [['alma.html#v32-21','alma.html#v32-21'],['compare/enos.html','compare/enos.html'],
    ['',''],['clause-pieces/alma.html#v32-21','clauses/alma.html#v32-21']]){
    await trip('1830/'+from,'analysis/'+to,to.includes('#')?'!!document.getElementById("v32-21")':'!!document.querySelector("header")',true)
  }
  check(!errors.length,'no script errors',errors.join(' / '))
}catch(e){check(false,step,e.message)}
finally{
  ws?.close()
  chrome.kill()
  await sleep(300)
  rmSync(dir,{force:true,recursive:true,maxRetries:5,retryDelay:150})
}
console.log(failures?failures+' FAILED':'all passed')
process.exitCode=failures?1:0
