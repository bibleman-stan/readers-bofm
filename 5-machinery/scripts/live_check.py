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
        self.div, self.mark = None, {}      # the verse div's hand-lined mark: {c:v: (class has hand-lined, data-gold)}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        if self.cur is not None:
            if tag == "span":
                self.depth += 1
            return
        if tag == "div" and "verse" in cls.split():
            self.div = ("hand-lined" in cls.split(), a.get("data-gold"))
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
                self.mark[self.verse] = self.div or (False, None)
        elif self.cur is not None:
            self.cur.append(d)


def page_lines(page):
    """{c:v: [line text]} from a built book page: the data-line-index spans (class 'line' plus any modifier, as Isaiah verses carry)."""
    p = _Page(); p.feed(page)
    return p.out


def page_marks(page):
    """{c:v: (hand-lined class, data-gold)} from a built book page (publication (b): a gold verse is marked hand-lined)."""
    p = _Page(); p.feed(page)
    return p.mark


def gold_verses():
    """{(book, c:v): "v<version>"} for the published gold verses (gold.json's latest entries, held verses excluded), with the
    book named as this script names it."""
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    import gold_layer as gl
    from gold_source import BOOK
    out = {}
    for ch, e in gl.latest(gl.load()).items():
        for ref in e.get("verses", {}):
            if ref not in (e.get("held") or {}):
                bk, cv = ref.rsplit(" ", 1)
                out[(BOOK[bk][0].replace("_", "").lower(), cv)] = f"v{e['version']}"
    return out


def calibrate_marks():
    """The mark reader: a hand-lined div is read as marked with its version, a plain one as not."""
    page = ('<div class="verse hand-lined" data-gold="v2" title="x"><span class="verse-num">3:4</span>'
            '<span class="line" data-line-index="0">a</span></div>'
            '<div class="verse"><span class="verse-num">3:5</span><span class="line" data-line-index="0">b</span></div>')
    m = page_marks(page)
    if m.get("3:4") != (True, "v2") or m.get("3:5") != (False, None):
        sys.exit(f"calibration FAIL: the hand-lined mark reader read {m!r}")
    print("calibration: the hand-lined mark is read on a marked verse and absent on a plain one -> OK")


def style_faults(page):
    """m197 (Stan 2026-12-14): a gold verse is marked by a small gold asterisk after its verse number, hidden whenever the
    verse numbers are ("make sure the gold asterisks are hidden if the "hide verses" toggle is enabled"); the margin bar is
    gone. Read from index.html's rules, not rendered (no headless browser here): the asterisk must hang inside .verse-num
    (::after / ::before), so the toggle's 'body.hide-verse-num .verse-num { display: none }' removes it with the number in
    every view and theme; that rule must stand; no other rule may set .verse-num's display except the bare base rule (which
    the toggle's rule outranks); no hand-lined rule may draw a box-shadow. Returns the faults (empty: the page is right)."""
    css = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", page, re.S))
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    rules = [(sel.strip(), body) for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css)]
    prop = lambda body, name: (re.search(rf"(?:^|;)\s*{name}\s*:\s*([^;]+)", body) or [None, None])[1]
    out, star, hide = [], 0, False
    for sel, body in rules:
        sels = [x.strip() for x in sel.split(",")]
        if any("hand-lined" in x for x in sels):
            if (prop(body, "content") or "").strip() == '"*"':
                star += 1
                out += [f"the asterisk is not inside .verse-num: {x}" for x in sels
                        if not re.search(r"\.verse-num::?(after|before)$", x)]
            if prop(body, "box-shadow"):
                out.append(f"the margin bar is still drawn: {sel}")
        for x in sels:
            if re.search(r"\.verse-num$", x) and prop(body, "display"):
                d = prop(body, "display").strip()
                if x == "body.hide-verse-num .verse-num" and d == "none":
                    hide = True
                elif x != ".verse-num" or "!important" in d:
                    out.append(f"a rule other than the toggle's sets .verse-num's display: {x} {{display: {d}}}")
    if not star:
        out.append("no gold asterisk rule (content \"*\" on a hand-lined verse's number)")
    if not hide:
        out.append("the verse-number toggle's rule 'body.hide-verse-num .verse-num { display: none }' is missing")
    return out


