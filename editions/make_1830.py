"""Write the site's /1830/ pages from the public 1830 text, and one set of pages for each version of it.

    python editions/make_1830.py <folder of the public text> [<folder of the break tables>]
    python editions/make_1830.py <text> <tables> --add <slug> <table file> "<name>" "<one sentence>"

The second form registers a new version (an entry in layers.json) and builds it. A version is the same pages with each
verse divided into lines: a table gives one row per word of the text, and `break` 1 opens a line at that word.

The text is pinned by its manifest's SHA-256. Every verse on every written page is read back and compared with the text
before the script reports success: exactly on the plain pages, and every letter and mark on the pages with lines.
"""
import csv, hashlib, html, json, re, sys
from pathlib import Path

PINNED = "421c584d69b753ce8014376058dcef08ae79ee57de477392f8d8582675ed2a26"
OUT = Path(__file__).resolve().parents[1] / "1830"
REGISTRY = Path(__file__).resolve().parent / "layers.json"
BOOKS = ["1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon", "Mosiah", "Alma", "Helaman",
         "3 Nephi", "4 Nephi", "Mormon", "Ether", "Moroni"]
LABEL = "The text of the first edition (1830), with printing errors corrected, in today's chapters and verses."
MADE = "Made by a computer program from the 1830 text. Not edited by hand."
CSS = """body{font:19px/1.65 Georgia,serif;max-width:38em;margin:0 auto;padding:0 1em 4em;background:#fdfcf9;color:#1f1d1a}
header{font-family:system-ui,sans-serif;font-size:15px;padding:.8em 0;border-bottom:1px solid #ddd}
a{color:#1a5a8a}header>a{margin-right:1.2em}.label{color:#666;font-size:14px;margin:.4em 0 0}
.ver{margin:.5em 0 0}.ver a,.ver b{display:inline-block;margin:0 .9em .2em 0}
nav a{display:inline-block;margin:0 .8em .4em 0}.h{font-style:italic;color:#555;font-size:17px}.n{color:#999;font-size:.7em;
margin-right:.5em;font-family:system-ui,sans-serif}p{margin:.7em 0}.l{display:block;padding-left:1.6em;text-indent:-1.6em}
@media(prefers-color-scheme:dark){body{background:#161514;color:#ddd8d0}a{color:#8cc2ee}.h,.label{color:#a8a29a}header{border-color:#444}}"""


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
    for name, h in json.loads(m.read_text(encoding="utf-8"))["sha256"].items():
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


def about(layers):
    body = [f"<h1>About the 1830 pages</h1><p>{esc(CREDIT)}</p><h2>The versions</h2>",
            f"<p><b>Verses</b><br>{esc(LABEL)}</p>"]
    body += [f"<p><a href=\"{k}/\"><b>{esc(v['name'])}</b></a><br>{esc(v['says'])}</p>" for k, v in layers.items()]
    body.append(f"<p>Each version other than Verses: {MADE[0].lower()}{MADE[1:]}</p>")
    (OUT / "about.html").write_text(page("About the 1830 pages", "\n".join(body), layers, ""), encoding="utf-8", newline="\n")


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
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{esc(title)}</title><style>{CSS}</style></head><body>\n"
            f"<header><a href=\"./\">1830: books</a><a href=\"{top}\">Today's edition</a><a href=\"{'../' if here else ''}about.html\">About</a>{nav(layers, here, book)}"
            f"<div class=\"label\">{esc(LABEL)}{note}<br>Corrections to the 1830 printing are being listed.</div></header>\n"
            f"{body}\n</body></html>\n")


def write(books, headings, layers, here, cuts):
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
            inner = ("".join(f"<span class=\"l\">{esc(l)}</span>" for l in lines_of(text, cuts.get((b, ref), [])))
                     if here else esc(text))
            body.append(f"<p class=\"v\" id=\"v{c}-{v}\"><span class=\"n\">{v}</span>{inner}</p>")
        if (b, "end") in headings:
            body.append(f"<p class=\"h\">{esc(headings[b, 'end'])}</p>")
        (out / f"{slug(b)}.html").write_text(page(f"{b} (1830{name})", "\n".join(body), layers, here, f"{slug(b)}.html"),
                                             encoding="utf-8", newline="\n")
    (out / "index.html").write_text(page(f"Book of Mormon, 1830{name}", "\n".join(index), layers, here),
                                    encoding="utf-8", newline="\n")
    total = 0
    for b, verses in books.items():
        got = {}
        for c, v, inner in re.findall(r"<p class=\"v\" id=\"v(\d+)-(\d+)\"><span class=\"n\">\d+</span>(.*?)</p>",
                                      (out / f"{slug(b)}.html").read_text(encoding="utf-8")):
            inner = inner.replace("</span><span class=\"l\">", " ").replace("<span class=\"l\">", "").replace("</span>", "")
            got[f"{c}:{v}"] = html.unescape(inner)
        assert got.keys() == verses.keys(), b
        for ref, text in verses.items():
            if here:    # a line may end at "--", where the text has no space
                assert "".join(got[ref].split()) == "".join(text.split()), f"{b} {ref}"
            else:
                assert got[ref] == text, f"{b} {ref}"
        total += len(got)
    assert total == 6604, total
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
    src = Path(args[0])
    books, headings = load(src)
    tables = Path(args[1]) if len(args) > 1 else None
    assert tables or not layers, "give the folder of the break tables"
    write(books, headings, layers, "", {})
    about(layers)
    words = table_rows(src / "words.tsv") if layers else []
    for key, v in layers.items():
        write(books, headings, layers, key, breaks_of(tables / v["table"], words))


if __name__ == "__main__":
    main()
