// Service worker of bomreader.com: what a reader has opened stays readable offline. make_reader.py writes it out with the
// release's stamp, so every release has a store of its own.
// Rules (w405, 2026-12-22): a saved book is never lost in an update; only the stores of releases written down as earlier
// are ever deleted, and only once everything in them has been brought over; a store is opened only to write to this
// release's own (looking into one with caches.open would make it again after it was deleted); every download has a limit.
const VERSION = '306f5dad17', STORE = 'bomreader-' + VERSION;
const SHELL = ['./', './index.html'];
const BOOKS = ['1nephi', '2nephi', 'jacob', 'enos', 'jarom', 'omni', 'words-of-mormon', 'mosiah', 'alma', 'helaman',
  '3nephi', '4nephi', 'mormon', 'ether', 'moroni'];
const bookUrl = id => `./text/${id}.html?v=${VERSION}`;
const searchUrls = ['search', 'stem'].map(n => `./data/${n}_index.json?v=${VERSION}`);
// the sha256 of each of those files: nothing is kept under this release's address unless it is this release's file
const SHA256 = {"1nephi.html": "2db5ae19ff441889abfdac94923e78f21c8069dac5946d2f42d9baa40b8b4b2b", "2nephi.html": "e0735303bbfbd113299b0e721b68e5e523e1a4786307936895ade30c03eec657", "jacob.html": "444294aeb6fc88b8dcc2498e9f7bcbeea7e2e187dcd07ef65fa754e0ad6b249e", "enos.html": "41945a58f126bd70b94825acc780cd7a1c5f3b7b01aa4797a56a04605428baf2", "jarom.html": "1d861c45b70e5c402f5afb3e8b0ca9b9c1c6cf7a45822ff8e67948f9a0cbcabf", "omni.html": "8db9b3ff844c039e342c2e4ea16c865aa53165706a4f593be88b3fee67fa3f15", "words-of-mormon.html": "d2d9e1fa6b236ddc199ad9d56502d48cd51fc32462de901d19059ac9850ec167", "mosiah.html": "c1e125e8db4c7639e17b7f66c323f85741d09165686e0c772335cb38617e33cd", "alma.html": "3cbadd1abd0d6486c89805803bb5889438b3975a5b242f88a77916ac5b4b84df", "helaman.html": "461b1d97950d9e07961db2a711849da325bbf173eb858041c1ea3cff0c4c6926", "3nephi.html": "40e897235894cc27c8684561b874e858b66f946433a164f6d176ae8b116d236c", "4nephi.html": "43479df50d9cbfe916d68dbeab5d19d5d70af9c732cebed2a617f78fc77040ce", "mormon.html": "34f6fffa5fe07b15b908cd4d2da93d4617228dc91e9d6b2fdbc42be767ad3c6b", "ether.html": "44aaaa33526c0fed30fab6688a578f18b42c894bc6a653243bfd72782e7cc43a", "moroni.html": "70daa43e05ed2b2d3da9e6ebcc2f10f447d4462eb059e97d7280a5fb2b0a715c", "search_index.json": "aeb783bd969f1520a70d75629f9db8ba4f75f531921284fb3fcaa31f125dfe0a", "stem_index.json": "450cecf6a98e3c95005f7d5079c58d7307d56320cade6537dd27888ece4b8f7b"};
// the sha256 of this release's page with its two stamps written as RELEASE: a page cut short is never kept
const PAGE_SHA256 = '1c0a65ad365ad04a4e9cdd51fdf133b07c81a173e41418b678e8c04a2d1e02ca';
// The releases before this one, from editions/earlier-releases.json: the 1830 reader's stamps, newest first, and the
// edition before it, whose stores were named bomreader-v1 to bomreader-v<last> and kept its books under books/.
const EARLIER = {"lastOld": 584, "stamps": ["c54ae006d3", "2a0054563f", "f42d87ebde", "2b934567ab", "070d38b01a", "71aaef9fda", "3439221428", "973bf4a45e", "eab7cbf164", "d1f08000c9", "86343b22f9", "cc33690a41", "a6a4d0fb94", "9f311b0929", "681beb8b1b", "57ea95a2c5", "2e1863efb5", "687294bb6d", "96b1a14803", "3b3bb55646", "46cadb47ca", "ac2dbb63ec", "86d431f941", "c084b5de24", "9bfc2a29d8", "1005245193", "1d0e7093ad", "9fe2048eb6", "c01d786d22", "ef4b0c0b21", "8df87fb22d", "aeb85075fb", "b17469a3b8", "4e3d7f1675", "2ddf7194f8", "f3de254512", "8cc6cf1293", "8d6226cfe7", "5f37aefb02", "a526bb0d82", "1fbd7bfc01", "0cbdfb3b51", "eee1d8222e", "d4d80b598d", "1b7ebb85b9", "3e36a7e0ed", "e973d3413f", "79753fff46", "c3fb14d230", "695724ffb8", "68c61adf16", "e2dbb2ce40", "8b2d407130", "2232385f2e", "1e07e13c0f", "b47a965ee8", "8fe1bb05dc", "eaa0cc991b", "f9d9448585", "b9d0f9b09a", "9607f4df32", "b26cf08dd6", "51b4dbee80", "ab2b0aa6f6", "b5cc9f6284", "dc0cbd7693", "3525fdc93a", "dab2973025", "0d81ceba3e", "89c326a1d7", "8514a019c6", "18ad8bdcc6", "5d67a35d1e", "f730715d2a", "1056987d30", "798d7d9fc1", "0aab9947c1", "c47b43eaa6", "655d742b76", "d9fa72c9e0", "abbe80c554", "070a361abd"]};
// a download that sends nothing for this long, or is not finished in the second, is given up
const STALL = 20000, WHOLE = 300000;
// The front page, when a good one is saved: the network gets this long to begin answering before the saved page is shown.
// Chosen as about twice what a slow mobile connection (3G) takes to begin answering a page; the reader then waits 5 s at most
// on a dead connection instead of 20, and on a slow one may see the saved page of this release, which is what its books
// belong to. The browser looks for a new worker on its own, so this never holds an update back.
const FIRST = 5000;
// The stamp a page names as its own. Every page also lists the earlier stamps (EARLIER), so the next release's page holds
// this one's too: a page is judged by the stamp it names, never by searching it for ours (CodAM, point 23).
const NAMED = /var THIS_RELEASE = '([0-9a-f]{10})'/;
// A whole page of the release it names: that stamp stands exactly twice, in its two places, both containers are there and
// the closing tag ends it. A host's error page sent as 200, a page cut short or one with a stray mark is none of these.
// editions/reader_release.py makes every release meet this.
const whole = (text, stamp) => text.split(stamp).length === 3 && text.includes(`var THIS_RELEASE = '${stamp}'`) &&
  text.includes(`'?v=${stamp}'`) && text.includes('id="scripture-content"') && text.includes('id="book-content-container"') &&
  /<\/html>\s*$/i.test(text);
