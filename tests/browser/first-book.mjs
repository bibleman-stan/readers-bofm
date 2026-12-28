// F107. First visit by bookmark. Force both orders of the book and the worker's takeover.
// node tests/browser/first-book.mjs <assembled site>
import {spawn} from 'node:child_process'
import {tmpdir} from 'node:os'
import {mkdtempSync, readFileSync, existsSync, rmSync} from 'node:fs'
import {join} from 'node:path'
import {createServer} from 'node:http'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const root = process.argv[2]
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms))
const chrome = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const stamp = readFileSync(join(root, 'index.html'), 'utf8').match(/var THIS_RELEASE = '([0-9a-f]{10})'/)[1]
const began = Date.now()
let step
async function until(check, label) {
  step = label
  for (let i = 0; i < 200; i++) {
    if (await check()) return
    await sleep(50)
  }
  throw Error('timeout waiting for ' + label)
}

async function visit(book, chapter, bookFirst) {
  const file = '/text/' + book + '.html'
  const path = file + '?v=' + stamp
  const expected = createHash('sha256').update(readFileSync(join(root, file))).digest('hex')
  let release, requests = 0, offline = false
  const gate = new Promise(resolve => { release = resolve })
  const server = createServer(async (req, res) => {
    if (offline) return req.socket.destroy()
    const name = new URL(req.url, 'http://localhost').pathname
    if (name === file) requests++
    if (name === (bookFirst ? '/sw.js' : file)) await gate
    if (name !== '/' && !/^\/[a-z0-9_/-]+\.(html|js|json|png)$/.test(name)) {
      res.writeHead(404).end()
      return
    }
    try {
      const bytes = readFileSync(join(root, name === '/' ? 'index.html' : name))
      res.writeHead(200, {'Content-Type': name.endsWith('.js') ? 'application/javascript' : 'text/html',
                          'Cache-Control': 'no-store'}).end(bytes)
    } catch { res.writeHead(404).end() }
  })
  await new Promise(r => server.listen(0, '127.0.0.1', r))
  const base = 'http://127.0.0.1:' + server.address().port
  const hash = '#' + book + '-' + chapter
  const dir = mkdtempSync(join(tmpdir(), 'fb-'))
  const child = spawn(chrome, ['--headless=new','--no-first-run','--remote-debugging-port=0',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--user-data-dir=' + dir,'about:blank'], {stdio:'ignore'})
  let ws
  try {
    const portFile = join(dir, 'DevToolsActivePort')
    await until(() => existsSync(portFile) && readFileSync(portFile,'utf8').trim(), 'Chrome port')
    const port = readFileSync(portFile,'utf8').split('\n')[0].trim()
    const tab = (await (await fetch('http://127.0.0.1:' + port + '/json')).json()).find(t => t.type === 'page')
    ws = new WebSocket(tab.webSocketDebuggerUrl)
    await new Promise((resolve,reject) => { ws.onopen = resolve; ws.onerror = reject })
    let id = 0
    const pending = new Map()
    ws.onmessage = event => {
      const data = JSON.parse(event.data)
      if (pending.has(data.id)) pending.get(data.id)(data)
    }
    const cmd = (method, params = {}) => new Promise((resolve,reject) => {
      const key = ++id
      const timer = setTimeout(() => reject(Error('no reply in 30 s to ' + method + ' ' +
        String(params.expression || params.url || '').slice(0,80) + ' at ' + (Date.now()-began)/1000 + ' s, ' + step)), 30000)
      pending.set(key, data => {
        clearTimeout(timer)
        pending.delete(key)
        if (data.error) reject(Error(data.error.message))
        else resolve(data.result)
      })
      ws.send(JSON.stringify({id:key, method, params}))
    })
    const ev = async expression => {
      const r = await cmd('Runtime.evaluate', {expression, awaitPromise:true, returnByValue:true})
      if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text)
      return r.result.value
    }
    const shown = () => ev(`location.hash === '${hash}' && !!document.querySelector('#ch-${book}-${chapter} .verse')?.offsetHeight`)
    const controlled = () => ev("!!navigator.serviceWorker?.controller")
    const visitHash = async () => {
      await cmd('Page.navigate',{url:base + '/' + hash})
      await until(() => ev(`location.origin === '${base}' && document.readyState === 'complete'`), 'reader page')
    }
    await cmd('Network.enable')
    await visitHash()
    await until(() => requests > 0, 'direct book request')
    if (bookFirst) {
      await until(shown, 'book before activation')
      assert.equal(await controlled(), false)
    } else {
      await until(controlled, 'activation before book')
      assert.equal(await shown(), false)
    }
    release()
    await until(controlled, 'worker control')
    await until(shown, 'online chapter')
    await until(() => ev(`caches.match('${path}', {cacheName:'bomreader-${stamp}'}).then(Boolean)`), 'first book in current store')
    const digest = await ev(`(async () => {
      const r = await caches.match('${path}', {cacheName:'bomreader-${stamp}'})
      const d = await crypto.subtle.digest('SHA-256', await r.arrayBuffer())
      return [...new Uint8Array(d)].map(b => b.toString(16).padStart(2,'0')).join('')
    })()`)
    assert.equal(digest, expected)
    assert.equal(requests, 1, 'first book downloaded again')
    offline = true
    await cmd('Network.clearBrowserCache')
    await cmd('Page.navigate',{url:'about:blank'})
    await until(() => ev("location.href==='about:blank' && document.readyState==='complete'"), 'leaving online copy')
    await visitHash()
    await until(shown, 'offline chapter after first visit')
    console.log('ok', hash, bookFirst ? 'book before control' : 'control before book', 'one download, exact bytes, offline reopen')
  } finally {
    release()
    ws?.close()
    child.kill()
    server.closeAllConnections()
    server.close()
    if (child.exitCode === null && !child.signalCode) await new Promise(r => child.once('exit',r))
    rmSync(dir, {recursive:true, force:true, maxRetries:10, retryDelay:150})
  }
}
try {
  await visit('alma', 5, true)
  await visit('2nephi', 12, false)
  console.log('all passed')
} catch (error) {
  console.log('STOPPED', step, error.message)
  process.exitCode = 1
}
