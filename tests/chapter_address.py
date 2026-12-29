"""Check that a chapter bookmark, the chapter indicator and the visible text agree."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import functools
import http.server
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading


# Chrome's debugging pipe uses descriptors 3 and 4 and NUL-delimited JSON.
# Use Node's built-in child_process so no debugging port or browser driver is needed.
BROWSER = r"""
const { spawn } = require('node:child_process');
const { setTimeout: sleep } = require('node:timers/promises');
const { CHROME, PROFILE, ORIGIN, WIDTH } = process.env;
const width = Number(WIDTH);
const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-background-networking', '--disable-sync', '--remote-debugging-pipe',
  '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
  '--user-data-dir=' + PROFILE, 'about:blank'
], { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], windowsHide: true });

let pageErrors = 0;
let id = 0, sessionId, buffer = '';
const pending = new Map();
function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    pending.set(++id, { resolve, reject });
    chrome.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + '\0');
  });
}
chrome.stdio[4].setEncoding('utf8').on('data', chunk => {
  const messages = (buffer + chunk).split('\0');
  buffer = messages.pop();
  for (const message of messages) {
    const reply = JSON.parse(message);
    if (reply.method === 'Runtime.exceptionThrown') pageErrors++;
    const job = pending.get(reply.id);
    if (!job) continue;
    pending.delete(reply.id);
    if (reply.error) job.reject(new Error(reply.error.message));
    else job.resolve(reply.result);
  }
});

async function evaluate(expression) {
  const reply = await send('Runtime.evaluate', { expression, returnByValue: true });
  if (reply.exceptionDetails) throw new Error(reply.exceptionDetails.text);
  return reply.result.value;
}

const shard = Number(process.env.SHARD);
const jobs = Number(process.env.JOBS);
const origin = ORIGIN + '/';
const measurement = `(() => {
  // A bad tracked hash can consume a history entry. Back may then land
  // on the blank page that preceded the direct open.
  if (location.href === 'about:blank') return {blank:true, width:innerWidth};
  if (document.readyState !== 'complete' || !window.bookMeta ||
      !document.querySelector('.chapter-content') || window._pendingVerseScroll) return null;
  const visible = [...document.querySelectorAll('.chapter-content')].find(el => {
    const r = el.getBoundingClientRect();
    const line = (window.barsEnd ? barsEnd() : 52) + 4;    // just below the fixed bars (F110)
    return r.height && r.top <= line && r.bottom > line;
  });
  return {hash: location.hash, book: document.getElementById('topbar-book').textContent,
    chapter: document.getElementById('topbar-chap').textContent,
    shown: visible?.id, scroll: Math.round(scrollY), width: innerWidth};
})()`;

let stage = "direct";
async function settled() {
  let previous, same = 0;
  const deadline = Date.now() + 30000;
  while (Date.now() < deadline) {
    await sleep(50);
    // A reload can invalidate the execution context while the probe is in flight.
    let state;
    try {
      state = await evaluate(measurement);
    } catch (error) {
      if (!/context.*(destroyed|not found)|Cannot find context|Inspected target navigated or closed/i.test(error.message)) throw error;
    }
    const key = JSON.stringify(state);
    same = state && key === previous ? same + 1 : 0;
    previous = key;
    if (same >= 12 && (!state.blank || stage === 'back' || stage === 'forward')) {
      if (state.blank) return state;
      if (state.width !== width) throw Error('Unexpected viewport');
      return state;
    }
  }
  const info = await evaluate("[document.readyState,!!window.bookMeta,!!window._pendingVerseScroll,document.querySelectorAll('.chapter-content').length]");
  throw Error('Shard ' + shard + ' no settled chapter at ' + stage + ' status ' + info);
}

async function open(suffix) {
  stage = 'direct';
  await send('Page.navigate', {url: 'about:blank'});
  await send('Page.navigate', {url: origin + suffix});
  return settled();
}

