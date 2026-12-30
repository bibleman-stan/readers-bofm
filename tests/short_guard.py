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
#     and styles must be byte for byte the same. tests/accepted_content.py rebuilds the folder with atu-method's
#     build.cjs at the accepted commit and compares every file;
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
SEARCH_DATA = re.compile(r"^0-data/1830/search/(catalog|book-\d+-[0-9a-f]{12})\.js$")    # F188: the rest of search/ is code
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
    if DATA.match(f) or SEARCH_DATA.match(f):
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

for b in bad:
    print("DIFFERS", b)
print(f"{len(changed)} files changed from {base} to {new}")
if bad:
    print(f"FULL RUN NEEDED: {len(bad)} reasons")
    sys.exit(1)
print("PASS short run allowed")
