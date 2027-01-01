# Whether a release may go by the short run (rule 2 of atu-method reviews/2026-12-28-release-pace/README.md, adopted
# 2026-12-28): only text, notes, lines or word swaps changed since the last release that had a full run.
#   py -3 -X utf8 tests/short_guard.py <last release with a full run> <new commit>
# Decided from the files changed between the two commits (CodBM's review of the first draft, 2026-12-28):
#   - data, records and documents (DATA below) may change; their content is checked by tests/accepted_content.py;
#   - the generators (editions/*.py) must be byte for byte the same, except the three pins of data files (PINNED and
#     PARSE_PINNED, 64 hex, equal to their file's sha256; NOTES_PINNED, as long as before, the start of its file's sha256);
#   - the built reader page and worker must be the same apart from four named fields only: the release stamp (VERSION,
#     THIS_RELEASE and the page's ?v=), the books' checksums (SHA256, checked against the books), the page's checksum
#     (PAGE_SHA256, checked against the page) and the earlier releases (EARLIER, checked against earlier-releases.json);
#   - every other served page (the books, the Analysis and Compare pages, the old addresses) must run the same code and
#     look the same: its scripts, styles, <link>, <meta>, <base>, frames and other embedded objects, its event handlers
#     (on...), its inline styles, its executable addresses (javascript:, vbscript:, data:) and the kinds of element in it
#     equal those of the live page; only its text and ordinary links may differ. A data script (type="application/json",
#     the Compare pages' verses) must be JSON, and the markup in its strings is read like the page's own;
#   - the Analysis concordance (0-data/1830/search/, F175): only its data scripts, catalog.js and the book scripts
#     book-<n>-<12 hex>.js, may change, be added or go, as a new text or parse makes them (F188, ClWiki); its page, code
#     and styles must be byte for byte the same. Being scripts, they are read, not only named (ClWiki): catalog.js is
#     exactly `const catalog=<JSON>;` with the same keys and kinds of value as before, each book script exactly
#     `SearchBook(<its number>,"<base64>");`, and the book scripts held are those catalog.js names, of its sizes.
#     The two tables a new parse remakes, alike-data.js and related-data.js, may change too (ClWiki, after UD76): every
#     line but the table's is the same, the table's line is exactly `const <Name>=<JSON>;` with the same keys and kinds
#     of value, and related-data.js keeps WordNet's source and notice.
#     tests/accepted_content.py rebuilds the folder with atu-method's build.cjs at the accepted commit and compares
#     every file;
#   - any other file, a page added or removed, or any other script or style, means the full run.
# Exit 0 only if the release qualifies.
import hashlib, json, re, subprocess, sys
from html.parser import HTMLParser

base, new = sys.argv[1], sys.argv[2]
git = lambda *a: subprocess.run(["git", *a], capture_output=True, check=True).stdout


def show(c, f):
    return git("show", f"{c}:{f}")


def exists(c, f):
    return subprocess.run(["git", "cat-file", "-e", f"{c}:{f}"], capture_output=True).returncode == 0


DATA = re.compile(r"^(0-data/1830/[^.]+\.(tsv|json|txt|md)"                         # the text, parse, layers, notes, search files
                  r"|editions/(earlier-releases|modern-verses|layers|accepted)\.json|editions/[^/]+\.tsv"   # stamps, word swaps, line sets
                  r"|tests/evidence/.+|[^/]+\.md)$")                                     # records and documents
PAGE, WORKER = "0-data/1830/reader/index.html", "0-data/1830/reader/sw.js"
SERVED_HTML = re.compile(r"^0-data/1830/(reader|pages)/.+\.html$")
SEARCH_DATA = re.compile(r"0-data/1830/search/(catalog|book-\d+-[0-9a-f]{12})\.js")    # F188: the rest of search/ is code
# the two generated tables a new parse remakes (UD76 changed both): the file name and the one constant it defines
SEARCH_TABLES = {"0-data/1830/search/alike-data.js": "AlikeData", "0-data/1830/search/related-data.js": "RelatedData"}
# a generator's pins of data files: the name, the file, the length the value must have (None: as long as in the base)
PINS = {"PINNED": ("0-data/1830/text/manifest.json", 64), "PARSE_PINNED": ("0-data/1830/parse/manifest.json", 64),
        "NOTES_PINNED": ("0-data/1830/notes/notes-1830.tsv", None)}
PIN = re.compile(rb'^(PINNED|PARSE_PINNED|NOTES_PINNED) = "([0-9a-f]+)"\r?$')