async function run() {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  ({ sessionId } = await send('Target.attachToTarget', { targetId, flatten: true }));
  await send('Page.enable');
  await send('Runtime.enable');
  const viewport = height => send('Emulation.setDeviceMetricsOverride',
    {width, height, mobile: width === 420, deviceScaleFactor: 1});
  await viewport(860);
  const keys = JSON.parse(process.env.CHAPTERS);
  // the neighbour comes from the whole order, so a subset can start with a book of one chapter (F170)
  const all = JSON.parse(process.env.ALL), at = k => all.findIndex(a => a[0] === k[0] && a[1] === k[1]);
  const link = ([book, chapter]) => '#' + book + '-' + chapter;
  const wrong = {};
  let names, total = 0, extra = 0;
  function check(how, [book, chapter], state, hash = link([book, chapter])) {
    const chapterId = book + '-' + chapter;
    if (!names[book]) throw Error('Missing book name');
    if (state.hash !== hash || state.shown !== 'ch-' + chapterId ||
        state.book !== names[book] || state.chapter !== String(chapter)) {
      wrong[how] = (wrong[how] || 0) + 1;
    }
    total++;
  }
  for (let i = shard; i < keys.length; i += jobs) {
    const here = keys[i];
    const j = at(here);
    const next = all[j+1]?.[0] === here[0] ? all[j+1] : all[j-1];
    if (j < 0 || !next) throw Error('Shard ' + shard + ' no neighbour for ' + here);
    stage = "open";
    const first = await open(link(here));
    if (!names) names = await evaluate(
      'Object.fromEntries(Object.entries(bookMeta).map(([id,b])=>[id,b.abbr || b.name]))');
    check('open', here, first);
    stage = 'reload';
    await send('Page.reload');
    check('reload', here, await settled());
    stage = 'hash';
    await evaluate('setTimeout(() => location.hash=' + JSON.stringify(link(next)) + ', 0)');
    check('hashchange', next, await settled());
    stage = 'back';
    await evaluate('setTimeout(() => history.back(), 0)');
    check('back', here, await settled());
    stage = 'forward';
    await evaluate('setTimeout(() => history.forward(), 0)');
    check('forward', next, await settled());
  }
  const count = total;
  const failed = Object.values(wrong).reduce((a,b) => a+b, 0);
  if (!shard) {
    await viewport(600);
    for (const [suffix, chapter, verse] of [['?_=2#alma-31',31,1], ['#alma-32-21',32,21]]) {
      const state = await open(suffix);
      check('extra', ['alma',chapter], state, suffix.slice(suffix.indexOf('#')));
      const top = await evaluate(`[...document.querySelectorAll('#book-alma .verse-num')]
        .find(x=>x.textContent.trim()==='${chapter}:${verse}').closest('.verse').getBoundingClientRect().top`);
      // Scroll offsets are whole pixels. Match the original bookmark test's rounding.
      if (!(Math.round(top) >= 52 && Math.round(top) < 160)) extra++;
    }
  }
  if (pageErrors) throw Error('Uncaught page errors: ' + pageErrors);
  console.log(JSON.stringify({count, failed, wrong, extra: extra + (wrong.extra || 0)}));
  process.exitCode = 0;
}

process.exitCode = 2;
const timeout = setTimeout(() => {
  console.error('Chrome did not finish');
  process.exitCode = 2;
  chrome.kill();
}, 1800000);
chrome.once('exit', () => clearTimeout(timeout));
run().catch(error => console.error('Shard', shard, stage, error.stack)).finally(() => send('Browser.close'));
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="directory containing the built reader")
    parser.add_argument("width", nargs="?", choices=("764", "420"), help="default: both")
    parser.add_argument("--jobs", type=int, choices=range(1, 17), default=8)
    parser.add_argument("--chapters", help="only these, as book-chapter with commas (the short run: tests/changed_chapters.py)")
    args = parser.parse_args()
    root = args.site.resolve()
    for name in ("index.html", "sw.js", "text/alma.html"):
        if not (root / name).is_file():
            parser.error(f"Missing {name} in reader directory")
    chrome = os.environ.get("CHROME") or shutil.which("chrome") or os.path.join(
        os.environ.get("ProgramFiles", ""), "Google", "Chrome", "Application", "chrome.exe"
    )
    if not Path(chrome).is_file() or not shutil.which("node"):
        parser.error("Install Node and Chrome or set CHROME to the browser executable")

    data = json.loads((root / "data/search_index.json").read_bytes())
    chapters = list(dict.fromkeys((data["bookIds"][v["b"]], int(v["c"])) for v in data["verses"]))
    every = list(chapters)
    if len(chapters) != 239 or len(set(b for b, _ in chapters)) != 15:
        parser.error("Expected 239 chapters across 15 books")
    if args.chapters is not None:
        wanted = {(b, int(c)) for b, c in (k.rsplit("-", 1) for k in args.chapters.split(",") if k)}
        unknown = wanted - set(chapters)
        if unknown:
            parser.error(f"Not chapters: {sorted(unknown)}")
        chapters = [k for k in chapters if k in wanted]
        if not chapters:
            print("Incomplete browser test: no chapter selected")
            return 2
        print(f"selected {len(chapters)} of 239 chapters: " + ",".join(f"{b}-{c}" for b, c in chapters), flush=True)
    args.jobs = min(args.jobs, len(chapters))

    def worker(shard):
        with tempfile.TemporaryDirectory() as profile:
            env = dict(os.environ, CHROME=chrome, ORIGIN=origin, WIDTH=width, PROFILE=profile,
                       SHARD=str(shard), JOBS=str(args.jobs), CHAPTERS=json.dumps(chapters),
                       ALL=json.dumps(every))
            run = subprocess.run(["node", "-e", BROWSER], env=env, stdout=subprocess.PIPE,
                                 text=True, check=True)
            return json.loads(run.stdout)

    http.server.ThreadingHTTPServer.request_queue_size = 128
    handler = functools.partial(QuietHandler, directory=str(root))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        origin = f"http://127.0.0.1:{server.server_port}"
        threading.Thread(target=server.serve_forever, daemon=True).start()
        status = 0
        try:
            for width in ([args.width] if args.width else ["764", "420"]):
                with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                    results = list(pool.map(worker, range(args.jobs)))
                count = sum(r["count"] for r in results)
                failed = sum(r["failed"] for r in results)
                extra = sum(r["extra"] for r in results)
                if count != 5 * len(chapters):
                    raise ValueError("Incomplete sweep")
                print(f"{width} px: {failed}/{count} wrong, extra failures {extra}", flush=True)
                if failed or extra:
                    status = 1
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print("Incomplete browser test:", type(error).__name__)
            return 2
        finally:
            server.shutdown()
    return status


if __name__ == "__main__":
    raise SystemExit(main())
