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
from pathlib import Path

PINNED = "421c584d69b753ce8014376058dcef08ae79ee57de477392f8d8582675ed2a26"
PARSE_PINNED = "807ee3f54fac8bd5a19bda5afa405a577ac8e0d181dd7cf0f359c019ed40806a"
DATA = Path(__file__).resolve().parents[1] / "0-data" / "1830"
OUT = DATA / "pages"
NOTES_PINNED = "88eb34b4cf479751"
GUIDED = "Royal Skousen's work on the text guided these choices."
REGISTRY = Path(__file__).resolve().parent / "layers.json"
BOOKS = ["1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon", "Mosiah", "Alma", "Helaman",
         "3 Nephi", "4 Nephi", "Mormon", "Ether", "Moroni"]
LABEL = "The text of the first edition (1830), with printing errors corrected, in today's chapters and verses."
MADE = "Made by a computer program from the 1830 text. Not edited by hand."
CSS = """body{font:19px/1.65 Georgia,serif;max-width:38em;margin:0 auto;padding:0 1em 4em;background:#fdfcf9;color:#1f1d1a}
header,.ver,.label{font-family:system-ui,sans-serif;font-size:15px}header{padding:.8em 0 0}
a{color:#1a5a8a}header>a{margin-right:1.2em}.label{color:#666;font-size:14px;padding:.2em 0 .8em;border-bottom:1px solid #ddd}
.ver{position:sticky;top:0;z-index:2;background:#fdfcf9;padding:.5em 0;border-bottom:1px solid #ddd}
.ver a,.ver b{display:inline-block;margin:0 .9em 0 0}p.v,h2{scroll-margin-top:4.3em}
@media(max-width:700px){.ver{white-space:nowrap;overflow-x:auto}p.v,h2{scroll-margin-top:3em}}
nav a{display:inline-block;margin:0 .8em .4em 0}.h{font-style:italic;color:#555;font-size:17px}.nt{font-style:normal;cursor:pointer;color:#b3541e;padding:0 .12em}.nt::after{content:"\\00b0"}.nt.slip{color:#bfb5a6}
.nt.on{background:#f4e3b2}#info{position:fixed;left:0;right:0;bottom:0;padding:.7em 1em;background:#222;color:#fff;z-index:3;
font:15px/1.4 system-ui,sans-serif;display:none}#info a{color:#9fd0ff}.n{color:#999;font-size:.7em;
margin-right:.5em;font-family:system-ui,sans-serif}p{margin:.7em 0}.l{display:block;padding-left:1.6em;text-indent:-1.6em}
@media(prefers-color-scheme:dark){body{background:#161514;color:#ddd8d0}a{color:#8cc2ee}.h,.label{color:#a8a29a}.ver{background:#161514}.ver,.label{border-color:#444}.nt{color:#e0915c}.nt.slip{color:#6f675c}}"""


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
    for name in [f"{b.replace(' ', '_')}.txt" for b in BOOKS] + ["headings.tsv", "words.tsv"]:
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
            "a letter. Royal Skousen's work on the text guided these choices.</p><h2>The versions</h2>",
            f"<p><b>Verses</b><br>{esc(LABEL)}</p>"]
    body += [f"<p><a href=\"{k}/\"><b>{esc(v['name'])}</b></a><br>{esc(v['says'])}"
             + (f"<br>{credit(v)}" if "credit" in v else "") + "</p>" for k, v in layers.items()]
    body.append(f"<p>Each version other than Verses: {MADE[0].lower()}{MADE[1:]}</p>")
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
PLACE_SCRIPT = """<script>var bar=document.querySelector('.ver'),cur=bar.querySelector('b');if(cur)bar.scrollLeft=cur.offsetLeft-16;
document.querySelectorAll('.ver a').forEach(function(a){var base=a.getAttribute('href');
function keep(){var v=null;if(scrollY>0){var all=document.querySelectorAll('p.v');for(var i=0;i<all.length;i++)
if(all[i].getBoundingClientRect().bottom>Math.max(bar.getBoundingClientRect().bottom,0)+8){v=all[i];break}
if(v&&v===all[0]&&v.getBoundingClientRect().top>innerHeight/2)v=null}a.setAttribute('href',v?base+'#'+v.id:base)}
['pointerdown','focus','click','contextmenu'].forEach(function(e){a.addEventListener(e,keep)})})</script>"""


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


def marked(piece, start, notes):
    """the piece of a verse beginning at offset `start`, escaped, with its marks; a mark adds no text to the page"""
    end, out, done = start + len(piece), [], 0
    for pos, after, kind, note in sorted(notes, key=lambda x: (x[0], not x[1])):
        if not (start < pos <= end if after else start <= pos < end):
            continue
        p = pos - start
        if after:    # past the word's own punctuation
            while p < len(piece) and not piece[p].isspace() and not piece[p].isalnum() and piece[p] not in "—-(":
                p += 1
        n = html.escape(note)
        cls = "nt slip" if kind == "letter slip" else "nt"
        out.append(esc(piece[done:p]) + f"<i class=\"{cls}\" role=\"button\" tabindex=\"0\" title=\"{n}\" aria-label=\"{n}\"></i>")
        done = p
    out.append(esc(piece[done:]))
    return "".join(out)