# the named fields of the built page and worker, each found exactly once; nothing else in them is set aside
FIELDS = {PAGE: [("stamp", r"var THIS_RELEASE = '([0-9a-f]{10})';"), ("stamp", r"\?v=([0-9a-f]{10})'"),
                 ("sums", r"var SHA256 = (\{[^{}]*\});"), ("earlier", r"var EARLIER = (\{[^{}]*\});")],
          WORKER: [("stamp", r"const VERSION = '([0-9a-f]{10})'"), ("sums", r"const SHA256 = (\{[^{}]*\});"),
                   ("page", r"const PAGE_SHA256 = '([0-9a-f]{64})'"), ("earlier", r"const EARLIER = (\{[^{}]*\});")]}


def fields(c, f):
    """the file with its named fields set aside, and their values; refuses a field found other than once"""
    text, values = show(c, f).decode("utf-8"), {}
    for i, (kind, pattern) in enumerate(FIELDS[f]):
        found = list(re.finditer(pattern, text))
        if len(found) != 1:
            raise ValueError(f"{f}: the field {pattern!r} found {len(found)} times, not once")
        m = found[0]
        values.setdefault(kind, []).append(m.group(1))
        text = text[:m.start(1)] + f"<{kind}{i}>" + text[m.end(1):]
    return text, values


def check_fields(c):
    """the values of the named fields must be those of the files they name"""
    out = []
    p, pv = fields(c, PAGE)
    w, wv = fields(c, WORKER)
    stamps = set(pv["stamp"] + wv["stamp"])
    if len(stamps) != 1:
        out.append(f"the stamps differ: {sorted(stamps)}")
    stamp = wv["stamp"][0]
    sums_w, sums_p = json.loads(wv["sums"][0]), json.loads(pv["sums"][0])
    if sums_w != sums_p:
        out.append("the worker and the page list different checksums")
    for name, h in sums_w.items():
        f = f"0-data/1830/reader/{'data' if name.endswith('.json') else 'text'}/{name}"
        if hashlib.sha256(show(c, f)).hexdigest() != h:
            out.append(f"the checksum of {name} is not that of {f}")
    page = show(c, PAGE).decode("utf-8")
    if hashlib.sha256(page.replace(stamp, "RELEASE").encode("utf-8")).hexdigest() != wv["page"][0]:
        out.append("PAGE_SHA256 is not the page's")
    listed = json.loads(show(c, "editions/earlier-releases.json"))
    want = {"lastOld": listed["lastOld"], "stamps": listed["stamps"]}
    if json.loads(wv["earlier"][0]) != want:
        out.append("the worker's earlier releases are not editions/earlier-releases.json's")
    # in the page each earlier stamp has its last letter escaped (make_reader.py)
    unescaped = re.sub(r"\\x([0-9a-f]{2})", lambda m: chr(int(m.group(1), 16)), pv["earlier"][0])
    if json.loads(unescaped) != want:
        out.append("the page's earlier releases are not editions/earlier-releases.json's")
    return [f"built page and worker: {x}" for x in out], p, w


FULL = {"script", "style", "link", "meta", "base", "iframe", "frame", "object", "embed", "form", "img", "svg", "use",
        "video", "audio", "source", "track", "input", "textarea", "select", "template", "portal", "applet"}
EXEC_URL = re.compile(r"^\s*(javascript|vbscript|data)\s*:", re.I)