// past the browser's own cache, which may still hold the last release for some minutes
const fresh = url => new Request(url, { cache: 'reload' });

// how an earlier release kept a book and the search file, or null if the store is not an earlier release's
function layout(name) {
  const stamp = name.slice('bomreader-'.length);
  if (EARLIER.stamps.includes(stamp)) return {
    book: id => `./text/${id}.html?v=${stamp}`, search: `./data/search_index.json?v=${stamp}`, rank: EARLIER.stamps.indexOf(stamp) };
  const v = /^v(\d+)$/.exec(stamp);
  if (v && +v[1] >= 1 && +v[1] <= EARLIER.lastOld) return {
    book: id => `./books/${id}.html`, search: './data/search_index.json', rank: EARLIER.stamps.length + EARLIER.lastOld - +v[1], old: true };
  return null;
}
// the earlier releases' stores this browser has, newest first; their names are read, nothing is opened
async function earlierStores() {
  return (await caches.keys()).filter(n => n.startsWith('bomreader-') && layout(n)).sort((a, b) => layout(a).rank - layout(b).rank);
}
const kept = url => caches.match(url, { cacheName: STORE });

async function digest(bytes) {
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(b => b.toString(16).padStart(2, '0')).join('');
}

async function right(url, response) {
  if (!response.ok) return false;
  const address = new URL(url, self.registration.scope);
  if (address.searchParams.has('v')) {
    if (address.searchParams.get('v') !== VERSION) return false;
    return SHA256[address.pathname.split('/').pop()] === await digest(await response.clone().arrayBuffer());
  }
  // the page is kept only whole and only of this release: a newer page beside this release's books could not open them offline
  if (SHELL.some(s => new URL(s, self.registration.scope).pathname === address.pathname)) {
    const text = await response.clone().text();
    // the stamp must stand exactly twice: a page in which one of them already reads RELEASE would give the same hash
    return whole(text, VERSION) && await digest(new TextEncoder().encode(text.split(VERSION).join('RELEASE'))) === PAGE_SHA256;
  }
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

// A file read whole, or an error: the limit runs until the last byte, so an answer that starts and then stops is given up too.
async function readWhole(request, first = STALL) {
  const stop = new AbortController();
  let quiet = setTimeout(() => stop.abort(), first);
  const wait = () => { clearTimeout(quiet); quiet = setTimeout(() => stop.abort(), STALL); };
  const whole = setTimeout(() => stop.abort(), WHOLE);
  try {
    const response = await fetch(request, { signal: stop.signal });
    wait();
    if (response.type === 'opaqueredirect') return response;
    const parts = [];
    if (response.body) {
      const reader = response.body.getReader();
      for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); wait(); }
    }
    return new Response(new Blob(parts), { status: response.status, statusText: response.statusText, headers: response.headers });
  } finally { clearTimeout(quiet); clearTimeout(whole); }
}
const download = url => readWhole(fresh(url));

