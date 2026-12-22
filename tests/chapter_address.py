"""Check that a chapter bookmark, the chapter indicator and the visible text agree."""

import argparse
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

async function check(suffix) {
  const expected = suffix.slice(suffix.indexOf('#'));
  const [, book, chapter, verse = '1'] = expected.split(/[#-]/);
  await send('Page.navigate', { url: 'about:blank' });
  await send('Page.navigate', { url: ORIGIN + '/' + suffix });
  const measure = `(() => {
    const label = [...document.querySelectorAll('#book-${book} .verse-num')]
      .find(el => el.textContent.trim() === '${chapter}:${verse}');
    if (!label || document.readyState !== 'complete') return null;
    const rect = label.closest('.verse').getBoundingClientRect();
    if (!rect.height) return null;
    return { width: innerWidth, hash: location.hash,
      chapter: document.getElementById('topbar-chap').textContent.trim(),
      top: Math.round(rect.top) };
  })()`;
  // The heading can rest a fraction of a pixel below the toolbar. Check the
  // resulting address even if the requested text is in exactly the right place.
  const deadline = Date.now() + 15000;
  let started, previous, stableSince;
  while (Date.now() < deadline) {
    await sleep(100);
    const state = await evaluate(measure);
    if (!state) continue;
    if (state.width !== width) throw new Error('Unexpected viewport width');
    const now = Date.now();
    if (!started) started = now;
    const key = JSON.stringify(state);
    if (key !== previous) stableSince = now;
    previous = key;
    if (now - started < 3500 || now - stableSince < 800) continue;
    const ok = state.hash === expected && state.chapter === chapter &&
               state.top >= 52 && state.top < 160;
    console.log(ok ? 'PASS' : 'FAIL', suffix, state);
    return ok;
  }
  throw new Error('No settled verse for ' + suffix);
}

async function run() {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  ({ sessionId } = await send('Target.attachToTarget', { targetId, flatten: true }));
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {
    width, height: width === 420 ? 860 : 600, mobile: width === 420, deviceScaleFactor: 1
  });
  let wrong = 0;
  for (const url of ['#alma-31', '?_=2#alma-31', '#alma-32-21']) {
    if (!await check(url)) wrong++;
  }
  console.log(width, 'px:', wrong, 'wrong out of 3');
  process.exitCode = wrong ? 3 : 0;
}

// A failed launch or a lost debugging pipe must never look like a pass.
process.exitCode = 2;
const timeout = setTimeout(() => {
  console.error('Chrome did not finish');
  process.exitCode = 2;
  chrome.kill();
}, 60000);
chrome.once('exit', () => clearTimeout(timeout));
run().catch(error => console.error(error.message)).finally(() => send('Browser.close'));
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="directory containing the built reader")
    parser.add_argument("width", nargs="?", choices=("764", "420"), help="default: both")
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

    handler = functools.partial(QuietHandler, directory=str(root))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        origin = f"http://127.0.0.1:{server.server_port}"
        threading.Thread(target=server.serve_forever, daemon=True).start()
        status = 0
        try:
            for width in ([args.width] if args.width else ["764", "420"]):
                with tempfile.TemporaryDirectory() as profile:
                    env = dict(os.environ, CHROME=chrome, ORIGIN=origin, WIDTH=width, PROFILE=profile)
                    run = subprocess.run(["node", "-e", BROWSER], env=env)
                    if run.returncode not in (0, 3):
                        return 2
                    if run.returncode == 3:
                        status = 1
        finally:
            server.shutdown()
    return status


if __name__ == "__main__":
    raise SystemExit(main())
