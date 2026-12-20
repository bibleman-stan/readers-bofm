// Service worker of bomreader.com: what a reader has opened stays readable offline. make_reader.py writes it out with the
// release's stamp, so every release has a store of its own and the old one is deleted.
const VERSION = 'STAMP', STORE = 'bomreader-' + VERSION;
const SHELL = ['./', './index.html'];
const BOOKS = ['1nephi', '2nephi', 'jacob', 'enos', 'jarom', 'omni', 'words-of-mormon', 'mosiah', 'alma', 'helaman',
  '3nephi', '4nephi', 'mormon', 'ether', 'moroni'];
const bookUrl = id => `./text/${id}.html?v=${VERSION}`;
const searchUrls = ['search', 'stem'].map(n => `./data/${n}_index.json?v=${VERSION}`);
// the sha256 of each of those files: nothing is kept under this release's address unless it is this release's file
const SHA256 = HASHES;
// past the browser's own cache, which may still hold the last release for some minutes
const fresh = url => new Request(url, { cache: 'reload' });

async function right(url, response) {
  if (!response.ok) return false;
  const address = new URL(url, self.registration.scope);
  if (address.searchParams.has('v')) {
    if (address.searchParams.get('v') !== VERSION) return false;
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', await response.clone().arrayBuffer()));
    return SHA256[address.pathname.split('/').pop()] === [...digest].map(b => b.toString(16).padStart(2, '0')).join('');
  }
  // a newer page is not put beside this release's books: offline it could not open them
  if (SHELL.some(s => new URL(s, self.registration.scope).pathname === address.pathname))
    return (await response.clone().text()).includes(VERSION);
  return true;
}

// whether it is kept now; without room, or with a wrong file, the reader still gets the response
async function store(request, response) {
  try {
    if (!await right(request.url, response)) return false;
    await (await caches.open(STORE)).put(request, response.clone());
    return true;
  } catch (error) { return false; }
}

async function save(url) {
  for (let tries = 0; tries < 2; tries++) {
    try {
      if (await (await caches.open(STORE)).match(url) || await store(new Request(url), await fetch(fresh(url)))) return true;
    } catch (error) { /* no answer: tried again */ }
  }
  return false;
}

// What this reader had kept of the release before, by book: the new edition of the same books is fetched before the old
// store goes, so a reader who saved them all for offline use still has them all.
async function keptBefore() {
  const books = new Set();
  let search = false;
  for (const name of await caches.keys()) {
    if (name === STORE || !name.startsWith('bomreader-')) continue;
    for (const request of await (await caches.open(name)).keys()) {
      const path = new URL(request.url).pathname;
      const m = path.match(/\/(?:books|text)\/([a-z0-9-]+)\.html$/);
      if (m && BOOKS.includes(m[1])) books.add(m[1]);
      if (path.endsWith('/data/search_index.json')) search = true;
    }
  }
  return [...books].map(bookUrl).concat(search ? searchUrls : []);
}

self.addEventListener('install', event => event.waitUntil((async () => {
  // an earlier try that broke off may have left entries that Chrome will not write over ("Entry already exists")
  await caches.delete(STORE);
  // The page and every book the reader had saved must be here in this release. If one is not, this worker is not installed:
  // the store before it stays, and the browser tries again at the next visit.
  const results = await Promise.all(SHELL.concat(await keptBefore()).map(save));
  if (results.includes(false)) throw new Error('not complete');
  self.skipWaiting();
})()));

self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const name of await caches.keys()) if (name !== STORE && name.startsWith('bomreader-')) await caches.delete(name);
  await self.clients.claim();
  for (const client of await self.clients.matchAll({ type: 'window' })) client.postMessage({ type: 'SW_UPDATED', version: VERSION });
})()));

self.addEventListener('fetch', event => {
  const request = event.request, url = new URL(request.url);
  const font = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (request.method !== 'GET' || (url.origin !== self.location.origin && !font)) return;
  const page = /(\/|\.html|\.js)$/.test(url.pathname) && !url.searchParams.has('v');
  event.respondWith((async () => {
    const kept = await caches.open(STORE);
    const keep = async response => { await store(request, response); return response; };
    if (!page) return (await kept.match(request)) || keep(await fetch(request));    // a stamped address never changes
    try {
      return await keep(await fetch(request));
    } catch (error) {
      const home = new URL('./', self.registration.scope).pathname;
      return (await kept.match(request)) || (url.pathname === home && await kept.match('./')) || Response.error();
    }
  })());
});

self.addEventListener('message', event => {
  const port = event.ports[0], type = event.data && event.data.type;
  const say = data => { if (port) port.postMessage(data); };
  if (type === 'CACHE_ALL_BOOKS') event.waitUntil((async () => {
    let done = 0, cached = 0;
    for (const url of BOOKS.map(bookUrl)) {
      if (await save(url)) cached++;
      say({ type: 'PROGRESS', done: ++done, total: BOOKS.length });
    }
    const search = (await Promise.all(searchUrls.map(save))).every(Boolean);    // said apart from the books
    say({ type: 'COMPLETE', cached, total: BOOKS.length, search });
  })());
  if (type === 'CHECK_CACHE') event.waitUntil((async () => {
    const kept = await caches.open(STORE);
    const have = await Promise.all(BOOKS.map(id => kept.match(bookUrl(id))));
    const search = (await Promise.all(searchUrls.map(url => kept.match(url)))).every(Boolean);
    say({ type: 'CACHE_STATUS', cached: have.filter(Boolean).length, total: BOOKS.length, search });
  })());
});