def calibrate_style():
    """style_faults must pass the m197 shape and catch each way it can go wrong"""
    good = ('<style>.verse-num { display: inline; } body.hide-verse-num .verse-num { display: none; }'
            '.verse.hand-lined .verse-num::after { content: "*"; color: gold; }</style>')
    bad = {"asterisk outside the number": good.replace(".verse-num::after", "::after"),
           "toggle rule missing": good.replace("body.hide-verse-num .verse-num { display: none; }", ""),
           "a view shows the numbers again": good.replace("</style>", "body.show-lines .verse-num { display: inline; }</style>"),
           "margin bar kept": good.replace("</style>", ".verse.hand-lined { box-shadow: -1px 0 0 gold; }</style>")}
    if style_faults(good):
        sys.exit(f"calibration FAIL: the m197 style check faults the right shape: {style_faults(good)}")
    for why, page in bad.items():
        if not style_faults(page):
            sys.exit(f"calibration FAIL: the m197 style check missed: {why}")
    print("calibration: the gold asterisk style check passes the m197 shape and catches 4 wrong ones -> OK")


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
    gold, gold_ok = None, []
    if "--gold" in args:
        # a gold publish (gold_publish.py): every gold verse the commit moved must show its lines AND the hand-lined mark,
        # and at least one must be checked - a check that met no gold verse passes nothing (M4)
        calibrate_marks()
        gold = gold_verses()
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
    if gold is not None:
        # every gold verse on each page fetched - moved or not (a gold line equal to the engine's is still hand-lined)
        marks = {}
        for (book, cv), ver in sorted(gold.items()):
            if not pages.get(book):
                continue
            if book not in marks:
                marks[book] = page_marks(pages[book])
            mk = marks[book].get(cv)
            if mk != (True, ver):
                bad.append((book, cv, f"a gold verse not marked hand-lined {ver} (read {mk!r})"))
            else:
                gold_ok.append((book, cv))
    sw_local = re.search(r"bomreader-v\d+", (REPO / "sw.js").read_text(encoding="utf-8")).group(0)
    if not local:
        sw_live = re.search(r"bomreader-v\d+", urllib.request.urlopen(f"{SITE}/sw.js?x={random.random()}", timeout=60).read().decode("utf-8")).group(0)
        print(f"sw.js: live {sw_live}, tree {sw_local}", "OK" if sw_live == sw_local else "DIFFERENT")
        if sw_live != sw_local:
            bad.append(("sw.js", "", f"live {sw_live} != tree {sw_local}"))
    if gold is not None:
        # m197: the asterisk, hidden with the verse numbers; the bar gone (index.html's rules, local or live)
        calibrate_style()
        try:
            ix = (REPO / "index.html").read_text(encoding="utf-8") if local else \
                urllib.request.urlopen(f"{SITE}/index.html?x={random.random()}", timeout=60).read().decode("utf-8")
            bad += [("index.html", "", f) for f in style_faults(ix)]
            print("gold asterisk style (m197):", "OK" if not style_faults(ix) else "FAULTS")
        except Exception as e:
            bad.append(("index.html", "", f"page not fetched: {e}"))
        print(f"gold verses checked and marked hand-lined: {len(gold_ok)}")
        if not gold_ok:
            bad.append(("gold", "", "no gold verse was checked: the check would pass vacuously (M4)"))
    print(f"{len(keys)} verses moved by {rev}; {len(keys) - len({(b, c) for b, c, _ in bad} & set(keys))} identical on {'the local pages' if local else 'the live site'}; {len(bad)} differ")
    for b in bad[:40]:
        print("  DIFF", *b)
    sys.exit(1 if bad else 0)


main()
