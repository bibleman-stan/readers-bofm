"""F33 (w412): can this release go by the short display-only test list, or must it have the full run?

    py -3 -X utf8 tests/display_only.py <old commit> <new commit> [--rebuild]

<old> is the release readers have now (origin/main), <new> the build. Prints one line per changed file ("ok" with what
changed, or "FULL" with the reason) and then DISPLAY-ONLY with the tests to run (exit 0), or FULL (exit 1).

Why it stays: w412 lets a display-only site fix go with the other builder's yes, "once a program can tell that the saving
and book-choosing code is untouched" (CodAM's safeguards of 2026-12-28 10:06Z, CodBM's yes of 10:15Z). It is an
allow-list: anything it cannot place is FULL, and so is any doubt.
- editions/reader.html: the markup must keep every tag and attribute name in place. A text between tags, a comment, or
  the value of aria-label, title, alt or placeholder may change, unless the old words appear in the page's code, in any
  case (the code may look for them: markSize compares 'medium'). Any change inside a <script>, or to any other attribute (on..., class, id, href, style, role,
  tabindex, data-...), is FULL.
- CSS (the reader's <style> blocks; the Analysis generators' CSS and TAG_STYLE constants in make_1830.py and compare.py):
  the same rules with the same selectors and at-rules, in the same order; only declarations may change, and only of
  paint (colours, shadows, radius, decoration) or spacing (fonts, line height, margins, padding, alignment, wrapping)
  properties. Spacing adds font-late.mjs. display, visibility, opacity, position, size, overflow, scrolling,
  content-visibility, pointer-events, transforms, animation, content and every property not named here are FULL: they
  can hide a control or move the reading place (CodBM). A custom property may change only if every use of it is a paint or
  spacing property and no script or inline style names it; its name keeps its case, and one with no use found is FULL.
- make_1830.py and compare.py: the code with those CSS constants blanked, and docstrings left out, must be the same.
- editions/earlier-releases.json: only one stamp put at the top of its list (every release does this).
- *.md outside 0-data and .github, and tests/evidence/: records, not run, not served.
- The built files (0-data/1830/pages/, 0-data/1830/reader/index.html and sw.js): only with --rebuild, which builds the
  new commit in a temporary worktree, its output folders emptied first, and requires the build to equal the
  commit byte for byte, file for file (a page the build does not write, or one it writes that is missing, is FULL). Without it, FULL. The
  same holds whenever a source of the build changes (reader.html, the Analysis CSS, the release list), built files
  changed or not: a source changed with nothing rebuilt is FULL (found by the --rebuild trial, case C).
- Everything else is FULL: the offline worker (sw.js), the other generators, data and the reader's books, tests,
  checks, publishing (.github), files added, deleted or renamed.
The tests named are the 2026-12-27 short list (kept privately), with
reader_output.mjs always and font-late.mjs for spacing (CodAM 2), and the Isaiah check isa-copy.mjs always.
"""
import ast, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser
from pathlib import Path

LABEL_ATTRS = {"aria-label", "title", "alt", "placeholder"}
PAINT = {"color", "background-color", "background", "background-image", "border-color", "border-top-color",
         "border-right-color", "border-bottom-color", "border-left-color", "outline-color", "text-decoration",
         "text-decoration-color", "text-decoration-style", "text-decoration-thickness", "caret-color", "accent-color",
         "fill", "stroke", "box-shadow", "text-shadow", "border-radius", "cursor", "color-scheme", "scrollbar-color"}
