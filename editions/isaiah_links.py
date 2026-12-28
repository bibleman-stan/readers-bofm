"""Links in the citations of the Isaiah notes (F151; Stan, 2026-12-28: "I want the citations hyperlinked"). Copied from
ClAM's atu-method reviews/2026-12-28-isaiah-notes/link_sources.py (057f4e5), which checked it on every citation: the
words unchanged in all 370, all 462 outside pages open with the titles cited. Changed here: spans() gives the links as
(start, end, address) for the page, which builds them as elements; linked() is the same HTML as before, made from them.
The program part (a check over a folder of tables) is left out: isaiah.py checks each citation as the reader is built.

A commentator's name opens that commentary's chapter page on Bible Hub and the Isaiah reference Bible Hub's page of all
the commentaries on the verse; a King James reference opens the chapter there at the verse; a Book of Mormon reference
opens the verse on this site; a Doctrine and Covenants or Joseph Smith–History reference opens the verses on the Church's
site; a Webster word opens the 1828 dictionary's entry. A reference after a name this file does not know stops the build
(F159), so that no link can open a verse of another book.
"""
import html, re

HUB = "https://biblehub.com/"
WHO = {"A. Barnes, “Notes”": "barnes", "Barnes": "barnes", "J. Skinner, Cambridge Bible": "cambridge", "Skinner": "cambridge",
       "Cambridge Bible": "cambridge", "C. J. Ellicott, “Commentary for English Readers”": "ellicott",
       "C. J. Ellicott, “Commentary”": "ellicott", "Jamieson, Fausset and Brown": "jfb", "A. Maclaren": "maclaren",
       "J. Gill, “Exposition”": "gill", 'J. Gill, "Exposition"': "gill", "Pulpit Commentary": "pulpit"}
BOM = {"1 Nephi": "1nephi", "2 Nephi": "2nephi", "3 Nephi": "3nephi", "Mosiah": "mosiah"}
CHURCH = "https://www.churchofjesuschrist.org/study/scriptures/"
OTHER = {"Doctrine and Covenants": "dc-testament/dc", "Joseph Smith–History": "pgp/js-h"}
BIBLE = ("Genesis Exodus Leviticus Deuteronomy Joshua Judges Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra Job "
         "Psalm Isaiah Jeremiah Ezekiel Daniel Amos Malachi Matthew Luke|1 Corinthians|2 Corinthians")
BIBLE = [b for part in BIBLE.split("|") for b in ([part] if part[0].isdigit() else part.split())]
REF = r"\d+:\d+(?:[-–]\d+)?(?:, \d+(?:[-–]\d+)?(?![\d:]))*"
TOKEN = re.compile("|".join([
    "(?P<who>" + "|".join(re.escape(w) for w in sorted(WHO, key=len, reverse=True)) + ")",
    r"(?<![\w–-])(?P<book>" + "|".join(re.escape(b) for b in sorted(BIBLE + list(BOM) + list(OTHER), key=len, reverse=True)) + r")(?= \d)",
    "(?P<ref>" + REF + ")", r"(?P<web>Webster 1828)", r"(?P<word>“[a-z-]+”)", r"(?P<stop>\. )"]))


def slug(book):
    return {"Psalm": "psalms"}.get(book, book.lower().replace(" ", "_"))


def spans(source, book=None):
    """the links of a citation, in order and not overlapping: [(start, end, address)]. book: the Book of Mormon book
    the note stands in, for a bare "8:17-20" """
    links, pending, where, web = [], [], None, False
    toks = list(TOKEN.finditer(source))
    for i, t in enumerate(toks):
        k, s = t.lastgroup, t.group()
        if k == "who":
            pending.append(t); where = None
        elif k == "web":
            web = True
        elif k == "word" and web:
            links.append((t.start(), t.end(), "https://webstersdictionary1828.com/Dictionary/" + s[1:-1]))
        elif k == "stop":
            web = False
            if where is not None or not pending: pending, where = [], None
        elif k == "book":
            if s in BOM or s in OTHER: pending = []
            where = (s, t.start())
        elif k == "ref":
            named = i and toks[i - 1].lastgroup == "book" and toks[i - 1].end() == t.start() - 1
            if not named and re.search(r"[A-Z]\S*\s+$", source[:t.start()]):
                raise SystemExit(f"isaiah_links: a reference after a name it does not know, in {source!r}: "
                                 f"{source[max(0, t.start() - 40):t.end()]!r}; give the name its address here (F159)")
            b, at = where or (book, t.start())
            c, v, e = re.match(r"(\d+):(\d+)(?:[-–](\d+))?", s).groups()
            if b in BOM:
                links.append((at, t.end(), f"#{BOM[b]}-{c}-{v}"))
            elif b in OTHER:
                if "," in s or re.match(r"\s*,\s*\d", source[t.end():]):   # the Church's address takes one run of verses
                    raise SystemExit(f"isaiah_links: {b} {s} in {source!r}: one run of verses per reference (F159)")
                links.append((at, t.end(), f"{CHURCH}{OTHER[b]}/{c}?lang=eng&id=p{v}" + (f"-p{e}" if e else "") + f"#p{v}"))
            elif b:
                if pending:      # the names before it were read at this verse
                    for p in pending:
                        links.append((p.start(), p.end(), f"{HUB}commentaries/{WHO[p.group()]}/{slug(b)}/{c}.htm"))
                    links.append((at, t.end(), f"{HUB}commentaries/{slug(b)}/{c}-{v}.htm")); 
                    pending = []; where = (b, None)
                    continue
                if at is None:   # a further verse of the same commentators
                    links.append((t.start(), t.end(), f"{HUB}commentaries/{slug(b)}/{c}-{v}.htm")); continue
                links.append((at, t.end(), f"{HUB}kjv/{slug(b)}/{c}.htm#{v}"))
            where = (b, t.end()) if where else None
            if where: where = (b, _next(source, t.end()))
    pos, kept = 0, []
    for a, z, url in sorted(links):
        if a is None or a < pos: continue
        kept.append((a, z, url)); pos = z
    return kept


def linked(source, book=None):
    """the citation as HTML, its words escaped and unchanged, with the links of spans()"""
    out, pos = [], 0
    for a, z, url in spans(source, book):
        extra = "" if url[0] == "#" else ' target="_blank" rel="noopener"'
        out += [html.escape(source[pos:a], quote=False), f'<a href="{url}"{extra}>', html.escape(source[a:z], quote=False), "</a>"]
        pos = z
    out.append(html.escape(source[pos:], quote=False))
    return "".join(out)


def _next(source, i):
    m = re.match(r"(?:; and|, and|;| and|,)? ?", source[i:])
    return i + m.end()
