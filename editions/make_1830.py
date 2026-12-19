"""Write the site's /1830/ pages from the public 1830 text: one verse per paragraph, the 1830 chapter headings.

    python editions/make_1830.py <folder of the public text>

The text is pinned by its manifest's SHA-256. Every verse on the written pages is read back and compared with the text,
character for character, before the script reports success.
"""
import csv, hashlib, html, json, re, sys
from pathlib import Path

PINNED = "421c584d69b753ce8014376058dcef08ae79ee57de477392f8d8582675ed2a26"
OUT = Path(__file__).resolve().parents[1] / "1830"
BOOKS = ["1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon", "Mosiah", "Alma", "Helaman",
         "3 Nephi", "4 Nephi", "Mormon", "Ether", "Moroni"]
LABEL = "The text of the first edition (1830), with printing errors corrected, in today's chapters and verses."
CSS = """body{font:19px/1.65 Georgia,serif;max-width:38em;margin:0 auto;padding:0 1em 4em;background:#fdfcf9;color:#1f1d1a}
header{font-family:system-ui,sans-serif;font-size:15px;padding:.8em 0;border-bottom:1px solid #ddd}
a{color:#1a5a8a}header a{margin-right:1.2em}.label{color:#666;font-size:14px;margin:.4em 0 0}
nav a{display:inline-block;margin:0 .8em .4em 0}.h{font-style:italic;color:#555;font-size:17px}.n{color:#999;font-size:.7em;
margin-right:.5em;font-family:system-ui,sans-serif}p{margin:.7em 0}
@media(prefers-color-scheme:dark){body{background:#161514;color:#ddd8d0}a{color:#8cc2ee}.h,.label{color:#a8a29a}header{border-color:#444}}"""


def slug(book):
    return book.lower().replace(" ", "-")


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
    with (src / "headings.tsv").open(encoding="utf-8", newline="") as f:
        headings = {(r["book"], r["before"]): r["heading"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}
    assert all(b in books and (v in books[b] or v == "end") for b, v in headings), "a heading points at no verse"
    return books, headings


def page(title, body):
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{title}</title><style>{CSS}</style></head><body>\n"
            "<header><a href=\"./\">1830: books</a><a href=\"../\">Today's edition</a>"
            f"<div class=\"label\">{html.escape(LABEL, quote=False)}<br>Corrections to the 1830 printing are being listed.</div></header>\n{body}\n</body></html>\n")


def main():
    books, headings = load(Path(sys.argv[1]))
    OUT.mkdir(exist_ok=True)
    index = ["<h1>Book of Mormon, 1830</h1>"]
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
                body.append(f"<p class=\"h\">{html.escape(headings[b, ref], quote=False)}</p>")
            body.append(f"<p class=\"v\" id=\"v{c}-{v}\"><span class=\"n\">{v}</span>{html.escape(text, quote=False)}</p>")
        if (b, "end") in headings:
            body.append(f"<p class=\"h\">{html.escape(headings[b, 'end'], quote=False)}</p>")
        (OUT / f"{slug(b)}.html").write_text(page(f"{b} (1830)", "\n".join(body)), encoding="utf-8", newline="\n")
    (OUT / "index.html").write_text(page("Book of Mormon, 1830", "\n".join(index)), encoding="utf-8", newline="\n")
    total = 0
    for b, verses in books.items():
        got = {f"{c}:{v}": html.unescape(t) for c, v, t in re.findall(
            r"<p class=\"v\" id=\"v(\d+)-(\d+)\"><span class=\"n\">\d+</span>(.*?)</p>",
            (OUT / f"{slug(b)}.html").read_text(encoding="utf-8"))}
        assert got == verses, f"{b}: the page's verses differ from the text"
        total += len(got)
    assert total == 6604, total
    print(f"{total} verses read back equal to the text; {len(headings)} headings; {len(books)} books")


if __name__ == "__main__":
    main()