async function save(url) {
  for (let tries = 0; tries < 2; tries++) {
    try {
      if (await kept(url) || await store(new Request(url), await download(url))) return true;
    } catch (error) { /* no answer, or given up: tried again */ }
  }
  return false;
}

// This release's address of each book and search file that an earlier store holds
async function savedEarlier(name) {
  const at = layout(name), want = [];
  for (const id of BOOKS) if (await caches.match(at.book(id), { cacheName: name })) want.push(bookUrl(id));
  if (await caches.match(at.search, { cacheName: name })) want.push(...searchUrls);
  return want;
}

// Bring over what the earlier stores hold, then delete each one whose every book is here. A store that cannot be emptied
// stays, readable offline as the earlier edition, and is tried again at the next visit with a connection. Books an old
// worker saves after this (a Download All still running) make its store again, and the next visit brings them over.
let moving = null;
function keepEarlier() {
  if (!moving) moving = (async () => {
    let all = true;
    for (const name of await earlierStores()) {
      const done = new Set();
      let emptied = false;
      for (let round = 0; round < 3 && !emptied; round++) {
        const want = (await savedEarlier(name)).filter(url => !done.has(url));
        // Listed again right before the delete: nothing new since the last round. Between this listing and the delete there
        // is still an instant in which an old worker's write could be lost: the browser cannot do both in one step. CodBM
        // found that ordinary requests of the old worker cannot write then (2026-12-22); a Download All still running can,
        // in principle, in that instant only.
        if (!want.length) emptied = true;
        else if ((await Promise.all(want.map(save))).includes(false)) break;
        else want.forEach(url => done.add(url));
      }
      // The edition before 1830 (v584) saves outside waitUntil and can still be writing after this worker has taken over, so
      // its store goes only once this release holds every book and both search files (CodAM, point 28); until then it
      // stays, readable offline as the earlier edition, and its books are brought over at each visit with a connection.
      if (emptied && layout(name).old && !(await Promise.all(BOOKS.map(bookUrl).concat(searchUrls).map(kept))).every(Boolean)) emptied = false;
      if (emptied) await caches.delete(name); else all = false;
    }
    return all;
  })().finally(() => { moving = null; });
  return moving;
}

self.addEventListener('install', event => event.waitUntil((async () => {
  // What this release's store already holds is kept if it passes its check (a release installed again keeps the reader's
  // books); an entry that does not, left by a try that broke off, is deleted, as Chrome will not write over it.
  if (await caches.has(STORE)) {
    const own = await caches.open(STORE);
    for (const request of await own.keys()) {
      const response = await own.match(request);
      if (!response || !await right(request.url, response)) await own.delete(request);
    }
  }
  // The page and every book the reader had saved must be here in this release. If one is not, this worker is not installed:
  // the store before it stays, and the browser tries again at the next visit.
  const want = new Set(SHELL);
  for (const name of await earlierStores()) for (const url of await savedEarlier(name)) want.add(url);
  const results = await Promise.all([...want].map(save));
  if (results.includes(false)) throw new Error('not complete');
  self.skipWaiting();
})()));