class Code(HTMLParser):
    """what in a page runs or styles it: scripts, styles and the elements that load or embed things, in order; and as
    sets, its event handlers, inline styles, executable addresses and kinds of element. A data script
    (type="application/json") is not code: it must be JSON, and the markup in its strings, which the page puts in when
    it draws, is read like the page's own (its loading elements as a set, since they come with the text)"""
    def __init__(self, fragment=False):
        super().__init__(convert_charrefs=True)
        self.order, self.handlers, self.inline, self.urls, self.tags = [], set(), set(), set(), set()
        self.embedded, self.errors, self._in, self._json, self.fragment = set(), [], None, [], fragment

    def keep(self, item):
        (self.embedded.add if self.fragment else self.order.append)(item)

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        if tag in FULL:
            if tag == "script" and dict(attrs).get("type") == "application/json":
                self._in = "json"
                self.keep((tag, tuple(attrs)))
            else:
                self.keep((tag, tuple(attrs)))
                if tag in ("script", "style"):
                    self._in = tag
        for k, v in attrs:
            v = v or ""
            if k.startswith("on"):
                self.handlers.add((tag, k, v))
            if k == "style":
                self.inline.add((tag, v))
            if EXEC_URL.match(v):
                self.urls.add((tag, k, v))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self._in and tag in ("script", "style"):
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self._in == "json" and tag == "script":
            self._in = None
            try:
                data = json.loads("".join(self._json))
            except json.JSONDecodeError as e:
                self.errors.append(f"a data script that is not JSON ({e})")
                data = None
            self._json = []
            stack = [data]
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    stack.extend(x.values())
                elif isinstance(x, list):
                    stack.extend(x)
                elif isinstance(x, str) and "<" in x:
                    sub = Code(fragment=True)
                    sub.feed(x)
                    sub.close()
                    self.handlers |= sub.handlers
                    self.inline |= sub.inline
                    self.urls |= sub.urls
                    self.tags |= sub.tags
                    self.embedded |= sub.embedded
                    self.errors += sub.errors
        elif tag == self._in:
            self._in = None

    def handle_data(self, data):
        if self._in == "json":
            self._json.append(data)
        elif self._in:
            self.keep((self._in + " content", data))


def code(c, f):
    p = Code()
    p.feed(show(c, f).decode("utf-8"))
    p.close()
    return {"scripts, styles and embedded elements": p.order, "event handlers": p.handlers, "inline styles": p.inline,
            "executable addresses": p.urls, "kinds of element": p.tags, "embedded elements in its data": p.embedded,
            "errors": p.errors}


bad = []
try:
    sums_bad, new_page, new_worker = check_fields(new)
    bad += sums_bad
    _, old_page, old_worker = check_fields(base)
except (ValueError, KeyError, json.JSONDecodeError, subprocess.CalledProcessError) as e:
    bad.append(f"built page and worker: {e}")
    new_page = old_page = new_worker = old_worker = None
changed = git("diff", "--name-only", "--no-renames", base, new).decode().split()
for f in changed:
    if f == PAGE or f == WORKER:
        if new_page is not None and (old_page, old_worker)[f == WORKER] != (new_page, new_worker)[f == WORKER]:
            bad.append(f"{f}: differs beyond the stamp, the checksums, the page's checksum and the earlier releases")
        continue
    if SERVED_HTML.match(f):
        if not (exists(base, f) and exists(new, f)):
            bad.append(f"{f}: a page added or removed")
            continue
        a, b = code(base, f), code(new, f)
        for e in b["errors"]:
            bad.append(f"{f}: {e}")
        for what in a:
            if what != "errors" and a[what] != b[what]:
                bad.append(f"{f}: its {what} differ")
        continue
    # the search folder has its own rule, decided before DATA, which would let a .json, .txt, .tsv or .md there through
    # (CodAM's review of a1ec7ea)
    if f.startswith("0-data/1830/search/"):
        if not (SEARCH_DATA.fullmatch(f) or f in SEARCH_TABLES):
            bad.append(f"{f}: in the search folder, and not one of its data scripts")
        continue
    if DATA.match(f):
        continue
    if re.fullmatch(r"editions/[^/]+\.py", f):
        if not (exists(base, f) and exists(new, f)):
            bad.append(f"{f}: a generator added or removed")
            continue
        a, b = show(base, f).splitlines(), show(new, f).splitlines()
        if len(a) != len(b):
            bad.append(f"{f}: generator lines added or removed")
            continue
        for x, y in zip(a, b):
            if x == y:
                continue
            mx, my = PIN.match(x), PIN.match(y)
            if not (mx and my and mx.group(1) == my.group(1)):
                bad.append(f"{f}: generator code changed: {y.decode(errors='replace')[:100]}")
                continue
            name, want = my.group(1).decode(), my.group(2).decode()
            path, length = PINS[name]
            length = length or len(mx.group(2))
            got = hashlib.sha256(show(new, path)).hexdigest()
            if len(want) != length:
                bad.append(f"{f}: {name} has {len(want)} hex, not {length}")
            elif not got.startswith(want):
                bad.append(f"{f}: {name} {want} is not the checksum of {path} ({got[:16]})")
        continue
    bad.append(f"{f}: not data, a record or a document")

