"""Write the site's /1830/ pages from the public 1830 text, and one set of pages for each version of it.

    python editions/make_1830.py
    python editions/make_1830.py --add <slug> <table file> "<name>" "<one sentence>"

Reads 0-data/1830/{text,layers,parse} and writes 0-data/1830/pages, which the site serves at /1830/. The second form
registers a new version (an entry in layers.json; its table goes in layers/) and builds it. A version is the same
pages with each verse divided into lines: a table gives one row per word of the text, and `break` 1 opens a line.

The text is pinned by its manifest's SHA-256. Every verse on every written page is read back and compared with the text
The grammar tags come from the automatic parse, pinned the same way; no hand corrects it.
Where the text differs from the 1830 printing the word carries a mark; 0-data/1830/notes holds the notes (the wiki's
table, pinned). Every verse is read back before the script reports success: exactly on the plain pages, and every letter and mark on the pages with lines.
"""
import csv, hashlib, html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT)]
import compare    # the Compare pages
import build_book    # the reader's word list for Modern, and the per-verse choices that go with it

PINNED = "421c584d69b753ce8014376058dcef08ae79ee57de477392f8d8582675ed2a26"
PARSE_PINNED = "807ee3f54fac8bd5a19bda5afa405a577ac8e0d181dd7cf0f359c019ed40806a"
DATA = Path(__file__).resolve().parents[1] / "0-data" / "1830"
OUT = DATA / "pages"
NOTES_PINNED = "97ad1497"
GUIDED = "Royal Skousen's work on the text guided these choices."
REGISTRY = Path(__file__).resolve().parent / "layers.json"
BOOKS = ["1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon", "Mosiah", "Alma", "Helaman",
         "3 Nephi", "4 Nephi", "Mormon", "Ether", "Moroni"]
LABEL = "The text of the first edition (1830), with printing errors corrected, in today's chapters and verses."
MADE = "Made by a computer program from the 1830 text. Not edited by hand."
# The look is the reader's own (index.html): its colors, typeface, top bar, pill buttons and line spacing; dark unless the
# reader's light mode is on, at the reader's text size
CSS = """:root{color-scheme:dark;--bg:#1c1f24;--bar:rgba(28,31,36,.95);--text:#d4d0c8;--dim:#8899aa;--faint:#556;
--accent:#7cafc2;--border:rgba(255,255,255,.06);--on:#cfe7f1;--num:#666;--size:17px}
html.light{color-scheme:light;--bg:#f5f0e8;--bar:rgba(245,240,232,.95);--text:#3a3630;--dim:#6a7a8a;--faint:#999;
--accent:#3a7a92;--border:rgba(0,0,0,.06);--on:#1f4f61;--num:#948e85}
*{margin:0;padding:0;box-sizing:border-box}html{background:var(--bg)}
body{color:var(--text);font:var(--size)/1.65 Literata,Georgia,serif;letter-spacing:.02em;word-spacing:.06em;
max-width:42em;margin:0 auto;padding:96px 26px 4em}
@media(max-width:600px){body{padding-left:calc(.75em + 26px);padding-right:calc(.75em + 26px)}}
a{color:var(--accent)}header,.ver{position:fixed;left:0;right:0;background:var(--bar);backdrop-filter:blur(16px);
-webkit-backdrop-filter:blur(16px);border-bottom:1px solid var(--border);z-index:2;letter-spacing:0;word-spacing:0}
.bar{max-width:42em;margin:0 auto;display:flex;align-items:center}
header{top:0;height:44px}header .bar{height:43px;padding:0 14px;justify-content:space-between;font-size:.84em;font-weight:600}
header a{text-decoration:none;white-space:nowrap}header .go{font:600 14px system-ui,sans-serif;color:var(--text);
text-decoration:underline;padding:0 8px}
.ver{top:44px}.ver .bar{padding:8px 14px;gap:6px;line-height:1.4}
.list{position:relative;display:flex;gap:6px;overflow-x:auto;min-width:0;scrollbar-width:none}
.ver a,.ver b,.mod{flex:none;white-space:nowrap;text-decoration:none;color:var(--text);background:rgba(124,175,194,.08);
border:1px solid rgba(124,175,194,.25);border-radius:999px;padding:6px 14px;
font:500 13px -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;cursor:pointer}
.ver b,.mod[aria-pressed=true]{background:rgba(124,175,194,.22);border-color:rgba(124,175,194,.55);color:var(--on)}
.sep{flex:none;width:1px;height:18px;background:var(--border)}
.v,h2,.ch{scroll-margin-top:6em}h1{font-weight:400;font-size:1.6em;line-height:1.2;margin:.6em 0 .5em}
h2{font-size:.88em;font-weight:600;color:var(--dim);border-bottom:1px solid var(--border);margin:2.2em 0 1em;padding-bottom:6px}
p{margin:0 0 .8em}.label a{overflow-wrap:anywhere}.label{font-size:.72em;line-height:1.6;color:var(--dim);margin:.6em 0 1.4em}
.ch{font:600 13px system-ui,sans-serif;color:var(--dim);margin-right:.6em}
nav{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 1em}nav a{min-width:3em;text-align:center;text-decoration:none;
border:1px solid var(--border);border-radius:8px;padding:.1em .5em;font-size:.8em}
.h{font-style:italic;opacity:.65;font-size:.9em}
.n{color:var(--num);font-size:.6em;vertical-align:super;margin-right:3px}@media(min-resolution:2dppx){html:not(.light) .n{color:#55585d}}
.l{display:block;line-height:1.45;margin-bottom:1em;padding-left:.75em;text-indent:-.75em}
p.v>.n+.l{margin-top:.2em}p.v>.l:last-child{margin-bottom:0}
u.sw{text-decoration:underline dotted rgba(124,175,194,.55);text-underline-offset:3px}u.sw.q{text-decoration:none}
html.light u.sw{text-decoration-color:rgba(58,122,146,.4)}.aid u.sw{color:#7cafc2;text-decoration:none;cursor:pointer}
html.light .aid u.sw{color:#3a7a92}.aid u.sw.on{background:#f4e3b2;color:#1f1d1a}
.nt{font-style:normal;cursor:pointer;color:#e0915c;padding:0 .12em}.nt::after{content:"\\00b0"}.nt.slip{color:#6f675c}
html.light .nt{color:#b3541e}html.light .nt.slip{color:#bfb5a6}.nt.on,.w.on{background:#f4e3b2;color:#1f1d1a}
#info{position:fixed;left:0;right:0;bottom:0;padding:.7em 1em;background:#22262d;color:#d4d0c8;border-top:1px solid #7cafc2;
z-index:3;font:15px/1.4 system-ui,sans-serif;display:none}#info a{color:#9fd0ff}"""

