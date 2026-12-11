"""Post-publish check: the live pages carry the published lines (hook 1, atu-nlp-wiki relay of Stan's "hooks over rule
sentences", 2026-12-11). Hand-verifying a release by reading three verses is a sample; this compares EVERY verse the commit
moved, line by line, against what bomreader.com serves.

    py -3 -I 5-machinery/scripts/live_check.py [--commit <rev>] [--verses <file of 'book c:v'>] [--local]
      default: the verses whose lines differ in data/text-files/v5-published between <rev>~1 and <rev> (HEAD).
      --local compares books/<book>.html in the working tree instead of the site (the same parser; use it before the push).
Also compares the live sw.js CACHE_NAME with the working tree's. Exit 1 on any difference. A page that cannot be fetched
is a failure, never a pass. Calibrated before it reports (m23): the parser must read a known verse's lines from a built page,
and a one-word change to those lines must be caught."""
import html, random, re, subprocess, sys, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SITE = "https://bomreader.com"
norm = lambda s: re.sub(r"\s+", " ", s.replace("—", "--").replace("–", "--")).strip()


def v5_lines(text):
    out, ref = {}, None
    for ln in text.splitlines():
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            ref = s; out[ref] = []
        elif ref and s:
            out[ref].append(norm(s))
    return out


from html.parser import HTMLParser


class _Page(HTMLParser):
    """Collects, per verse, the text of every element carrying data-line-index (nesting-aware, so a swap span inside a line stays in it)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.verse, self.depth, self.cur, self.num = {}, None, 0, None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        if self.cur is not None:
            if tag == "span":
                self.depth += 1
            return
        if tag == "span" and "verse-num" in cls.split():
            self.num = True
        elif tag == "span" and "data-line-index" in a and self.verse:
            self.cur, self.depth = [], 1

    def handle_endtag(self, tag):
        if self.cur is not None and tag == "span":
            self.depth -= 1
            if self.depth == 0:
                self.out[self.verse].append(norm("".join(self.cur))); self.cur = None
        elif self.num and tag == "span":
            self.num = False

    def handle_data(self, d):
        if self.num:
            if re.fullmatch(r"\d+:\d+", d.strip()):
                self.verse = d.strip(); self.out[self.verse] = []
        elif self.cur is not None:
            self.cur.append(d)


def page_lines(page):
    """{c:v: [line text]} from a built book page: the data-line-index spans (class 'line' plus any modifier, as Isaiah verses carry)."""
    p = _Page(); p.feed(page)
    return p.out


def calibrate():
    page = (REPO / "books/alma.html").read_text(encoding="utf-8")
    got = page_lines(page).get("13:8")
    want = ["Now they were ordained after this manner--"]
    if not got or got[0] != want[0]:
        sys.exit(f"calibration FAIL: parser read {got!r} for Alma 13:8")
    mutated = [got[0].replace("ordained", "ordaned")] + got[1:]
    if mutated == got:
        sys.exit("calibration FAIL: a changed word was not different")
    print("calibration: parser reads Alma 13:8 from a built page, and a one-word change differs -> OK")


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, encoding="utf-8", check=True).stdout


def moved(rev):
    names = [n for n in git("diff", "--name-only", f"{rev}~1", rev, "--", "data/text-files/v5-published").split() if n]
    res = []
    for n in names:
        book = re.sub(r"^\d+-|-2020.*$", "", Path(n).stem).replace("_", "").lower()
        a, b = v5_lines(git("show", f"{rev}~1:{n}")), v5_lines(git("show", f"{rev}:{n}"))
        res += [(book, cv) for cv in b if a.get(cv) != b[cv]]
    return res


def main():
    args = sys.argv[1:]
    rev = args[args.index("--commit") + 1] if "--commit" in args else "HEAD"
    local = "--local" in args
    calibrate()
    if "--verses" in args:
        keys = [tuple(l.split()) for l in Path(args[args.index("--verses") + 1]).read_text(encoding="utf-8").splitlines() if l.strip()]
        keys = [(b, cv) for b, cv in keys]
        base = rev
    else:
        keys = moved(rev)
        base = rev
    files = {}
    for p in (REPO / "data/text-files/v5-published").glob("*.txt"):
        files[re.sub(r"^\d+-|-2020.*$", "", p.stem).replace("_", "").lower()] = p
    pages, bad = {}, []
    for book, cv in keys:
        if book not in pages:
            if local:
                pages[book] = (REPO / f"books/{book}.html").read_text(encoding="utf-8")
            else:
                try:
                    pages[book] = urllib.request.urlopen(f"{SITE}/books/{book}.html?x={random.random()}", timeout=60).read().decode("utf-8")
                except Exception as e:
                    bad.append((book, cv, f"page not fetched: {e}")); pages[book] = ""
                    continue
        want = v5_lines(git("show", f"{base}:data/text-files/v5-published/{files[book].name}"))[cv]
        got = page_lines(pages[book]).get(cv)
        if got != want:
            bad.append((book, cv, f"live {got!r} != published {want!r}"))
    sw_local = re.search(r"bomreader-v\d+", (REPO / "sw.js").read_text(encoding="utf-8")).group(0)
    if not local:
        sw_live = re.search(r"bomreader-v\d+", urllib.request.urlopen(f"{SITE}/sw.js?x={random.random()}", timeout=60).read().decode("utf-8")).group(0)
        print(f"sw.js: live {sw_live}, tree {sw_local}", "OK" if sw_live == sw_local else "DIFFERENT")
        if sw_live != sw_local:
            bad.append(("sw.js", "", f"live {sw_live} != tree {sw_local}"))
    print(f"{len(keys)} verses moved by {rev}; {len(keys) - len({(b, c) for b, c, _ in bad})} identical on {'the local pages' if local else 'the live site'}; {len(bad)} differ")
    for b in bad[:40]:
        print("  DIFF", *b)
    sys.exit(1 if bad else 0)


main()
