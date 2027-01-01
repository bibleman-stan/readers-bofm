"""Whether the reader is the same in two built sites (F233): python tests/same_reader.py <old site> <new site>

The two tests of an update from the live release (switch-fail-from-last, cut-page-cut) need an update: a new stamp, a new
worker. When a release changes no file a reader keeps (only the Analysis pages or the search page, say), there is none,
and they fail for that reason alone, as on 2027-01-01 (search-names-1). run.sh asks this first:

  exit 0  the same reader: the same stamp, and the worker, the front page and every file the worker saves are byte for
          byte the same in both sites. The two tests are skipped, said so in the log, never counted as passed.
  exit 10 the stamps differ, both read and checked: there is an update, and the two tests run as always. Only this code
          runs them: any other, a crash included (Python's own exit 1), fails them (CodBM's plants: a missing index.html,
          a worker whose VERSION could not be read).
  exit 2  something does not fit, or a file could not be read, and the two tests fail with this message:
          - in either site, the worker's own list does not match its files (a saved file, or the front page, is not the
            one the worker's sha256 names), or the front page's stamp is not the worker's;
          - in either site, the worker's list or its BOOKS are not exactly make_1830's 15 books and the two search files,
            or text/ holds any other page (an empty, short or long list would otherwise check nothing);
          - the same stamp in both sites, but the worker, the front page or a saved file differs: a reader who saved the
            old release would never be given the new one.

The files the worker saves under the stamp are the ones its SHA256 list names (the books in text/, the two search files in
data/) and the front page; the stamp is taken from them (editions/make_reader.py), so they are what an update is. The worker
keeps other pages too, fetched again when the connection allows; a change to them alone does not need a new stamp.
The last line printed is the reason, for the run's log."""
import hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "editions"))
import make_1830

# What every worker's list must name, from the place make_reader.py takes it, never from the worker itself (CodWiki, ClWiki:
# an empty or short list checked nothing and passed): a page for each book of make_1830.BOOKS, and the two search files
# make_reader.py writes beside them.
BOOK_IDS = [make_1830.book_id(b) for b in make_1830.BOOKS]
EXPECTED = {f"{b}.html" for b in BOOK_IDS} | {"search_index.json", "stem_index.json"}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def reader(site):
    """The stamp and the files a reader keeps, with what is wrong in this site's own list."""
    faults = []
    worker = (site / "sw.js").read_bytes()
    w = worker.decode("utf-8")
    version = re.search(r"const VERSION = '([0-9a-f]{10})'", w)[1]
    sums = json.loads(re.search(r"const SHA256 = (\{.*?\});", w)[1])
    page_sum = re.search(r"const PAGE_SHA256 = '([0-9a-f]{64})'", w)[1]
    files = {"sw.js": worker, "index.html": (site / "index.html").read_bytes()}
    page = files["index.html"].decode("utf-8")
    shown = re.findall(r"var THIS_RELEASE = '([0-9a-f]{10})'", page)
    if shown != [version] or page.count(version) != 2:
        faults.append(f"{site.name}: the front page's stamp {shown} and count {page.count(version)} do not fit the worker's {version}")
    if sha(page.replace(version, "RELEASE").encode("utf-8")) != page_sum:
        faults.append(f"{site.name}: index.html is not the page the worker names")
    if set(sums) != EXPECTED:
        faults.append(f"{site.name}: the worker's list is not the reader's files: missing {sorted(EXPECTED - set(sums))}, "
                      f"extra {sorted(set(sums) - EXPECTED)}")
    books = json.loads("[" + re.search(r"const BOOKS = \[(.*?)\];", w, re.S)[1].replace("'", '"') + "]")
    if books != BOOK_IDS:
        faults.append(f"{site.name}: the worker's BOOKS {books} are not make_1830's books")
    pages = sorted(p.name for p in (site / "text").glob("*.html"))
    if pages != sorted(n for n in EXPECTED if n.endswith(".html")):
        faults.append(f"{site.name}: text/ holds {len(pages)} pages, not the {len(BOOK_IDS)} books: "
                      f"{sorted(set(pages) ^ {n for n in EXPECTED if n.endswith('.html')})}")
    for name, want in sorted(sums.items()):
        rel = ("text/" if name.endswith(".html") else "data/") + name
        p = site / rel
        if not p.is_file():
            faults.append(f"{site.name}: {rel} is missing"); continue
        files[rel] = p.read_bytes()
        if sha(files[rel]) != want:
            faults.append(f"{site.name}: {rel} is not the file the worker names (same worker, changed saved file)")
    return version, files, faults

def main(old, new):
    vo, fo, bad_o = reader(old)
    vn, fn, bad_n = reader(new)
    for f in bad_o + bad_n:
        print("FAIL", f)
    if bad_o or bad_n:
        print(f"the reader check failed: {len(bad_o + bad_n)} faults in the sites' own lists")
        return 2
    if vo != vn:
        print(f"the stamps differ (old {vo}, new {vn}): there is an update, and its tests run")
        return 10
    changed = sorted(k for k in set(fo) | set(fn) if fo.get(k) != fn.get(k))
    for k in changed:
        print("FAIL", k, "differs under the same stamp")
    if changed:
        print(f"the same stamp {vo} in both sites, but {', '.join(changed)} differ: a reader who saved the old release would never be given the new one")
        return 2
    for k in sorted(fo):
        print(f"same  {k}  {sha(fo[k])[:16]}")
    print(f"the reader is the same in both sites: stamp {vo}, sw.js {sha(fo['sw.js'])[:16]}, index.html "
          f"{sha(fo['index.html'])[:16]}, {len(fo) - 2} saved files the same")
    return 0

if __name__ == "__main__":
    try:
        code = main(Path(sys.argv[1]), Path(sys.argv[2]))
    except Exception as e:    # a missing file, a worker that cannot be read: a fault, never an update (CodBM)
        print(f"the reader check failed: could not read the sites ({type(e).__name__}: {e})")
        code = 2
    sys.exit(code)
