"""The Analysis concordance as the site serves it (F175): python tests/search_page.py <built site> <source folder>

<source folder> holds the commit's 0-data/1830/text and 0-data/1830/parse. The page is atu-method's public build, staged by
hand in 0-data/1830/search; nothing here rebuilds it. This test fails when:
- the build's pins (catalog.js) no longer name this commit's text and parse manifests, so the text or the parse changed and
  the page was not rebuilt (it would search an old text);
- the build is not the public one: Advanced, the experimental sentence matcher or the private TF package is in it;
- a book script is missing, has another size than the catalog says, or its name does not carry its payload's checksum;
- the folder holds a file the build does not make;
- near.js does not load before recall.js, or the related words lose WordNet's licence or credit (F210);
- the reader's page refers to it other than by one plain link on its About page (F223), or its offline worker does not
  leave its addresses to the browser before it keeps
  anything (its 2.4 MB of book scripts stay out of the reader and its store);
- the Analysis starting pages lose their link to it, or any Analysis page loses the search icon in its header that
  leads to it (F200).
"""
import hashlib, json, re, sys
from pathlib import Path

site, src = Path(sys.argv[1]), Path(sys.argv[2])
S = site / "analysis" / "search"
bad = []
def sha(b): return hashlib.sha256(b).hexdigest()
def check(ok, what):
    print(("ok      " if ok else "FAILED  ") + what)
    if not ok: bad.append(what)

cat_js = (S / "catalog.js").read_text(encoding="utf-8")
m = re.fullmatch(r"const catalog=(\{.*\});\n", cat_js, re.S)
check(bool(m), "catalog.js has its one form")
cat = json.loads(m.group(1)) if m else {"files": []}
text = sha((src / "0-data/1830/text/manifest.json").read_bytes())
parse = sha((src / "0-data/1830/parse/manifest.json").read_bytes())
check(cat.get("text") == text, f"the build's text pin is this commit's text manifest ({text[:12]})")
check(cat.get("parse") == parse, f"the build's parse pin is this commit's parse manifest ({parse[:12]})")
check(cat.get("tf") is False, "built without the private TF package")
check(cat.get("advanced") is False, "built without Advanced")

books = cat.get("files", [])
check(len(books) == 15, f"15 book scripts listed ({len(books)})")
for i, (book, name, size) in enumerate(books):
    f = S / name
    if not f.is_file():
        check(False, f"{book}: {name} is there"); continue
    b = f.read_bytes()
    pm = re.fullmatch(rb'SearchBook\((\d+),"([A-Za-z0-9+/=]+)"\);\n', b)
    check(len(b) == size and pm is not None and int(pm.group(1)) == i
          and name == f"book-{i}-{sha(pm.group(2))[:12]}.js", f"{book}: {name}, {size} bytes, named by its payload")

CODE = {"index.html", "app.js", "engine.js", "style.css", "catalog.js", "profile.js", "profile-view.js", "guide.js",    # guide.js: F189
        # F210 round one (atu-method 87ea059): its views, their style sheet and Related words (related-data.js, loaded only by
        # that panel, carries the WordNet notice)
        "alike.js", "arcs.js", "chapter.js", "forms.js", "map.js", "near.js", "overview.js", "recall.js", "related.js",
        "related-data.js", "sketch.js", "start.js", "steps.js", "versus.js", "views.css", "wordtree.js",
        # F210's studies (atu-method 1c26e8e, the combined search release): their scripts, and the counts the build makes
        # for Words like it, Fill the gap, Repeated passages and the start page (alike-, blank-, repeats-, start-data.js)
        "alike-data.js", "blank-data.js", "blank.js", "changes.js", "company.js", "compare.js", "lit.js", "patterns.js",
        "repeats-data.js", "repeats.js", "repetitions.js", "show.js", "sides.js", "signposts.js", "start-data.js",
        "studies.js", "tables.js", "usual.js",
        # the Names view (atu-method, the search-names-1 release)
        "names.js",
        # Word pairs (atu-method 369f7bc, UD75)
        "pairs.js"}