self.addEventListener('activate', event => event.waitUntil((async () => {
  // listed again: a book saved while this worker was installing is brought over before its store goes. The page waits while
  // a worker activates, so this waits a short while only; a move not finished by then goes on, or is finished at a later visit.
  await Promise.race([keepEarlier(), new Promise(done => setTimeout(done, 15000))]);
  await self.clients.claim();
  for (const client of await self.clients.matchAll({ type: 'window' })) client.postMessage({ type: 'SW_UPDATED', version: VERSION });
})()));

self.addEventListener('fetch', event => {
  const request = event.request, url = new URL(request.url);
  const font = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (request.method !== 'GET' || (url.origin !== self.location.origin && !font)) return;
  // the Analysis concordance (F175) is left to the browser and never kept: its 2.4 MB of book scripts stay out of this store;
  // its address without the last slash too, which the site answers by sending on to the page (CodBM); and its address
  // until F201, which now sends the reader on to the new one
  for (const at of ['analysis/search', '1830/search']) {
    const search = new URL(at, self.registration.scope).pathname;
    if (url.pathname === search || url.pathname.startsWith(search + '/')) return;
  }
  const page = /(\/|\.html|\.js)$/.test(url.pathname) && !url.searchParams.has('v');
  const shell = SHELL.some(s => new URL(s, self.registration.scope).pathname === url.pathname);
  // each visit with a connection finishes a move that could not be finished before
  if (request.mode === 'navigate') event.waitUntil(earlierStores().then(names => names.length && keepEarlier()).catch(() => {}));
  event.respondWith((async () => {
    const keep = async response => { await store(request, response); return response; };
    if (!page) return (await kept(request)) || keep(await fetch(request));    // a stamped address never changes
    if (shell) {
      // The front page: one that comes back as an error, cut short or stalled is not shown when a good one is saved. A whole
      // page of a newer release fails this release's check, and is shown all the same: that is how the update arrives.
      const saved = (await kept(request)) || (await kept('./'));
      let response = null;
      try { response = await readWhole(request, saved ? FIRST : STALL); } catch (error) { /* no answer, or given up */ }
      if (response && response.type === 'opaqueredirect') return response;
      if (response && response.ok) {
        const text = await response.clone().text(), named = NAMED.exec(text), its = named && named[1];
        if (its === VERSION) { if (await right(request.url, response)) return keep(response); }
        // a whole page of a newer release: shown, not kept. A page of an earlier release (an old copy in a cache between
        // here and the site) is not newer, and the saved page is shown instead.
        else if (its && !EARLIER.stamps.includes(its) && whole(text, its)) return response;
      }
      return saved || response || Response.error();
    }
    try {
      return await keep(await fetch(request));
    } catch (error) {
      const home = new URL('./', self.registration.scope).pathname;
      return (await kept(request)) || (url.pathname === home && await kept('./')) || Response.error();
    }
  })());
});

self.addEventListener('message', event => {
  const port = event.ports[0], type = event.data && event.data.type;
  const say = data => { if (port) port.postMessage(data); };
  // A direct visit can fetch its first book before clients.claim(). Only this worker
  // writes its own store. Recheck the transferred bytes just like a network response.
  if (type === 'CACHE_FIRST_BOOK') {
    const { version, book, bytes } = event.data;
    if (version !== VERSION || !BOOKS.includes(book) || !(bytes instanceof ArrayBuffer)) return;
    const request = new Request(new URL(bookUrl(book), self.registration.scope));
    event.waitUntil(store(request, new Response(bytes, { headers: { 'Content-Type': 'text/html; charset=utf-8' } })));
    return;
  }
  if (type === 'CACHE_ALL_BOOKS') event.waitUntil((async () => {
    let done = 0, cached = 0;
    for (const url of BOOKS.map(bookUrl)) {
      if (await save(url)) cached++;
      say({ type: 'PROGRESS', done: ++done, total: BOOKS.length });
    }
    const search = (await Promise.all(searchUrls.map(save))).every(Boolean);    // said apart from the books
    say({ type: 'COMPLETE', cached, total: BOOKS.length, search, version: VERSION });
  })());
  if (type === 'CHECK_CACHE') event.waitUntil((async () => {
    const have = await Promise.all(BOOKS.map(id => kept(bookUrl(id))));
    const search = (await Promise.all(searchUrls.map(kept))).every(Boolean);
    say({ type: 'CACHE_STATUS', cached: have.filter(Boolean).length, total: BOOKS.length, search, version: VERSION });
  })());
});
