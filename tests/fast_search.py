"""Exercise a warmed reader search with input before and after the panel settles."""

import functools
import http.server
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

# Keep the built reader byte-for-byte intact. Only the clock order is controlled.
PAGE = b"""<!doctype html><title>Starting</title>
<iframe src="/#alma-31"></iframe>
<script>
const frame = document.querySelector('iframe');
frame.onload = async () => {
  const w = frame.contentWindow;
  const doc = w.document;
  const input = doc.getElementById('search-input');
  const results = doc.getElementById('search-results');
  const hit = () => !!results.querySelector('.search-result-ref');
  const type = () => {
    input.value = 'kinsfolks';
    input.dispatchEvent(new w.Event('input'));
  };
  const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
  try {
    w.openSearch();
    await sleep(400);
    type();
    for (let i = 0; !hit() && i < 60; i++) await sleep(100);
    if (!hit()) throw Error('Could not warm search');
    w.closeSearch();
    const schedule = w.setTimeout.bind(w);
    let losses = 0;
    for (const fast of [false, true]) {
      // Hold every timer the opening schedules (once a 260 ms focus when the animation ended; none since F61 4, 49c73a5)
      // and run them after the fast input, so no late step of the opening can put the history over its results.
      const held = [];
      w.setTimeout = (fn, ms, ...args) => { held.push(() => fn(...args)); return 0; };
      w.openSearch();
      w.setTimeout = schedule;
      const focus = () => held.splice(0).forEach(f => f());
      if (!fast) {
        focus();
        if (!results.textContent.includes('Recent Searches')) throw Error('History missing');
      }
      type();
      await sleep(400);
      if (!hit()) throw Error('No results after input');
      if (fast) focus();
      await sleep(100);
      if (!hit() || results.textContent.includes('Recent Searches')) losses++;
      w.closeSearch();
    }
    document.title = losses ? 'FAIL search overwritten' : 'PASS search retained';
  } catch (error) {
    document.title = 'ERROR ' + error.message;
  }
};
</script>"""


class Probe(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/probe":
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)

    def log_message(self, *args):
        pass


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "0-data/1830/reader").resolve()
    chrome = os.environ.get("CHROME") or shutil.which("chrome") or os.path.join(
        os.environ.get("ProgramFiles", ""), "Google", "Chrome", "Application", "chrome.exe"
    )
    handler = functools.partial(Probe, directory=str(root))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with tempfile.TemporaryDirectory() as profile:
                result = subprocess.run([
                    chrome, "--headless=new", "--no-first-run", "--disable-background-networking",
                    "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                    "--user-data-dir=" + profile, "--virtual-time-budget=12000", "--dump-dom",
                    f"http://127.0.0.1:{server.server_port}/probe",
                ], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=45, check=True)
        except (OSError, subprocess.SubprocessError) as error:
            print(type(error).__name__)
            return 2
        finally:
            server.shutdown()
    title = result.stdout.partition(b"<title>")[2].partition(b"</title>")[0]
    print(title.decode("utf-8", "replace")[:120])
    return {b"PASS search retained": 0, b"FAIL search overwritten": 1}.get(title, 2)


if __name__ == "__main__":
    sys.exit(main())
