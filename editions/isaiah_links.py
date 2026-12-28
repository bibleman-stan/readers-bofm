"""Links in the citations of the Isaiah notes (F151; Stan, 2026-12-28: "I want the citations hyperlinked"). Copied from
ClAM's atu-method reviews/2026-12-28-isaiah-notes/link_sources.py (057f4e5), which checked it on every citation: the
words unchanged in all 370, all 462 outside pages open with the titles cited. Changed here: spans() gives the links as
(start, end, address) for the page, which builds them as elements; linked() is the same HTML as before, made from them.
The program part (a check over a folder of tables) is left out: isaiah.py checks each citation as the reader is built.

A commentator's name opens that commentary's chapter page on Bible Hub and the Isaiah reference Bible Hub's page of all
the commentaries on the verse; a King James reference opens the chapter there at the verse; a Book of Mormon reference
opens the verse on this site; a Webster word opens the 1828 dictionary's entry.
"""
import html, re

HUB = "https://biblehub.com/"
WHO = {"A. Barnes, “Notes”": "barnes", "Barnes": "barnes", "J. Skinner, Cambridge Bible": "cambridge", "Skinner": "cambridge",
       "Cambridge Bible": "cambridge", "C. J. Ellicott, “Commentary for English Readers”": "ellicott",
       "C. J. Ellicott, “Commentary”": "ellicott", "Jamieson, Fausset and Brown": "jfb", "A. Maclaren": "maclaren"}
BOM = {"1 Nephi": "1nephi", "2 Nephi": "2nephi", "3 Nephi": "3nephi", "Mosiah": "mosiah"}
BIBLE = ("Genesis Exodus Leviticus Deuteronomy Joshua Judges Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra Job "
         "Psalm Isaiah Jeremiah Ezekiel Daniel Amos Malachi Matthew Luke|1 Corinthians|2 Corinthians")
BIBLE = [b for part in BIBLE.split("|") for b in ([part] if part[0].isdigit() else part.split())]
REF = r"\d+:\d+(?:[-–]\d+)?(?:, \d+(?:[-–]\d+)?(?![\d:]))*"
TOKEN = re.compile("|".join([
    "(?P<who>" + "|".join(re.escape(w) for w in sorted(WHO, key=len, reverse=True)) + ")",
    "(?P<book>" + "|".join(sorted(BIBLE + list(BOM), key=len, reverse=True)) + r")(?= \d)",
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
            if where is None or s in BOM: 
                if s in BOM: pending = []
            where = (s, t.start())
        elif k == "ref":
            b, at = where or (book, t.start())
            c, v = re.match(r"(\d+):(\d+)", s).groups()
            if b in BOM:
                links.append((at, t.end(), f"#{BOM[b]}-{c}-{v}"))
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