made = CODE | {n for _, n, _ in books}
have = {p.name for p in S.iterdir()}
check(have == made, "the folder holds exactly the files the public build makes"
      + (f" (extra {sorted(have - made)}, missing {sorted(made - have)})" if have != made else ""))
# the Advanced matcher as code (its file grew.js and its function grewSubset), its name with the capital and its site
# (grew.fr; ClAM on decfd2c: the source index.html names both), not the lower-case English word: wordtree.js says a
# fork "grew from" (CodPipe on d9519a7)
adv = re.compile(r"(?-i:\bGrew\b)|grew\.fr|grew\.js|grewSubset|replayQueries|queries\.js|setRequest|id=\"advanced\"|id=\"expert\"", re.I)
for n in sorted(have & CODE):
    check(not adv.search((S / n).read_text(encoding="utf-8")), f"{n}: no trace of Advanced")

# F210: near.js is one of the scripts the page loads at once and recall.js is not (app.js loads it when asked), so
# near.js is always there before recall.js (ClAM; written for F210's first round and left out of its commit, put back
# 2027-01-01)
idx = (S / "index.html").read_text(encoding="utf-8")
static = re.findall(r'<script[^>]*\bsrc="([^"]+)"', idx)
check("near.js" in static and "recall.js" not in static and "script('recall')" in (S / "app.js").read_text(encoding="utf-8"),
      "near.js loads with the page, recall.js only later through app.js")
# F210: the related words come from WordNet 3.0, whose licence goes with them in whole, and the page credits it (a
# licensed layer shows its credit wherever it is shown)
rd, rel = ((S / n).read_text(encoding="utf-8") if (S / n).is_file() else "" for n in ("related-data.js", "related.js"))
# the licence is the file's opening comment, whole: its checksum, as WordNet 3.0's licence stands in the build (a phrase
# test passed with one sentence of it changed, since the licence says "THIS SOFTWARE AND DATABASE IS PROVIDED" twice)
lic = rd[:rd.index("*/") + 2] if rd.startswith("/*") and "*/" in rd else ""
check(hashlib.sha256(lic.encode("utf-8")).hexdigest() == "b209dbbc8b70ea35701eb0f1326503a678d167cb738501e46f517690c84f0cc6"
      and '"notice":"WordNet 3.0, Copyright 2006 by Princeton University"' in rd,
      "related-data.js begins with WordNet 3.0's licence, whole, and carries its notice")
check("'<div class=\"note rel-credit\">Related words from '+esc(D.notice)+'. <details class=\"rel-licence\"" in rel,
      "related.js shows the credit, Related words from WordNet 3.0, Copyright 2006 by Princeton University, and the licence")
page, sw = ((site / n).read_text(encoding="utf-8") for n in ("index.html", "sw.js"))
# one plain link to it is allowed, on the About page ("Search and study", F223): an ordinary <a> whose own href is
# analysis/search/, inside the About page's own <div id="about-page"> (to its matching </div>), outside any script, style
# or comment. It loads nothing of the concordance into the reader. Every other mention (a script, a style, a fetch, a
# frame, a prefetch, a second link, a link elsewhere, a book script's name) still fails, and so does the link's absence
# (ClWiki and CodAM, the e9a1e9c full run)
plain = re.compile(r'<a\s(?:[^<>]*\s)?href="analysis/search/"[^<>]*>')
hidden = [(m.start(), m.end()) for m in re.finditer(r"<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->", page, re.S)]
p0, p1, depth = page.find('<div id="about-page"'), -1, 0
for m in re.finditer(r"<div\b|</div>", page[p0:] if p0 >= 0 else ""):
    if any(a <= p0 + m.start() < b for a, b in hidden):
        continue
    depth += 1 if m.group() == "<div" else -1
    if depth == 0:
        p1 = p0 + m.end(); break