SPACING = {"font", "font-family", "font-size", "font-weight", "font-style", "font-variant", "font-variant-numeric",
           "font-variant-caps", "font-feature-settings", "font-kerning", "letter-spacing", "word-spacing", "line-height",
           "margin", "margin-top", "margin-right", "margin-bottom", "margin-left", "margin-block", "margin-inline",
           "margin-block-start", "margin-block-end", "margin-inline-start", "margin-inline-end", "padding", "padding-top",
           "padding-right", "padding-bottom", "padding-left", "padding-block", "padding-inline", "padding-block-start",
           "padding-block-end", "padding-inline-start", "padding-inline-end", "text-indent", "text-align",
           "text-underline-offset", "border", "border-top", "border-right", "border-bottom", "border-left", "border-width",
           "border-style", "gap", "row-gap", "column-gap", "hyphens", "word-break", "overflow-wrap", "tab-size"}
CSS_CONSTANTS = {"editions/make_1830.py": ("CSS", "TAG_STYLE"), "editions/compare.py": ("CSS",)}
FEEDS = {"editions/reader.html", "editions/earlier-releases.json", *CSS_CONSTANTS}   # the sources the build is made of
OUTPUT = ("0-data/1830/pages", "0-data/1830/forward", "0-data/1830/reader")    # everything in them is written by the two generators;
# forward/ (F201) is emptied and rebuilt too, but not GENERATED: a change to it is never display only
GENERATED = re.compile(r"^0-data/1830/(pages/|reader/index\.html$|reader/sw\.js$)")
BASE_TESTS = ["release-check", "reader-output", "chapter-head", "joins", "gear", "keys", "switch", "switch-fail",
              "switch-fail-from-last", "old-book", "isa-copy"]
BY_HAND = ["the built site against the live one: only the files expected, and in them only the changed rule or text "
           "(and the stamp)", "screenshots at 320, 390 and 1280 px of each page the change touches, looked at by eye",
           "the way back", "after the push: live_matches"]


class Full(Exception):
    pass