# before the page is drawn: the reader's light mode and text size
THEME_SCRIPT = """<script>try{var h=document.documentElement;if(localStorage.getItem('bomreader-light')==='1')h.className='light';
var z={small:'15px',medium:'17px',large:'20px'}[localStorage.getItem('bomreader-size')];if(z)h.style.setProperty('--size',z)}
catch(e){}</script>"""

READER = "preview/1830/"    # where the 1830 reader is; the front page once it moves there
# "Reader" goes to the verse being read
BACK_SCRIPT = """<script>(function(){var a=document.querySelector('header .go'),base=a.getAttribute('href'),book=a.getAttribute('data-book');
if(!book)return;function keep(){var v=null;if(scrollY>0){var all=document.querySelectorAll('.v[id]');for(var i=0;i<all.length;i++)
if(all[i].getBoundingClientRect().bottom>document.querySelector('.ver').getBoundingClientRect().bottom+8){v=all[i];break}}a.setAttribute('href',base+'#'+book+(v?'-'+v.id.slice(1):''))}
['pointerdown','touchstart','focus','click','contextmenu'].forEach(function(e){a.addEventListener(e,keep,{passive:true})})})()</script>"""

def esc(text):
    return html.escape(text, quote=False)


def slug(book):
    return book.lower().replace(" ", "-")