inside = [m for m in plain.finditer(page) if 0 <= p0 <= m.start() < p1 and not any(a <= m.start() < b for a, b in hidden)]
# the link's tag holds one href and nothing but a class, a style or a title beside it (no onclick or other handler), and
# only its href is cut before the rest is searched, so a second mention on the same tag still fails (CodBM on cd9bd94)
attr = re.compile(r"""\s([^\s=<>/"']+)(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s<>"']+))?""")
names = [[a.lower() for a in attr.findall(m.group()[2:-1])] for m in inside]
clean = all(n.count("href") == 1 and set(n) <= {"href", "class", "style", "title"} for n in names)
rest = page
for m in reversed(inside):
    h = m.start() + m.group().index('href="analysis/search/"')
    rest = rest[:h] + rest[h + len('href="analysis/search/"'):]
check(len(inside) == 1 and clean and "analysis/search" not in rest and "1830/search" not in rest and not re.search(r"book-\d+-[0-9a-f]{12}\.js", rest),
      f"the reader's page refers to it only by one plain link on its About page ({len(inside)} such link(s), 1 expected)")
# the worker names it once: to leave its addresses to the browser before anything is kept (tests/browser/search-page.mjs
# checks in a browser that no store holds them)
leave = ("  for (const at of ['analysis/search', '1830/search']) {\n"
         "    const search = new URL(at, self.registration.scope).pathname;\n"
         "    if (url.pathname === search || url.pathname.startsWith(search + '/')) return;\n  }")
sw = sw.replace("\r\n", "\n")
check(sw.count("1830/search") == 1 and sw.count("analysis/search") == 1 and leave in sw and sw.index(leave) < sw.index("event.respondWith(")
      and not re.search(r"book-\d+-[0-9a-f]{12}\.js", sw), "the reader's worker leaves it to the browser, at its address and at the one before F201, before it keeps anything")

check('href="search/"' in (site / "analysis/index.html").read_text(encoding="utf-8"), "the Analysis front page links to it")
# an old address (make_1830.py MOVED) is a page that sends the reader on, not a starting page
versions = [p for p in (site / "analysis").iterdir() if p.is_dir() and p.name != "search" and (p / "index.html").is_file()
            and "location.replace(" not in (p / "index.html").read_text(encoding="utf-8")]
missing = [p.name for p in versions if 'href="../search/"' not in (p / "index.html").read_text(encoding="utf-8")]
check(versions and not missing, f"each version's starting page links to it ({len(versions)}; without: {missing})")

# F200: every Analysis page but the forwarding ones has the search icon in its header, and it leads here
icon = re.compile(r'<a class="ic" id="search" href="([^"]+)" aria-label="Search"')
pages = [p for p in (site / "analysis").rglob("*.html") if S not in p.parents
         and "location.replace(" not in p.read_text(encoding="utf-8")]
wrong = []
for p in pages:
    m = icon.findall(p.read_text(encoding="utf-8"))
    if len(m) != 1 or (p.parent / m[0]).resolve() != S.resolve():
        wrong.append(str(p.relative_to(site)))
check(len(pages) > 150 and not wrong, f"every Analysis page's header has the search icon, leading here ({len(pages)} pages;"
      f" wrong: {wrong[:5]})")

# F201: every old /1830/ page, the concordance's included, is a page that sends the reader on to one the site has
old = sorted((site / "1830").rglob("*.html"))
lost = []
for p in old:
    m = re.search(r"location\.replace\('([^']+)'\+location\.search\+location\.hash\)", p.read_text(encoding="utf-8"))
    to = (p.parent / m.group(1)) if m else None
    if not to or not (to / "index.html" if m.group(1).endswith("/") else to).resolve().is_file() \
            or (site / "analysis") not in (to.resolve() / "x").parents:
        lost.append(str(p.relative_to(site)))
check(len(old) >= len(pages) + 1 and (site / "1830/search/index.html").is_file() and not lost,
      f"every old /1830/ page sends the reader on to a page under /analysis/, keeping ? and # ({len(old)}; wrong: {lost[:5]})")

print("all passed" if not bad else f"{len(bad)} FAILED")
sys.exit(1 if bad else 0)