# ---- markup --------------------------------------------------------------------------------------------------------
class Events(HTMLParser):
    """the page as a list of events; the contents of <script> and <style> are events of their own"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ev, self.raw = [], None

    def handle_starttag(self, tag, attrs):
        self.ev.append(("start", tag, tuple(attrs)))
        if tag in ("script", "style"):
            self.raw = tag

    def handle_startendtag(self, tag, attrs):
        self.ev.append(("start", tag, tuple(attrs)))

    def handle_endtag(self, tag):
        self.ev.append(("end", tag))
        if tag == self.raw:
            self.raw = None

    def handle_data(self, data):
        self.ev.append((self.raw or "text", data))

    def handle_comment(self, data):
        self.ev.append(("comment", data))

    def handle_decl(self, decl):
        self.ev.append(("decl", decl))

    def handle_pi(self, data):
        self.ev.append(("pi", data))

    def unknown_decl(self, data):
        self.ev.append(("decl", data))


def events(text):
    p = Events()
    p.feed(text)
    p.close()
    # text split differently by the parser must not count as a change: join neighbouring pieces of one kind
    out = []
    for e in p.ev:
        if out and e[0] in ("text", "script", "style") and out[-1][0] == e[0]:
            out[-1] = (e[0], out[-1][1] + e[1])
        else:
            out.append(e)
    return out


def classify_markup(old, new):
    """{'paint','spacing','text'} for a page whose changes are allowed; raises Full otherwise"""
    a, b = events(old), events(new)
    if len(a) != len(b) or [e[0] for e in a] != [e[0] for e in b]:
        raise Full("the markup's structure changed (a tag, a script or a style block added, removed or moved)")
    code = "\n".join(e[1] for e in a if e[0] == "script")
    # inline style attributes count as code: a custom property used there is FULL (CodBM)
    code += "\n" + "\n".join(v for e in a + b if e[0] == "start" for n, v in e[2] if n == "style" and v)
    css_old = "\n".join(e[1] for e in a if e[0] == "style")
    css_new = "\n".join(e[1] for e in b if e[0] == "style")
    kinds = set()
    for x, y in zip(a, b):
        if x == y:
            continue
        k = x[0]
        if k == "start":
            if x[1] != y[1] or [n for n, _ in x[2]] != [n for n, _ in y[2]]:
                raise Full(f"<{x[1]}>: a tag or its attribute names changed")
            for (n, v), (_, w) in zip(x[2], y[2]):
                if v == w:
                    continue
                if n not in LABEL_ATTRS:
                    raise Full(f"<{x[1]}>: the attribute {n} changed")
                used(v, code)
                kinds.add("text")
        elif k == "text":
            used(x[1], code)
            kinds.add("text")
        elif k == "comment":
            pass
        elif k == "script":
            raise Full("a <script> changed")
        elif k == "style":
            kinds |= classify_css(x[1], y[1], css_new, code)
        else:
            raise Full(f"a {k} changed")
    return kinds


def used(old_words, code):
    w = old_words.strip()
    if len(w) >= 3 and w.lower() in code.lower():    # the code may compare it in another case (markSize: 'medium')
        raise Full(f"the words {w[:40]!r} changed, and the page's code names them")


# ---- CSS -----------------------------------------------------------------------------------------------------------
def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def split_top(text, sep):
    """split at sep outside quotes and brackets"""
    out, cur, depth, q = [], [], 0, None
    for ch in text:
        if q:
            cur.append(ch)
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == sep and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def parse_css(text):
    """[('rule', selector, [(prop, value)]) | ('at', prelude, [items]) | ('stmt', text)]"""
    items, i, n = [], 0, len(text)
    while i < n:
        j = i
        q = None
        while j < n and (q or text[j] not in "{};"):
            if q and text[j] == q:
                q = None
            elif not q and text[j] in "\"'":
                q = text[j]
            j += 1
        head = " ".join(text[i:j].split())
        if j >= n:
            if head:
                raise Full("CSS that does not parse")
            break
        if text[j] == ";":
            if head:
                items.append(("stmt", head))
            i = j + 1
            continue
        if text[j] == "}":
            raise Full("CSS with an unmatched }")
        depth, k = 1, j + 1
        q = None
        while k < n and depth:
            c = text[k]
            if q:
                if c == q:
                    q = None
            elif c in "\"'":
                q = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            k += 1
        if depth:
            raise Full("CSS with an unclosed {")
        body = text[j + 1:k - 1]
        if head.startswith("@") and not head.lower().startswith(("@font-face", "@page")):
            items.append(("at", head, parse_css(body)))
        else:
            decls = []
            for d in split_top(body, ";"):
                if not d.strip():
                    continue
                if ":" not in d:
                    raise Full(f"a CSS declaration that does not parse: {d.strip()[:40]!r}")
                p, v = d.split(":", 1)
                p = p.strip()
                decls.append((p if p.startswith("--") else p.lower(), " ".join(v.split())))   # --Names keep their case
            items.append(("rule", head, decls))
        i = k
    return items


def prop_kind(p, css_all, code):
    if p in PAINT:
        return "paint"
    if p in SPACING:
        return "spacing"
    if p.startswith("--"):
        if re.search(re.escape(p) + r"(?![\w-])", code):
            raise Full(f"the custom property {p} changed, and the page's code names it")
        uses = re.findall(r"([\w-]+)\s*:[^;{}]*(?i:var)\(\s*" + re.escape(p) + r"(?![\w-])", css_all)   # VAR( too
        if not uses:
            raise Full(f"the custom property {p} changed, and no use of it was found to tell what it does")
        kinds = {prop_kind(u if u.startswith("--") else u.lower(), css_all, code) for u in uses}
        return "spacing" if "spacing" in kinds else "paint"
    raise Full(f"the CSS property {p} changed: it can hide, move or size something")


def compare_css(a, b, css_all, code):
    if [(x[0], x[1]) for x in a] != [(y[0], y[1]) for y in b]:
        raise Full("CSS rules or selectors added, removed, moved or changed")
    kinds = set()
    for x, y in zip(a, b):
        if x == y:
            continue
        if x[0] == "stmt":
            raise Full(f"a CSS statement changed: {x[1][:40]!r}")
        if x[0] == "at":
            if x[1].lower().startswith(("@keyframes", "@-webkit-keyframes", "@import", "@property")):
                raise Full(f"{x[1].split()[0]} changed")
            kinds |= compare_css(x[2], y[2], css_all, code)
            continue
        if x[1].lower().startswith(("@font-face", "@page")):
            raise Full(f"{x[1].split()[0]} changed")
        before, after = {}, {}
        for p, v in x[2]:
            before.setdefault(p, []).append(v)
        for p, v in y[2]:
            after.setdefault(p, []).append(v)
        for p in sorted(set(before) | set(after)):
            if before.get(p) != after.get(p):
                kinds.add(prop_kind(p, css_all, code))
    return kinds


def classify_css(old, new, css_all, code):
    return compare_css(parse_css(strip_comments(old)), parse_css(strip_comments(new)), strip_comments(css_all), code)


# ---- the generators' CSS constants ----------------------------------------------------------------------------------
def constants(tree, names):
    found = {}
    for node in tree.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in names and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)):
            found[node.targets[0].id] = node
    return found


def skeleton(src, names):
    tree = ast.parse(src)
    for node in constants(tree, names).values():
        node.value.value = ""
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)):
            body[0].value.value = ""
    return ast.dump(tree, include_attributes=False)


def classify_generator(path, old, new):
    names = CSS_CONSTANTS[path]
    try:
        if skeleton(old, names) != skeleton(new, names):
            raise Full("the generator's code changed (outside its CSS constants)")
    except SyntaxError as e:
        raise Full(f"does not parse: {e}")
    tree = ast.parse(new)
    a, b = constants(ast.parse(old), names), constants(tree, names)
    css_all = "\n".join(n.value.value for n in b.values())
    # the code's own words: every other string of the generator (its scripts and markup), where a custom property
    # could be named
    mine = {id(n.value) for n in b.values()}
    rest = "\n".join(c.value for c in ast.walk(tree)
                     if isinstance(c, ast.Constant) and isinstance(c.value, str) and id(c) not in mine)
    kinds = set()
    for name in names:
        if name not in a or name not in b:
            raise Full(f"the constant {name} is not where it was")
        x, y = a[name].value.value, b[name].value.value
        if x == y:
            continue
        if name == "TAG_STYLE":
            for s in (x, y):
                if not (s.startswith("<style>") and s.endswith("</style>")) or s.count("<") != 2:
                    raise Full("TAG_STYLE is no longer one <style> block")
            x, y = x[7:-8], y[7:-8]
        kinds |= classify_css(x, y, css_all, rest)
    return kinds


# ---- the release list ----------------------------------------------------------------------------------------------
def classify_releases(old, new):
    import json
    a, b = json.loads(old), json.loads(new)
    if ({k: v for k, v in a.items() if k != "stamps"} != {k: v for k, v in b.items() if k != "stamps"}
            or len(b["stamps"]) != len(a["stamps"]) + 1 or b["stamps"][1:] != a["stamps"]
            or not re.fullmatch(r"[0-9a-f]{10}", b["stamps"][0])):
        raise Full("earlier-releases.json changed other than by one stamp put at the top")
    return set()


# ---- one file ------------------------------------------------------------------------------------------------------
def classify_file(path, status, old, new):
    """(kinds, what) for an allowed change of one file; raises Full. old/new are text, None where absent"""
    if status != "M":
        raise Full({"A": "added", "D": "deleted"}.get(status, "renamed or copied") + ": only changes are allowed")
    if path == "editions/reader.html":
        return classify_markup(old, new), "the reader's markup and CSS"
    if path in CSS_CONSTANTS:
        return classify_generator(path, old, new), "the Analysis CSS"
    if path == "editions/earlier-releases.json":
        return classify_releases(old, new), "the last release listed"
    if path.startswith("tests/evidence/") or (path.endswith(".md") and not path.startswith(("0-data/", ".github/"))
                                             and (not path.startswith("tests/") or path == "tests/README.md")):
        return set(), "a record, not run or served"
    if GENERATED.match(path):
        raise Full("a built file: rerun with --rebuild to check it is the build of the sources")
    if path == "editions/sw.js" or path.startswith("0-data/1830/reader/"):
        raise Full("the offline worker or the reader's books")
    if path.startswith("editions/") and path.endswith(".py"):
        raise Full("generator logic")
    if path.startswith(("0-data/", "editions/")):
        raise Full("data")
    if path.startswith("tests/"):
        raise Full("a test")
    if path.startswith((".github/", "checks/")):
        raise Full("publishing or the commit check")
    raise Full("not classified")


def git(*a, cwd="."):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, check=True).stdout


def show(rev, path):
    try:
        return git("show", f"{rev}:{path}").decode("utf-8")
    except subprocess.CalledProcessError:
        return None
    except UnicodeDecodeError:
        raise Full("not text")


def rebuild_matches(new):
    """build <new> in a temporary worktree; True when the build equals the commit byte for byte"""
    t = Path(tempfile.mkdtemp(prefix="display-only-")) / "wt"
    git("worktree", "add", "--detach", str(t), new)
    try:
        for out in OUTPUT:    # emptied first, so a file the build does not write, or a missing one, shows (CodPipe)
            shutil.rmtree(t / out)
        for script in ("editions/make_1830.py", "editions/make_reader.py"):
            r = subprocess.run([sys.executable, "-X", "utf8", script], cwd=t, capture_output=True, text=True)
            if r.returncode:
                raise Full(f"the rebuild failed at {script}: {(r.stdout + r.stderr).strip().splitlines()[-1:]}")
        left = git("status", "--porcelain", "--untracked-files=all", cwd=t).decode().strip()
        if left:
            raise Full("the built files are not the build of the sources: " + left.splitlines()[0])
        return True
    finally:
        git("worktree", "remove", "--force", str(t))


def classify(old, new, rebuild=False):
    """(verdict lines, display_only, tests)"""
    rows = [l.split("\t") for l in git("diff", "--name-status", "--no-renames", old, new).decode().splitlines() if l]
    lines, kinds, full, built = [], set(), False, []
    for status, path in rows:
        if GENERATED.match(path) and status == "M":
            built.append(path)
            continue
        try:
            k, what = classify_file(path, status, show(old, path), show(new, path))
            kinds |= k
            lines.append(f"ok   {path}: {what}" + (f" ({', '.join(sorted(k))})" if k else ""))
        except Full as e:
            full = True
            lines.append(f"FULL {path}: {e}")
    feeds = [p for _, p in rows if p in FEEDS]    # a source of the build changed: the built files must be its build,
    if built or feeds:                             # changed or not (a source changed and nothing rebuilt is FULL too)
        if not rebuild:
            full = True
            lines.append(f"FULL {len(built)} built files, {len(feeds)} sources of the build: rerun with --rebuild to check "
                         "the built files are the build of the sources")
        elif not full:    # a rebuild is only worth it when everything else may go short
            try:
                rebuild_matches(new)
                lines.append(f"ok   {len(built)} built files: the build of the sources, byte for byte")
            except Full as e:
                full = True
                lines.append(f"FULL built files: {e}")
    tests = BASE_TESTS + (["font-late"] if "spacing" in kinds else [])
    return lines, not full, tests


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__.split("\n\n")[1])
    lines, ok, tests = classify(args[0], args[1], "--rebuild" in argv)
    print("\n".join(lines))
    if ok:
        print("DISPLAY-ONLY: run " + ", ".join(tests) + "; and by hand: " + "; ".join(BY_HAND))
        return 0
    print("FULL: the full run (tests/run.sh)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
