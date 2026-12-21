// Service worker of bomreader.com: what a reader has opened stays readable offline. make_reader.py writes it out with the
// release's stamp, so every release has a store of its own and the old one is deleted.
const VERSION = 'f730715d2a', STORE = 'bomreader-' + VERSION;
const SHELL = ['./', './index.html'];
const BOOKS = ['1nephi', '2nephi', 'jacob', 'enos', 'jarom', 'omni', 'words-of-mormon', 'mosiah', 'alma', 'helaman',
  '3nephi', '4nephi', 'mormon', 'ether', 'moroni'];
const bookUrl = id => `./text/${id}.html?v=${VERSION}`;
const searchUrls = ['search', 'stem'].map(n => `./data/${n}_index.json?v=${VERSION}`);
// the sha256 of each of those files: nothing is kept under this release's address unless it is this release's file
const SHA256 = {"1nephi.html": "10930a60703d20da544387fce6b9cbf81100dc99b4e40370deaa8173ff6349c0", "2nephi.html": "db1765223367c34d2bd748a3918812c82e682d61720fa5e0337a48d4d7f1f368", "jacob.html": "97ff73f4e733ec5af9237520e5419ea62e1536b68636f9858f5f98b473ae6e37", "enos.html": "fdc31d9fee560a860032dd05291ee9144a72a63a9d45c2cceb087b4d091240cb", "jarom.html": "5faeb87f944b126c739f050c513f6a6f1c92a5e3d2a314f076cd74b65f22803c", "omni.html": "456cb4acfdb911a3de18fde462dd81d4aff75e74682f4d2ab2c91c71406d71c2", "words-of-mormon.html": "ec0126855e1e5026cd1d46c91a66d4f9ff79a533206553d0aec87dfbf177aa90", "mosiah.html": "b934e1ba16d590b0f9dc8d2e0246f35c702cee6cc7ba64c0eb789d29fc9fc911", "alma.html": "45b998990732da7182139f9311325ef01a4eeec0a98e692a0558ebec87220714", "helaman.html": "21ad779c52bddb395edc40985590c5ca6649f44657bd3956ef264c2df05bee10", "3nephi.html": "e30405930ac6f816a33fdec875354c98aad1c1bf7adf46bf4b0e9700849440c8", "4nephi.html": "621b25d73246c8ba5654c0dbffcc56dcf6e6f61645ecba2c18a6b3dc72309717", "mormon.html": "6430505d947abc8d0d03aa3439f49866cc471256e12a13886c78fd60a1dd213f", "ether.html": "03d6138ab247385abe9796f12dc917b293c1af45239b4ff07e5041ad4cf1396b", "moroni.html": "d91caf9fcfc7b725a816b1b70bae2f9726e08f0483907241c71c14d97dfa0d3d", "search_index.json": "c3a9af4b03c6dea65c346eca715a0c07a5f2460fead306a7022fedb944115ad4", "stem_index.json": "11459ee90c34b8a69d8c0b2ce4d61730f4057cd9087d72d529851543df25b3a9"};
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