def table_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def load(src):
    m = src / "manifest.json"
    assert hashlib.sha256(m.read_bytes()).hexdigest() == PINNED, "not the pinned public text"
    listed = json.loads(m.read_text(encoding="utf-8"))["sha256"]
    for name in [f"{b.replace(' ', '_')}.txt" for b in BOOKS] + ["headings.tsv", "words.tsv", "paragraphs.tsv"]:
        h = listed[name]
        assert hashlib.sha256((src / name).read_bytes()).hexdigest() == h, f"{name} does not match the manifest"
    books = {}
    for b in BOOKS:
        raw = (src / f"{b.replace(' ', '_')}.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
        verses = {}
        for block in raw.strip().split("\n\n"):
            head, _, body = block.strip("\n").partition("\n")
            name, ref = head.rsplit(" ", 1)
            assert name == b and body and "\n" not in body and ref not in verses, head
            verses[ref] = body
        books[b] = verses
    headings = {(r["book"], r["before"]): r["heading"] for r in table_rows(src / "headings.tsv")}
    assert all(b in books and (v in books[b] or v == "end") for b, v in headings), "a heading points at no verse"
    return books, headings


WORDS = {}      # (book, ref) -> [(start, end, word number)]
CHOSEN = {}     # word number -> modern word
WHO = {}        # word number -> "who" / "whom" where "which" means a person (w276; which-who-1830.tsv)
OVERLAID = set()    # words of WHO inside another swap that keeps "which"


def modern_at(pieces, book, ref, text):
    """each line's swaps. They are chosen once on the whole verse and then laid over the lines, so every version reads
    the same however it divides the verse"""
    swaps = mend(modern(book, ref, text), text, 0, WORDS[book, ref], CHOSEN, f"{book_id(book)} {ref}")
    for start, end, n in WORDS[book, ref]:    # "which" of people
        if n not in WHO:
            continue
        new = WHO[n].capitalize() if text[start].isupper() else WHO[n]
        i = next((i for i, s in enumerate(swaps) if s[0] < end and s[1] > start), None)
        if i is None:
            swaps.append((start, end, new, True))
        else:    # already inside a phrase's swap: change the "which" it carries over
            x, y, phrase, quiet = swaps[i]
            changed, k = re.subn(r"(?i)\bwhich\b", new, phrase, count=1)
            if k:
                swaps[i] = (x, y, changed, quiet)
            else:
                OVERLAID.add(n)
    for start, end, n in WORDS[book, ref]:    # a word read one by one, and "shew", where no other swap holds the word
        word = text[start:end]
        new = CHOSEN.get(n) if word.lower() != "exceeding" else None
        if re.fullmatch(r"(?i)shew(n|ed|ing|eth|est)?", word):
            new = word.lower().replace("shew", "show").replace("showeth", "shows").replace("showest", "show")
        if new and new != word.lower() and not any(s[0] < end and s[1] > start for s in swaps):
            swaps.append((start, end, new.capitalize() if word[0].isupper() else new, True))
    swaps.sort()
    spans, at = [], 0
    for piece in pieces:
        at = text.index(piece, at)
        spans.append((at, at + len(piece)))
        at += len(piece)
    out = [[] for _ in pieces]
    for x, y, new, quiet in swaps:
        parts = [(i, max(x, a), min(y, b)) for i, (a, b) in enumerate(spans) if x < b and y > a]
        words, have = new.split(), [len(text[p:q].split()) for _, p, q in parts]
        if len(parts) == 1:
            shares = [new]
        elif len(words) == sum(have):    # word for word
            shares = [" ".join(words[sum(have[:i]):sum(have[:i + 1])]) for i in range(len(parts))]
        else:    # fewer or more words: first to lines that are wholly part of the phrase, so none is left empty
                 # ("Now it came to pass / that" -> "Now" / ""), then to the last ("did / rejoice" -> "" / "rejoiced")
            whole = [j for j, (i, p, q) in enumerate(parts)
                     if not re.search(r"\w", text[spans[i][0]:p] + text[q:spans[i][1]])]
            order = whole + [j for j in reversed(range(len(parts))) if j not in whole]
            to = sorted(order[:len(words)])
            shares = [""] * len(parts)
            for n_, j in enumerate(to):
                shares[j] = words[n_] if j != to[-1] else " ".join(words[n_:])
        for (i, p, q), share in zip(parts, shares):
            a = spans[i][0]
            out[i].append((p - a, q - a, share, quiet))
    for piece, mine in zip(pieces, out):
        left, done = "", 0
        for x, y, new, _ in mine:
            left += piece[done:x] + new
            done = y
        # a line holding only the "that" of "it came to pass / that" closes up, since Modern drops the word everywhere
        if not (left + piece[done:]).strip() and piece.strip(" ,") != "that":
            EMPTIED.add(f"{book_id(book)} {ref}: {piece}")
    return out


def breaks_of(table, words):
    """{(book, ref): [(end of the word before, start of the word that opens a line)]}; the table matches words.tsv"""
    rows = table_rows(table)
    assert len(rows) == len(words), f"{table.name}: {len(rows)} rows for {len(words)} words"
    cuts, last = {}, None
    for r, w in zip(rows, words):
        assert (r["word"], r["book"], r["verse"], r["form"]) == (w["word"], w["book"], w["verse"], w["form"]), \
            f"{table.name}: row {r['word']} is not that word"
        key = (w["book"], w["verse"])
        if last and last[0] == key and r["break"] == "1":
            cuts.setdefault(key, []).append((int(last[1]), int(w["start"])))
        last = (key, w["end"])
    return cuts


def load_paragraphs(path, books):
    """{(book, ref): [offsets in the verse where a paragraph of the 1830 printing opens]}"""
    opens = {}
    for r in table_rows(path):
        text, at = books[r["book"]][r["verse"]], int(r["offset"])
        assert (at == 0) == (r["place"] == "start") and (at == 0 or text[at - 1] in " -\u2014"), \
            f"{r['book']} {r['verse']}: a paragraph opens inside a word"
        opens.setdefault((r["book"], r["verse"]), []).append(at)
    return opens


def lines_of(text, cuts):
    at = [0]
    for prev_end, start in cuts:
        space = text[prev_end:start].rfind(" ")
        at.append(prev_end + space + 1 if space >= 0 else start)
    at.append(len(text))
    out = [text[a:b].strip() for a, b in zip(at, at[1:])]
    assert all(out) and "".join("".join(out).split()) == "".join(text.split()), "lines do not reassemble to the verse"
    return out


CREDIT = ("Corrections to the 1830 printing follow the text-critical work of Royal Skousen where they can also be read "
          "in other public sources.")


def credit(layer):
    """a layer's licence credit, with its addresses as links"""
    if "credit" not in layer:
        return ""
    return re.sub(r"(https://[^\s()]+?)(?=[).\s]|\. |$)(?=\))", r'<a href="\1">\1</a>', esc(layer["credit"]))


def about(layers):
    body = [f"<h1>About the 1830 pages</h1><p>{esc(CREDIT)}</p>",
            "<p>A mark (\u00b0) follows each word where this text differs from the 1830 printing; a paler mark is a slip of "
            "a letter. Royal Skousen's work on the text guided these choices.</p>",
            "<p><b>Modern</b> shows some old words in today's English. Those choices are editorial and are not part of the "
            "text; tap a blue word to see the 1830 wording.</p><h2>The versions</h2>",
            f"<p><a href=\"compare/\"><b>Compare</b></a><br>{esc(compare.SAYS)}</p>",
            f"<p><b>Verses</b><br>{esc(LABEL)}</p>"]
    body.insert(1, "<p>An <i>elementary discourse unit</i> (EDU) is the smallest piece that makes a statement of its "
                   "own.</p>")
    body += [f"<p><a href=\"{k}/\"><b>{esc(v['full'])}</b></a> (on the pages: {esc(v['short'])})<br>{esc(v['says'])}"
             + (f"<br>{credit(v)}" if "credit" in v else "") + "</p>" for k, v in layers.items()]
    body.append(f"<p>Each version other than Verses and Paragraphs: {MADE[0].lower()}{MADE[1:]}</p>")
    (OUT / "about.html").write_text(page("About the 1830 pages", "\n".join(body), layers, ""), encoding="utf-8", newline="\n")


CLASSES = {"ADJ": "adjective", "ADP": "preposition", "ADV": "adverb", "AUX": "auxiliary", "CCONJ": "conjunction",
           "DET": "determiner", "INTJ": "interjection", "NOUN": "noun", "NUM": "number", "PART": "particle",
           "PRON": "pronoun", "PROPN": "name", "SCONJ": "subordinator", "SYM": "symbol", "VERB": "verb", "X": "other",
           "PUNCT": "punctuation"}
RELATIONS = {"root": "main word of the sentence", "nsubj": "subject", "csubj": "clause as subject", "obj": "object",
             "iobj": "indirect object", "obl": "phrase attached to a verb or adjective", "vocative": "person addressed",
             "expl": "filler word", "dislocated": "element set apart", "advcl": "adverbial clause",
             "advmod": "adverb modifier", "discourse": "discourse word", "aux": "auxiliary", "cop": "linking verb",
             "mark": "word introducing a clause", "nmod": "phrase modifying a noun", "appos": "renaming phrase",
             "nummod": "number modifier", "acl": "clause modifying a noun", "amod": "adjective modifier",
             "det": "determiner", "case": "preposition or marker", "conj": "joined item", "cc": "coordinating word",
             "fixed": "part of a fixed phrase", "flat": "part of a name", "compound": "part of a compound",
             "list": "list item", "parataxis": "clause set beside", "orphan": "stranded item", "punct": "punctuation",
             "ccomp": "clause as complement", "xcomp": "complement sharing a subject", "dep": "unclear relation",
             "goeswith": "part of a split word", "reparandum": "corrected start"}
SUBTYPES = {"pass": "passive", "poss": "possessive", "relcl": "relative clause", "prt": "verb particle",
            "tmod": "time", "npmod": "measure", "unmarked": "no preposition", "agent": "agent", "outer": "outer",
            "preconj": "before the pair", "predet": "before the determiner", "desc": "describing"}


def relation(deprel):
    base, _, sub_ = deprel.partition(":")
    return RELATIONS.get(base, base) + (f" ({SUBTYPES.get(sub_, sub_)})" if sub_ else "")


def load_parse(folder, words):
    """{(book, ref): [(start offset of a word's piece, its label, its details)]}, one entry per word of words.tsv"""
    m = folder / "manifest.json"
    assert hashlib.sha256(m.read_bytes()).hexdigest() == PARSE_PINNED, "not the pinned parse"
    info = json.loads(m.read_text(encoding="utf-8"))
    assert info["text_manifest_sha256"] == PINNED and info["hand_corrections"] == 0
    for name, h in info["sha256"].items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == h, f"{name} does not match the manifest"
    verses = {b: json.loads((folder / f"{b.replace(' ', '_')}.json").read_text(encoding="utf-8")) for b in BOOKS}
    tokens = {}
    for b, refs in verses.items():
        for ref, sentences in refs.items():
            got = []
            for sentence in sentences:
                forms = {t[0]: t[5] for t in sentence}
                for i, head, deprel, upos, _lemma, _form, start, end in sentence:
                    if upos != "PUNCT":
                        got.append((start, end, CLASSES[upos], relation(deprel)
                                    + (f" of \u201c{forms[head]}\u201d" if head else "")))
            tokens[b, ref] = got
    tags = {}
    for w in words:
        start, end = int(w["start"]), int(w["end"])
        mine = [t for t in tokens[w["book"], w["verse"]] if t[0] < end and t[1] > start]
        assert mine, f"word {w['word']} has no token"
        label = " + ".join(dict.fromkeys(t[2] for t in mine))
        tags.setdefault((w["book"], w["verse"]), []).append((start, end, label, "; ".join(f"{t[2]}: {t[3]}" for t in mine)))
    return tags


def tagged(text, line, at, tags, notes):
    """the line's words, each with its class under it; `at` is the line's offset in the verse"""
    end = at + len(line)
    words = [t for t in tags if at <= t[0] < end]
    starts = [at]
    for before, w in zip(words, words[1:]):
        space = text[before[1]:w[0]].rfind(" ")
        starts.append(before[1] + space + 1 if space >= 0 else w[0])
    out = []
    for a, b, w in zip(starts, starts[1:] + [end], words):
        piece = text[a:b]
        out.append(f"<b class=\"w\" title=\"{html.escape(w[3])}\">{marked(piece.strip(), a + len(piece) - len(piece.lstrip()), notes)}<small>{w[2]}</small></b>"
                   + (" " if piece.endswith(" ") else ""))
    return "".join(out)


TAG_STYLE = """<style>.w{display:inline-block;font-weight:normal;text-indent:0;text-align:center;vertical-align:top;
line-height:1.25;margin:0 0 .35em;cursor:pointer}.w small{display:block;font:11px system-ui,sans-serif;color:#8a7f70;padding:0 .2em}
.w.on{background:#f4e3b2;color:#1f1d1a}</style>"""



# switching version lands on the verse being read: the first one showing below the row of versions
PLACE_SCRIPT = """<script>var bar=document.querySelector('.ver'),cur=bar.querySelector('b');if(cur)cur.parentNode.scrollLeft=cur.offsetLeft-16;
document.querySelectorAll('.ver a').forEach(function(a){var base=a.getAttribute('href');
function keep(){var v=null;if(scrollY>0){var all=document.querySelectorAll('.v');for(var i=0;i<all.length;i++)
if(all[i].getBoundingClientRect().bottom>Math.max(bar.getBoundingClientRect().bottom,0)+8){v=all[i];break}
if(v&&v===all[0]&&v.getBoundingClientRect().top>innerHeight/2)v=null}a.setAttribute('href',v?base+'#'+v.id:base)}
['pointerdown','focus','click','contextmenu'].forEach(function(e){a.addEventListener(e,keep)})})</script>"""

# on every Analysis page: a control reached by keyboard is brought fully into view, and turning a phone, which reflows the
# page, leaves the verse being read where it was
HOLD_SCRIPT = """<script>(function(){var bar=document.querySelector('.ver'),kept=null,wide=innerWidth;
bar.addEventListener('focusin',function(e){(e.target.closest('label')||e.target).scrollIntoView({block:'nearest',inline:'nearest'})});
function under(){return bar.getBoundingClientRect().bottom+8}
function reading(){if(innerWidth!==wide)return;kept=null;var u=under(),all=document.querySelectorAll('.v[id]');for(var i=0;i<all.length;i++){
var r=all[i].getBoundingClientRect();if(r.bottom>u){kept={id:all[i].id,top:r.top,part:r.top<u?(u-r.top)/r.height:0};break}}}
addEventListener('scroll',reading,{passive:true});addEventListener('resize',function(){if(innerWidth===wide)return;wide=innerWidth;
var v=kept&&scrollY>0&&document.getElementById(kept.id);if(v){var r=v.getBoundingClientRect();
scrollBy(0,r.top-(kept.part?under()-kept.part*r.height:kept.top))}reading()})})()</script>"""


def load_notes(path, words):
    """{(book, ref): [(offset, goes after the word, kind, note)]}; each row is checked against the text's words"""
    assert hashlib.sha256(path.read_bytes()).hexdigest().startswith(NOTES_PINNED), "not the pinned notes table"
    at = {}
    for w in words:
        at.setdefault((w["book"], w["verse"]), []).append((int(w["start"]), int(w["end"]), w["form"]))
    notes = {}
    for r in table_rows(path):
        key, n, k = (r["book"], r["verse"]), int(r["n"]), int(r["words"])
        v = at[key]
        if k:
            mine = v[n - 1:n - 1 + k]
            assert len(mine) == k and " ".join(m[2] for m in mine) == r["this text"], f"note at {key} word {n}: other words"
            pos, after = mine[-1][1], True
        else:
            pos, after = (v[n - 1][0], False) if n <= len(v) else (v[-1][1], True)
        note = r["note"]
        if k > 6:    # the mark sits after a long stretch: say which words the note means
            note += f" The words: \u201c{r['this text']}\u201d"
        notes.setdefault(key, []).append((pos, after, r["kind"], note))
    return notes


class _Swaps(HTMLParser):
    """the visible text of a built line, and [(from, to, modern, quiet)] for its swapped words"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.open, self.swaps = "", [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "span":
            cls = a.get("class") or ""
            self.open.append((len(self.text), a["data-mod"], "swap-quiet" in cls) if "data-mod" in a else None)

    def handle_endtag(self, tag):
        if tag == "span":
            top = self.open.pop()
            if top:
                self.swaps.append((top[0], len(self.text), top[1], top[2]))

    def handle_data(self, data):
        self.text += data


SWAP_LIST = build_book.build_swap_list()
_MODERN = {}    # (verse key, line) -> swaps: the versions share many lines


EMPTIED = set()    # lines that Modern would leave with no words
UNFIT = {}    # verse key -> words the -eth table lists that the 1830 wording does not have; they keep the general swap


def eth_plural(lines, key):
    """build_book's plural -eth marks, row by row, leaving out a row the 1830 wording of the verse cannot take"""
    entry = build_book._eth_plural().get(key)
    if not entry:
        return lines
    rows = []
    for row in entry["verbs"]:
        try:
            build_book.mark_eth_plural(lines, key, {key: {"verbs": [row]}})
            rows.append(row)
        except ValueError:
            UNFIT.setdefault(key, set()).add(row[0])
    return build_book.mark_eth_plural(lines, key, {key: {"verbs": rows}}) if rows else lines


# Choices for the 1830 wording that the reader's list does not make: "exceeding" by what it modifies, and the plural
# "hath" / "doth" and other -eth verbs read one by one, and the verbs told in the past ("he saith unto me" in a story is
# "he said to me"; "saith the Lord" stays "says") (modern-1830.tsv: word number in words.tsv, verse, form, modern)
SKIPPED = {}    # table name -> verse keys whose entry was made on other wording and is not applied


def old_verses(src_books):
    """{verse key: text} of the edition the per-verse tables were made on"""
    out = {}
    for line in (ROOT / "booklist.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        bid, path = line.split()[:2]
        for v in build_book.parse_verses(ROOT / path):
            out[f"{bid} {v['chapter']}:{v['verse']}"] = " ".join(v["lines"])
    return out


def same_count(old, new, pattern):
    return len(re.findall(pattern, old, re.I)) == len(re.findall(pattern, new, re.I))


def fit_tables(books):
    """a per-verse entry names a word by its position among like words: keep it only where that count is unchanged"""
    b, old = build_book, old_verses(books)
    new = {f"{book_id(bk)} {ref}": t for bk, vs in books.items() for ref, t in vs.items()}
    word = lambda w: rf"\b{re.escape(w)}\b"

    def keep(name, table, ok):
        out = {}
        for key, val in table.items():
            got = ok(key, val)
            if got != val:
                SKIPPED.setdefault(name, []).append(key)
            if got:
                out[key] = got
        return out

    fits = lambda key, pat: key in old and key in new and same_count(old[key], new[key], pat)
    b._SUFFER_PERM = keep("suffer", b._suffer_perm(),
                          lambda k, v: v if fits(k, r"\b(?:suffer|suffered|suffereth)\b") else None)
    b._DID_CHAIN = keep("did-chain", b._did_chain(), lambda k, v: [e for e in v if fits(k, word(e["form"]))])
    b._RESUMPTIVE = keep("resumptive that", b._RESUMPTIVE, lambda k, v: v if fits(k, word("that")) else None)
    b._ETH_PL = keep("plural -eth", b._eth_plural(),
                     lambda k, v: dict(v, verbs=r) if (r := [x for x in v["verbs"] if fits(k, word(x[0]))]) else None)


def book_id(book):
    return "words-of-mormon" if book == "Words of Mormon" else book.lower().replace(" ", "")


def mend(swaps, line, at, where, chosen, key):
    """apply the 1830 choices to one line's swaps; `at` is the line's offset in the verse, `where` the verse's words"""
    out = []
    for x, y, new, quiet in swaps:
        orig = line[x:y]
        first = orig.split(" ")[0].lower()
        n = next((n for start, end, n in where if start <= at + x < end), None)
        pick = chosen.get(n)
        if first == "exceeding" and " " not in orig:
            if pick is None:
                continue
            new = pick.capitalize() if orig[0].isupper() else pick
        elif orig.lower() == "an exceeding":    # decided by what "exceeding" modifies
            pick2 = chosen.get(next((n for start, end, n in where if start <= at + x + 3 < end), None))
            if pick2 is None:
                continue
            new = ("An " if orig[0] == "A" else "an ") + pick2 if pick2 == "exceedingly" else new
        elif pick == "have" and first == "hath":
            new = re.sub(r"(?i)^has\b", lambda m: "Have" if m[0][0] == "H" else "have", new)
        elif pick == "do" and first == "doth":
            new = "do" if orig.lower() == "doth" else orig.split(" ", 1)[1]
        elif pick and first == "art":
            new = pick
        elif pick == "had" and first == "hath":    # told in the past
            new = re.sub(r"(?i)^(has|have)\b", lambda m: "Had" if m[0][0] == "H" else "had", new)
        elif pick and first in ("come", "wist"):    # a command, or a verb after "shall", taken for the past
            new = pick
        elif pick == "dare":    # "durst" where the speaker means the present
            new = re.sub(r"\bdared\b", "dare", new)
        elif pick and first == "do":    # "do bear record" told in the past: one word for both
            rest = re.match(r" [a-z]+", line[y:]) if orig.lower() == "do" else None
            new, y = pick, y + (rest.end() if rest else 0)
        elif pick and first.endswith(("eth", "ith")) and first != "hath":    # a plural subject: the verb read one by one
            new = " ".join([pick.capitalize() if orig[0].isupper() else pick, *new.split()[1:]])
        new = new.replace("moultened", "melted").replace("harrass", "harass")
        new = new.replace("haves", "have").replace("shew", "show").replace("Shew", "Show")
        if first == "hence" and line[y:].lstrip().startswith("forth"):
            continue
        # a command drops its pronoun ("repent ye" -> "repent"), but not where a helping verb follows: there the pronoun
        # is the next clause's subject ("except ye repent ye can", "which ye say ye have sent")
        if (re.search(r" (ye|thou) ?$", orig, re.I) and not re.search(r"\b(you|ye|thou)\b", new, re.I)
                and re.match(r"\s*(can|shall|will|may|must|should|would|could|might|have|hast|hath)\b", line[y:])):
            new = new.rstrip() + " you" + (" " if orig.endswith(" ") else "")
        # nor where the pronoun is joined to another ("get thou and this people")
        if re.search(r" (ye|thou)$", orig, re.I) and not re.search(r"\byou\b", new) and re.match(r" and (this|thy|your|all)\b", line[y:]):
            new += " you"
        new = re.sub(r"\bunto\b", "to", new)
        if key == "mosiah 12:27" and first == "teachest":
            new = "do you teach"
        elif key == "mosiah 12:27" and first == "thou":
            new = ""
        # a swap never carries the space at its edge: a line may break right there ("repent you / can")
        while orig[-1:] == " " == new[-1:]:
            orig, new, y = orig[:-1], new[:-1], y - 1
        if new != orig:
            out.append((x, y, new, quiet))
    return out


def modern(book, ref, text):
    """the reader's swaps for a whole verse, as offsets in its text"""
    key = f"{book_id(book)} {ref}"
    seen = _MODERN.get(key)
    if seen is None:
        b = build_book
        marked_ = b.mark_resumptive_that(b._fix_double_that([text]), key)
        marked_ = b.mark_echo(eth_plural(b.mark_compare_like(b.mark_did_chain(b.mark_suffer(marked_, key), key)), key))
        marked_ = b.mark_confound(marked_, key)
        assert len(marked_) == 1
        h = _Swaps()
        h.feed(b.process_line(marked_[0], SWAP_LIST, chapter_num=int(ref.split(":")[0])))
        h.close()
        assert h.text == text.replace("--", "\u2014"), f"{key}: the swap list changed the text: {h.text!r}"
        dashes = [m.start() - i for i, m in enumerate(re.finditer("--", text))]    # where each sits in h.text
        back = lambda p: p + sum(d < p for d in dashes)
        seen = _MODERN[key] = [(back(x), back(y), new, quiet) for x, y, new, quiet in h.swaps]
    return seen


def marked(piece, start, notes, swaps=()):
    """the piece of a verse beginning at offset `start`, escaped, with its marks; a mark adds no text to the page"""
    end, events = start + len(piece), []    # (position, order, markup): at one place close, then mark, then open
    for pos, after, kind, note in sorted(notes, key=lambda x: (x[0], not x[1])):
        if not (start < pos <= end if after else start <= pos < end):
            continue
        p = pos - start
        if after:    # past the word's own punctuation
            while p < len(piece) and not piece[p].isspace() and not piece[p].isalnum() and piece[p] not in "—-(":
                p += 1
        n = html.escape(note)
        cls = "nt slip" if kind == "letter slip" else "nt"
        events.append((p, 1, f"<i class=\"{cls}\" role=\"button\" tabindex=\"0\" title=\"{n}\" aria-label=\"{n}\"></i>"))
    for x, y, new, quiet in swaps:    # offsets within this piece
        events.append((x, 2, f"<u class=\"sw{' q' if quiet else ''}\" data-m=\"{html.escape(new)}\">"))
        events.append((y, 0, "</u>"))
    out, done = [], 0
    for p, _, markup in sorted(events, key=lambda e: (e[0], e[1])):
        out.append(esc(piece[done:p]) + markup)
        done = p
    out.append(esc(piece[done:]))
    return "".join(out)


# Modern words: swap each marked word's text, keeping any difference mark inside it and the reader's place
MODERN_SCRIPT = """<script>(function(){var btn=document.querySelector('.mod'),on=false;if(!btn)return;
function set(v){var all=document.querySelectorAll('.v'),first=null,top=0;for(var i=0;i<all.length;i++)
if(all[i].getBoundingClientRect().bottom>108){first=all[i];top=first.getBoundingClientRect().top;break}
on=v;document.querySelectorAll('.sw').forEach(function(u){var keep=[].slice.call(u.querySelectorAll('.nt'));
if(!u.hasAttribute('data-o'))u.setAttribute('data-o',u.textContent);u.textContent=v?u.getAttribute('data-m'):u.getAttribute('data-o');
keep.forEach(function(n){u.appendChild(n)})});document.body.classList.toggle('aid',v);btn.setAttribute('aria-pressed',v);
if(first&&scrollY>0)scrollBy(0,first.getBoundingClientRect().top-top)}
btn.addEventListener('click',function(){set(!on);try{localStorage.setItem('bomreader-modern',on?'1':'0')}catch(e){}});
try{if(localStorage.getItem('bomreader-modern')==='1')set(true)}catch(e){}
window.addEventListener('pageshow',function(e){if(e.persisted){var w=false;try{w=localStorage.getItem('bomreader-modern')==='1'}
catch(x){}if(w!==on)set(w)}})})()</script>"""


INFO_SCRIPT = """<div id="info"></div><script>(function(){var i=document.getElementById('info');
function show(e){var t=e.target.closest('.nt')||e.target.closest('.aid .sw')||e.target.closest('.w'),o=document.querySelector('.on');if(o)o.classList.remove('on');
if(!t||t===o){if(!e.target.closest('#info'))i.style.display='none';return}e.preventDefault();t.classList.add('on');
i.style.display='block';if(t.classList.contains('nt')){i.textContent=t.title+' ';var a=document.createElement('a');
a.href='__ABOUT__';a.textContent='About these choices';i.appendChild(a)}else if(t.classList.contains('sw'))
i.textContent='1830: \\u201c'+t.getAttribute('data-o')+'\\u201d';else i.textContent=t.firstChild.textContent+' \u2014 '+t.title}
document.addEventListener('click',show);document.addEventListener('keydown',function(e){if((e.key==='Enter'||e.key===' ')&&
e.target.classList&&e.target.classList.contains('nt'))show(e)})})()</script>"""


def nav(layers, here, book):
    """the version buttons; on a book page each one opens the same book"""
    up = "../" if here else ""
    out = []
    for key, name in [("compare", "Compare"), ("", "Verses")] + [(k, v["short"]) for k, v in layers.items() if k != "compare"]:
        to = up + (key + "/" if key else "") + book
        out.append(f"<b>{esc(name)}</b>" if key == here else f"<a href=\"{to or './'}\">{esc(name)}</a>")
    button = ("<button class=\"mod\" type=\"button\" aria-pressed=\"false\">Modern</button><span class=\"sep\"></span>"
              if book and not layers.get(here, {}).get("tags") else "")
    return "<div class=\"ver\"><div class=\"bar\">" + button + "<div class=\"list\">" + " ".join(out) + "</div></div></div>"


def page(title, body, layers, here, book="", bar=""):
    top = "../../" if here else "../"
    note = (f"<br>{esc(layers[here]['says'])}" + ("" if layers[here].get("paragraphs") else f"<br>{MADE}")) if here else ""
    if here and "credit" in layers[here]:
        note += f"<br>{credit(layers[here])}"
    name = book[:-5]    # "1-nephi.html" -> the reader's "1nephi"
    bid = name if name == "words-of-mormon" else name.replace("-", "")
    books_link = ("<a href=\"./\">\u2039 " + esc(next(b for b in BOOKS if slug(b) == name)) + "</a>"
                  if book else "<a href=\"./\">Books</a>")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{esc(title)}</title>"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Literata:ital,opsz,wght@0,7..72,400;"
            "0,7..72,600;1,7..72,400&amp;display=swap\">"
            f"<style>{CSS}</style>{THEME_SCRIPT}</head><body>\n"
            f"<header><div class=\"bar\">{books_link}<span><a href=\"{'../' if here else ''}about.html\">About</a> "
            f"<a class=\"go\" href=\"{top}{READER}\" data-book=\"{bid}\">Reader</a></span></div></header>\n"
            f"{bar or nav(layers, here, book)}\n"
            f"<div class=\"label\">{esc(LABEL)}{note}<br>A mark (\u00b0) shows where this text differs from the 1830 "
            "printing; tap it to see how.</div>\n"
            f"{body}\n{BACK_SCRIPT}</body></html>\n")


def intro(here, layers):
    return f"<h1>Book of Mormon, 1830{esc(', ' + layers[here]['full'] if here else '')}</h1>"


def chapter_list(book, chapters):
    """one book on a version's first page"""
    return (f"<h2><a href=\"{slug(book)}.html\">{book}</a></h2><nav>"
            + "".join(f"<a href=\"{slug(book)}.html#c{c}\">{c}</a>" for c in chapters) + "</nav>")


def write(books, headings, layers, notes, here, cuts, tags=None, paragraphs=None):
    out = OUT / here
    out.mkdir(parents=True, exist_ok=True)
    name = f", {layers[here]['full']}" if here else ""
    index = [intro(here, layers)]
    for b, verses in books.items():
        chapters = list(dict.fromkeys(r.split(":")[0] for r in verses))
        index.append(chapter_list(b, chapters))
        body, seen = [f"<h1>{b}</h1><nav>" + "".join(f"<a href=\"#c{c}\">{c}</a>" for c in chapters) + "</nav>"], None
        run = []    # the paragraph being filled, on the Paragraphs pages

        def close():
            if run:
                body.append("<p>" + " ".join(run) + "</p>")
                run.clear()

        for ref, text in verses.items():
            c, v = ref.split(":")
            # today's chapter may begin inside a paragraph of 1830: then its number goes in the running paragraph
            inside = (c != seen and run and (b, ref) not in headings and 0 not in paragraphs.get((b, ref), [])
                      if paragraphs is not None else False)
            if (c != seen and not inside) or (b, ref) in headings:
                close()
            if c != seen:
                if inside:
                    run.append(f"<b class=\"ch\" id=\"c{c}\">Chapter {c}</b>")
                else:
                    body.append(f"<h2 id=\"c{c}\">{b} {c}</h2>")
                seen = c
            if (b, ref) in headings:
                body.append(f"<p class=\"h\">{esc(headings[b, ref])}</p>")
            mine = notes.get((b, ref), [])
            if paragraphs is not None:
                starts = paragraphs.get((b, ref), [])
                edges = sorted({0, len(text), *starts})
                pieces = [text[x:y].rstrip() for x, y in zip(edges, edges[1:])]
                for x, piece, sw in zip(edges, pieces, modern_at(pieces, b, ref, text)):
                    if x in starts:
                        close()
                    head = f"id=\"v{c}-{v}\"><span class=\"n\">{c}:{v}</span>" if x == 0 else f"data-more=\"{c}-{v}\">"
                    run.append(f"<span class=\"v\" {head}{marked(piece, x, mine, sw)}</span>")
                continue
            inner = marked(text, 0, mine, modern_at([text], b, ref, text)[0])
            if here:
                inner, at = "", 0
                pieces = lines_of(text, cuts.get((b, ref), []))
                swaps = [None] * len(pieces) if tags else modern_at(pieces, b, ref, text)
                for l, sw in zip(pieces, swaps):
                    at = text.index(l, at)
                    inner += f"<span class=\"l\">{tagged(text, l, at, tags[b, ref], mine) if tags else marked(l, at, mine, sw)}</span>"
                    at += len(l)
            body.append(f"<p class=\"v\" id=\"v{c}-{v}\"><span class=\"n\">{c}:{v}</span>{inner}</p>")
        close()
        if (b, "end") in headings:
            body.append(f"<p class=\"h\">{esc(headings[b, 'end'])}</p>")
        if tags:
            body = [TAG_STYLE] + body
        body.append(f"<p class=\"label\">{esc(GUIDED)} <a href=\"{'../' if here else ''}about.html\">About</a></p>")
        if here and "credit" in layers[here]:
            body.append(f"<p class=\"label\">{credit(layers[here])}</p>")
        body.append(INFO_SCRIPT.replace("__ABOUT__", ("../" if here else "") + "about.html"))
        body.append(MODERN_SCRIPT)
        body.append(PLACE_SCRIPT)
        body.append(HOLD_SCRIPT)
        (out / f"{slug(b)}.html").write_text(page(f"{b} (1830{name})", "\n".join(body), layers, here, f"{slug(b)}.html"),
                                             encoding="utf-8", newline="\n")
    (out / "index.html").write_text(page(f"Book of Mormon, 1830{name}", "\n".join(index), layers, here),
                                    encoding="utf-8", newline="\n")
    total = marks = 0
    for b, verses in books.items():
        got = {}
        written = (out / f"{slug(b)}.html").read_text(encoding="utf-8")
        if paragraphs is None:
            found = re.findall(r"<p class=\"v\" id=\"v(\d+)-(\d+)\"><span class=\"n\">[\d:]+</span>(.*?)</p>", written)
        else:
            found = [(c or c2, v or v2, inner) for c, v, c2, v2, inner in re.findall(
                r"<span class=\"v\" (?:id=\"v(\d+)-(\d+)\"><span class=\"n\">[\d:]+</span>|data-more=\"(\d+)-(\d+)\">)(.*?)</span>",
                written)]
            opened = {(c or c2, v or v2, bool(c2)) for c, v, c2, v2 in re.findall(
                r"<p><span class=\"v\" (?:id=\"v(\d+)-(\d+)\"|data-more=\"(\d+)-(\d+)\")", written)}
            want = {(*ref.split(":"), x > 0) for (book, ref), starts in paragraphs.items() if book == b for x in starts}
            want |= {(*ref.split(":"), False) for book, ref in headings if book == b and ref != "end"}
            assert opened == want, f"{b}: paragraphs open elsewhere than in 1830: {sorted(opened ^ want)[:5]}"
        for c, v, inner in found:
            marks += len(re.findall(r"<i class=\"nt", inner))
            inner = re.sub(r"<small>.*?</small>", "", inner).replace("</span><span class=\"l\">", " ")
            inner = re.sub(r"<[^>]*>", "", inner)
            ref = f"{c}:{v}"
            got[ref] = got[ref] + " " + html.unescape(inner) if ref in got else html.unescape(inner)
        assert got.keys() == verses.keys(), b
        for ref, text in verses.items():
            if here:    # a line may end at "--", where the text has no space
                assert "".join(got[ref].split()) == "".join(text.split()), f"{b} {ref}"
            else:
                assert got[ref] == text, f"{b} {ref}"
        total += len(got)
    assert total == 6604, total
    assert marks == sum(map(len, notes.values())), f"{here or 'verses'}: {marks} marks on the pages"
    n = sum(len(x) for x in cuts.values()) + total
    print(f"{here or 'verses'}: {total} verses read back equal to the text" + (f", {n} lines" if here else ""))


def main():
    args = sys.argv[1:]
    layers = json.loads(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.exists() else {}
    if "--add" in args:
        i = args.index("--add")
        key, table, name, says = args[i + 1:i + 5]
        args = args[:i]
        layers[key] = {"table": table, "short": name, "full": name, "says": says}
        REGISTRY.write_text(json.dumps(layers, indent=1) + "\n", encoding="utf-8", newline="\n")
    assert not args, "arguments are only taken with --add"
    src, tables = DATA / "text", DATA / "layers"
    books, headings = load(src)
    words = table_rows(src / "words.tsv")
    notes = load_notes(DATA / "notes" / "notes-1830.tsv", words)
    for w in words:
        WORDS.setdefault((w["book"], w["verse"]), []).append((int(w["start"]), int(w["end"]), int(w["word"])))
    forms = {int(w["word"]): w for w in words}
    for r in table_rows(Path(__file__).resolve().parent / "modern-1830.tsv"):
        w = forms[int(r["word"])]
        assert (f"{w['book']} {w['verse']}", w["form"].lower()) == (r["verse"], r["form"]), f"modern-1830.tsv: {r['word']}"
        CHOSEN[int(r["word"])] = r["modern"]
    for r in table_rows(Path(__file__).resolve().parent / "which-who-1830.tsv"):
        w = forms[int(r["word"])]
        assert (f"{w['book']} {w['verse']}", w["form"].lower()) == (r["verse"], "which"), f"which-who-1830.tsv: {r['word']}"
        WHO[int(r["word"])] = r["modern"]
    fit_tables(books)
    write(books, headings, layers, notes, "", {})
    about(layers)
    compare.write(sys.modules[__name__], books, headings, layers, notes, words)
    for key, v in layers.items():
        if v.get("paragraphs"):
            write(books, headings, layers, notes, key, {}, paragraphs=load_paragraphs(src / v["table"], books))
            continue
        tags = None
        if v.get("tags"):
            tags = load_parse(DATA / "parse", words)
        write(books, headings, layers, notes, key, breaks_of(tables / v["table"], words), tags)


if __name__ == "__main__":
    main()
    if OVERLAID:
        print(f"which/who: {len(OVERLAID)} word(s) inside another swap, left as it reads: {sorted(OVERLAID)}")
    for name, keys in sorted(SKIPPED.items()):
        print(f"{name} table: not applied in {len(keys)} verse(s) of other wording: {', '.join(sorted(keys))}")
    assert not EMPTIED, f"Modern leaves a line empty: {sorted(EMPTIED)[:10]}"
    used = {w.lower() for seen in _MODERN.values() for s_ in seen for w in re.findall(r"[A-Za-z]+", s_[2])}
    (Path(sys.argv[0]).resolve().parent / "modern-words.txt").write_text("\n".join(sorted(used)) + "\n", encoding="utf-8")
