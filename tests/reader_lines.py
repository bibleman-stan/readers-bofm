"""The reader's Lines as built equal the table that applies in each chapter (w454, CodBM): no browser.

    python tests/reader_lines.py <site folder holding text/*.html> [<source folder>, default this repository]

The source folder holds 0-data/1830/text, 0-data/1830/layers and editions/layers.json of the build under test (run.sh
unpacks them from the commit). For every verse of every book page, each <span class="line"> is read as text (tags
dropped, entities read) and compared with the lines the applicable table gives: Stan's in the chapters on his list
("reader": "lines"), the predicted table's in its chapters ("reader": "lines-predicted"), Cola elsewhere. The lines are
cut here from the table and words.tsv, not by the generator's code: a line opens at the last space before a word whose
row has break 1. Verses with no break inside them are counted on their own, so a verse that should be one line is
checked too. The help dialog's example in index.html (the <figure> with data-verse) is checked the same way: its verse
must be in a chapter on Stan's list and its two lines (the caption says two) must be consecutive lines of his table
there, compared without punctuation, since the example shows none, as Lines do by default. Exit 0 only if all 6604 verses are found and every one matches, and the example does.
"""
import html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SITE = Path(sys.argv[1])
SRC = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO
sys.path.insert(0, str(REPO / "editions"))
import make_1830 as m


def rows(path):
    return m.table_rows(path)


layers = json.loads((SRC / "editions/layers.json").read_text(encoding="utf-8"))
books, _ = m.load(SRC / "0-data/1830/text")
words = rows(SRC / "0-data/1830/text/words.tsv")
tables = SRC / "0-data/1830/layers"
source = {}    # chapter "Book N" -> (name, {word: break})
for kind in ("lines-predicted", "lines"):    # Stan's last: his chapters are his
    for v in layers.values():
        if v.get("reader") == kind:
            brk = {r["word"]: r["break"] for r in rows(tables / v["table"])}
            for c in v["chapters"]:
                source[c] = ("Stan" if kind == "lines" else "predicted", brk)
cola = ("Cola", {r["word"]: r["break"] for r in rows(tables / layers["cola"]["table"])})

by_verse = {}
for w in words:
    by_verse.setdefault((w["book"], w["verse"]), []).append(w)


def want(book, ref):
    name, brk = source.get(f"{book} {ref.split(':')[0]}", cola)
    text, ws = books[book][ref], by_verse[(book, ref)]
    at = [0]
    for a, b in zip(ws, ws[1:]):
        if brk[b["word"]] == "1":
            gap = text[int(a["end"]):int(b["start"])]
            at.append(int(a["end"]) + gap.rfind(" ") + 1 if " " in gap else int(b["start"]))
    at.append(len(text))
    return name, [" ".join(text[x:y].replace("--", "\u2014").split()) for x, y in zip(at, at[1:])]


class Page(HTMLParser):
    """{ref: [line texts]} of one book page"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.ref, self.depth, self.num, self.buf = {}, None, 0, False, None

    def handle_starttag(self, tag, attrs):
        cls = (dict(attrs).get("class") or "").split()
        if self.buf is not None:
            self.depth += tag == "span"
        elif tag == "span" and cls == ["line"]:
            self.buf, self.depth = [], 1
        elif tag == "span" and "verse-num" in cls:
            self.num = True

    def handle_endtag(self, tag):
        if self.buf is not None and tag == "span":
            self.depth -= 1
            if not self.depth:
                self.out.setdefault(self.ref, []).append(" ".join("".join(self.buf).split()))
                self.buf = None
        elif self.num and tag == "span":
            self.num = False

    def handle_data(self, data):
        if self.num:
            self.ref = data.strip()
        elif self.buf is not None:
            self.buf.append(data)


count, single, wrong, missing = {}, {}, [], []
for book, verses in books.items():
    page = Page()
    page.feed((SITE / "text" / f"{m.book_id(book)}.html").read_text(encoding="utf-8"))
    for ref in verses:
        name, lines = want(book, ref)
        got = page.out.get(ref)
        if got is None:
            missing.append(f"{book} {ref}")
            continue
        count[name] = count.get(name, 0) + 1
        single[name] = single.get(name, 0) + (len(lines) == 1)
        if got != lines:
            wrong.append((f"{book} {ref}", name, next(((i, g, w) for i, (g, w) in enumerate(zip(got + [""] * 9, lines + [""] * 9)) if g != w), None)))
# the help dialog's example: lines Stan made, as his table gives them
ex_ok = False
idx = (SITE / "index.html").read_text(encoding="utf-8")
fig = re.search(r'<figure class="lines-help-example" data-verse="([^"]+)">(.*?)</figure>', idx, re.S)
if fig:
    book, ref = fig.group(1).rsplit(" ", 1)
    shown = [" ".join(html.unescape(re.sub(r"<[^>]+>", "", x)).split())
             for x in re.findall(r'<div class="ex-line">(.*?)</div>', fig.group(2), re.S)]
    name, lines = want(book, ref)
    bare = lambda x: " ".join(re.sub(r"[^\w\s’'-]", "", x).split())
    shown, lines, n = [bare(x) for x in shown], [bare(x) for x in lines], len(shown)
    ex_ok = name == "Stan" and n == 2 and any(lines[i:i + n] == shown for i in range(len(lines) - n + 1))
    print(f"help example: {book} {ref}, {n} lines, {name}'s table: {'the same' if ex_ok else 'NOT the same'}")
else:
    print("help example: NOT FOUND")
total = sum(count.values())
for name in sorted(count):
    print(f"{name}: {count[name]} verses ({single[name]} with no break inside), lines as the table gives")
print(f"{total} verses compared, {len(wrong)} differ, {len(missing)} not found")
for x in wrong[:10]:
    print("DIFFERS", *x)
for x in missing[:10]:
    print("NOT FOUND", x)
ok = total == 6604 and not wrong and not missing and ex_ok
print("all passed" if ok else "FAILED")
sys.exit(0 if ok else 1)