# the search folder's data scripts, read (ClWiki's review of a1ec7ea): only when one of them changed
SEARCH = "0-data/1830/search/"
BOOK = re.compile(rb'SearchBook\((\d+),"([A-Za-z0-9+/]+={0,2})"\);\n')
if any(f.startswith(SEARCH) for f in changed):
    def catalog(c):
        b = show(c, SEARCH + "catalog.js")
        m = re.fullmatch(rb"const catalog=(\{.*\});\n", b, re.S)
        if not m:
            raise ValueError("catalog.js is not exactly const catalog=<JSON>;")
        return json.loads(m.group(1).decode("utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    try:
        old_cat, new_cat = catalog(base), catalog(new)
        kinds = lambda d: {k: type(v).__name__ for k, v in d.items()}
        if kinds(old_cat) != kinds(new_cat):
            bad.append(f"{SEARCH}catalog.js: its keys or kinds of value differ: {kinds(old_cat)} -> {kinds(new_cat)}")
        files = new_cat.get("files")
        if not (isinstance(files, list) and all(isinstance(r, list) and len(r) == 3 and isinstance(r[0], str)
                                                and isinstance(r[1], str) and type(r[2]) is int for r in files)):
            bad.append(f"{SEARCH}catalog.js: files is not a list of [book, script, size]")
            files = []
        held = {p[len(SEARCH):] for p in git("ls-tree", "-r", "--name-only", new, SEARCH).decode().split()
                if re.fullmatch(r"book-\d+-[0-9a-f]{12}\.js", p[len(SEARCH):])}
        named = {r[1] for r in files}
        if held != named:
            bad.append(f"{SEARCH}: book scripts held and named differ: {sorted(held ^ named)}")
        for i, (book, name, size) in enumerate(files):
            if name not in held:
                continue
            b = show(new, SEARCH + name)
            m = BOOK.fullmatch(b)
            if not (m and int(m.group(1)) == i and name.startswith(f"book-{i}-") and len(b) == size):
                bad.append(f"{SEARCH}{name}: not exactly SearchBook({i},\"<base64>\"); of {size} bytes")
    except (ValueError, UnicodeDecodeError, subprocess.CalledProcessError) as e:
        bad.append(f"{SEARCH}catalog.js: {e}")

# the generated tables, read (ClWiki, after UD76): every line but the table's own is byte for byte the live one (the
# comments, the WordNet licence, the export line), and the table's line is exactly `const <Name>=<JSON>;` whose
# top-level keys and kinds of value are those of before; in related-data.js the source and the notice (WordNet's
# credit) are unchanged. A key found twice in any object, at any depth, is refused: JSON keeps the last, so an earlier
# one could hide a changed value from these checks (CodBM's review of b5f9ced).
def unique(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError(f"a key found twice in one object: {sorted({k for k in keys if keys.count(k) > 1})[:5]}")
    return dict(pairs)
def table(c, f, name):
    lines = show(c, f).split(b"\n")
    at = [i for i, x in enumerate(lines) if x.startswith(b"const ")]
    if len(at) != 1:
        raise ValueError(f"{len(at)} lines begin with const, not 1")
    m = re.fullmatch(rb"const " + name.encode() + rb"=(\{.*\});", lines[at[0]], re.S)
    if not m:
        raise ValueError(f"its const line is not exactly const {name}=<JSON>;")
    value = json.loads(m.group(1).decode("utf-8"), object_pairs_hook=unique,
                       parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    if not isinstance(value, dict):
        raise ValueError("its table is not a JSON object")
    return lines[:at[0]] + [b"<table>"] + lines[at[0] + 1:], value
for f in changed:
    if f not in SEARCH_TABLES:
        continue
    try:
        if not (exists(base, f) and exists(new, f)):
            raise ValueError("added or removed")
        (ra, va), (rb_, vb) = table(base, f, SEARCH_TABLES[f]), table(new, f, SEARCH_TABLES[f])
        if ra != rb_:
            bad.append(f"{f}: a line outside its table differs")
        kinds = lambda d: {k: type(v).__name__ for k, v in d.items()}
        if kinds(va) != kinds(vb):
            bad.append(f"{f}: its keys or kinds of value differ: {kinds(va)} -> {kinds(vb)}")
        for k in ("source", "notice"):
            if k in va and va.get(k) != vb.get(k):
                bad.append(f"{f}: its {k} differs")
    except (ValueError, UnicodeDecodeError, subprocess.CalledProcessError) as e:
        bad.append(f"{f}: {e}")

for b in bad:
    print("DIFFERS", b)
print(f"{len(changed)} files changed from {base} to {new}")
if bad:
    print(f"FULL RUN NEEDED: {len(bad)} reasons")
    sys.exit(1)
print("PASS short run allowed")
