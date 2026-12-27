"""Whether the live site serves exactly the files of a built site: python tests/live_matches.py <site folder> [base url]

The site folder is what the publishing step assembled (bash tests/site_at.sh <commit> <folder>). Every file in it is
fetched from the base URL (default https://bomreader.com/), bypassing caches, and compared by sha256. .nojekyll is left
out: it is the empty marker the publishing step writes so that GitHub Pages serves the folder as it is, and GitHub does
not serve it. Exit 0 when every other file is identical; 1 when one differs or cannot be fetched, or when the folder
holds no file (a URL given as the folder once compared nothing and passed). Standard library only.
"""
import hashlib, pathlib, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

SITE = pathlib.Path(sys.argv[1]); BASE = (sys.argv[2] if len(sys.argv) > 2 else "https://bomreader.com/").rstrip("/") + "/"
files = sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob("*") if p.is_file() and p.name != ".nojekyll")
if not files:
    sys.exit(f"STOPPED no file in {SITE}: give the built site folder (bash tests/site_at.sh <commit> <folder>)")


def live(path):
    url = BASE + urllib.parse.quote(path) + f"?nocache={time.time_ns()}"
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "site-check"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return hashlib.sha256(r.read()).hexdigest()
    except Exception as e:
        return f"not fetched ({e})"


with ThreadPoolExecutor(8) as pool:
    got = dict(zip(files, pool.map(live, files)))
wrong = [f for f in files if got[f] != hashlib.sha256((SITE / f).read_bytes()).hexdigest()]
for f in wrong:
    print("differs:", f, got[f] if got[f].startswith("not") else "")
print(f"{len(files)} files compared with {BASE}, {len(wrong)} differ (.nojekyll not served, not compared)")
sys.exit(1 if wrong else 0)