INFO_SCRIPT = """<div id="info"></div><script>(function(){var i=document.getElementById('info');
function show(e){var t=e.target.closest('.nt')||e.target.closest('.w'),o=document.querySelector('.on');if(o)o.classList.remove('on');
if(!t||t===o){if(!e.target.closest('#info'))i.style.display='none';return}e.preventDefault();t.classList.add('on');
i.style.display='block';if(t.classList.contains('nt')){i.textContent=t.title+' ';var a=document.createElement('a');
a.href='__ABOUT__';a.textContent='About these choices';i.appendChild(a)}else i.textContent=t.firstChild.textContent+' \u2014 '+t.title}
document.addEventListener('click',show);document.addEventListener('keydown',function(e){if((e.key==='Enter'||e.key===' ')&&
e.target.classList&&e.target.classList.contains('nt'))show(e)})})()</script>"""


def nav(layers, here, book):
    """the version menu; on a book page each entry opens the same book"""
    up = "../" if here else ""
    out = []
    for key, name in [("", "Verses")] + [(k, v["name"]) for k, v in layers.items()]:
        to = up + (key + "/" if key else "") + book
        out.append(f"<b>{esc(name)}</b>" if key == here else f"<a href=\"{to or './'}\">{esc(name)}</a>")
    return "<div class=\"ver\">" + " ".join(out) + "</div>"


def page(title, body, layers, here, book=""):
    top = "../../" if here else "../"
    note = f"<br>{esc(layers[here]['says'])}<br>{MADE}" if here else ""
    if here and "credit" in layers[here]:
        note += f"<br>{credit(layers[here])}"
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{esc(title)}</title><style>{CSS}</style></head><body>\n"
            f"<header><a href=\"./\">1830: books</a><a href=\"{top}\">Today's edition</a><a href=\"{'../' if here else ''}about.html\">About</a></header>\n{nav(layers, here, book)}\n"
            f"<div class=\"label\">{esc(LABEL)}{note}<br>A mark (\u00b0) shows where this text differs from the 1830 printing; "
            "tap it to see how.</div>\n"
            f"{body}\n</body></html>\n")


def write(books, headings, layers, notes, here, cuts, tags=None):
    out = OUT / here
    out.mkdir(parents=True, exist_ok=True)
    name = f", {layers[here]['name']}" if here else ""
    index = [f"<h1>Book of Mormon, 1830{esc(name)}</h1>"]
    for b, verses in books.items():
        chapters = list(dict.fromkeys(r.split(":")[0] for r in verses))
        index.append(f"<h2><a href=\"{slug(b)}.html\">{b}</a></h2><nav>"
                     + "".join(f"<a href=\"{slug(b)}.html#c{c}\">{c}</a>" for c in chapters) + "</nav>")
        body, seen = [f"<h1>{b}</h1><nav>" + "".join(f"<a href=\"#c{c}\">{c}</a>" for c in chapters) + "</nav>"], None
        for ref, text in verses.items():
            c, v = ref.split(":")
            if c != seen:
                body.append(f"<h2 id=\"c{c}\">{b} {c}</h2>")
                seen = c
            if (b, ref) in headings:
                body.append(f"<p class=\"h\">{esc(headings[b, ref])}</p>")
            mine = notes.get((b, ref), [])
            inner = marked(text, 0, mine)
            if here:
                inner, at = "", 0
                for l in lines_of(text, cuts.get((b, ref), [])):
                    at = text.index(l, at)
                    inner += f"<span class=\"l\">{tagged(text, l, at, tags[b, ref], mine) if tags else marked(l, at, mine)}</span>"
                    at += len(l)
            body.append(f"<p class=\"v\" id=\"v{c}-{v}\"><span class=\"n\">{v}</span>{inner}</p>")
        if (b, "end") in headings:
            body.append(f"<p class=\"h\">{esc(headings[b, 'end'])}</p>")
        if tags:
            body = [TAG_STYLE] + body
        body.append(f"<p class=\"label\">{esc(GUIDED)} <a href=\"{'../' if here else ''}about.html\">About</a></p>")
        if here and "credit" in layers[here]:
            body.append(f"<p class=\"label\">{credit(layers[here])}</p>")
        body.append(INFO_SCRIPT.replace("__ABOUT__", ("../" if here else "") + "about.html"))
        body.append(PLACE_SCRIPT)
        (out / f"{slug(b)}.html").write_text(page(f"{b} (1830{name})", "\n".join(body), layers, here, f"{slug(b)}.html"),
                                             encoding="utf-8", newline="\n")
    (out / "index.html").write_text(page(f"Book of Mormon, 1830{name}", "\n".join(index), layers, here),
                                    encoding="utf-8", newline="\n")
    total = marks = 0
    for b, verses in books.items():
        got = {}
        for c, v, inner in re.findall(r"<p class=\"v\" id=\"v(\d+)-(\d+)\"><span class=\"n\">\d+</span>(.*?)</p>",
                                      (out / f"{slug(b)}.html").read_text(encoding="utf-8")):
            marks += len(re.findall(r"<i class=\"nt", inner))
            inner = re.sub(r"<small>.*?</small>", "", inner).replace("</span><span class=\"l\">", " ")
            inner = re.sub(r"<[^>]*>", "", inner)
            got[f"{c}:{v}"] = html.unescape(inner)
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
        layers[key] = {"table": table, "name": name, "says": says}
        REGISTRY.write_text(json.dumps(layers, indent=1) + "\n", encoding="utf-8", newline="\n")
    assert not args, "arguments are only taken with --add"
    src, tables = DATA / "text", DATA / "layers"
    books, headings = load(src)
    words = table_rows(src / "words.tsv")
    notes = load_notes(DATA / "notes" / "notes-1830.tsv", words)
    write(books, headings, layers, notes, "", {})
    about(layers)
    for key, v in layers.items():
        tags = None
        if v.get("tags"):
            tags = load_parse(DATA / "parse", words)
        write(books, headings, layers, notes, key, breaks_of(tables / v["table"], words), tags)


if __name__ == "__main__":
    main()
