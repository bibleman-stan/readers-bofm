"""The front page of bomreader.com: the 1830 text in the reader.

    python editions/make_reader.py

Writes 0-data/1830/reader, which is served at the root of the site: reader.html and sw.js with the release's stamp, one
file per book in text/, the two search files, and short pages at the old addresses (books/, preview/). Lines shows the
Cola version; Modern is the same choice the Analysis pages (/1830/, make_1830.py) make. Run it again after the text, the
layer, a Modern table, reader.html or sw.js changes. Every verse is read back and compared with the text.
"""
import hashlib, html, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import make_1830 as m
from modern_words import wrap_punctuation
import sentence_caps
from stem_index import build_stem_map
from reader_release import check as released, need
import finished_chapters
import isaiah

OUT = m.DATA / "reader"
NOTES = {}    # the Isaiah help (isaiah.py), from its tables in 0-data/1830/isaiah/
LINES = "cola"    # the version the Lines button shows: its line length is closest to the reader's
EARLIER = HERE / "earlier-releases.json"    # the releases before this one, for the offline worker and the page (w405); by hand


def earlier_releases():
    """the written list of earlier releases; it is an input and the build never changes it (CodAM, w405 point 24)"""
    listed = json.loads(EARLIER.read_text(encoding="utf-8"))
    return {"lastOld": listed["lastOld"], "stamps": listed["stamps"]}


def setup():
    """the same loading make_1830.main does, plus the parse for sentence capitals"""
    src = m.DATA / "text"
    books, headings = m.load(src)
    words = m.table_rows(src / "words.tsv")
    for w in words:
        m.WORDS.setdefault((w["book"], w["verse"]), []).append((int(w["start"]), int(w["end"]), int(w["word"])))
    for r in m.table_rows(HERE / "modern-1830.tsv"):
        m.CHOSEN[int(r["word"])] = r["modern"]
    for r in m.table_rows(HERE / "which-who-1830.tsv"):
        m.WHO[int(r["word"])] = r["modern"]
    layers = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    cuts = m.breaks_of(m.DATA / "layers" / layers[LINES]["table"], words)
    for v in layers.values():    # the chapters Stan has finished replace Cola in them (w378, w379)
        if v.get("reader") == "lines":
            bad = finished_chapters.fault((m.DATA / "layers" / v["table"]).read_text(encoding="utf-8"), v.get("chapters"),
                                          (src / "words.tsv").read_text(encoding="utf-8"))
            if bad:    # F68: only the chapters Stan has finished
                sys.exit(f"{v['table']}: {bad}")
            cuts.update(m.breaks_in(m.DATA / "layers" / v["table"], words, v["sha256"]))
    m.load_parse(m.DATA / "parse", words)    # checks the pin; the parse decides which capitals only open a sentence
    return books, headings, cuts


def shown(text):
    """text as the reader prints it: punctuation in the reader's spans"""
    safe = text.replace("&", "\x00").replace("<", "\x01").replace(">", "\x02")
    out = wrap_punctuation(safe)
    # an apostrophe after a letter is spelling ("Nephi's"), not punctuation: it stays when punctuation is hidden
    out = re.sub("(?<=[A-Za-z])<span class=\"punct\">([\u2019'])</span>", r"\1", out)
    return out.replace("\x00", "&amp;").replace("\x01", "&lt;").replace("\x02", "&gt;")


def attr(text):
    return html.escape(text.replace("--", "\u2014"), quote=True).replace("&#x27;", "'")


def line_html(piece, swaps):
    out, done = [], 0
    for x, y, new, quiet in swaps:
        out.append(shown(piece[done:x]))
        out.append(f"<span class=\"swap{' swap-quiet' if quiet else ''}\" data-orig=\"{attr(piece[x:y])}\" "
                   f"data-mod=\"{attr(new)}\">{shown(piece[x:y])}</span>")
        done = y
    out.append(shown(piece[done:]))
    return "".join(out)


def plain(markup):
    return html.unescape(re.sub(r"<[^>]*>", "", markup))


SECTIONS = json.loads((HERE / "section-headings.json").read_text(encoding="utf-8"))    # book, chapter, verse: title


def section_heading(title):
    """Format a pericope title into a two-tier HTML header.

    Splits on colon to create a main title and subtitle line.
    Extracts parenthetical scripture references (Isaiah X:Y, Malachi X:Y)
    into a separate styled span.

    Examples:
      "The Song of the Vineyard: God's People Fail to Bear Fruit (Isaiah 5:1–7)"
      → main: "The Song of the Vineyard"
      → sub:  "God's People Fail to Bear Fruit"  ref: "Isaiah 5:1–7"

      "Nephi Explains Isaiah's Difficult Prophecies"
      → main: "Nephi Explains Isaiah's Difficult Prophecies"  (no subtitle)
    """
    # Extract parenthetical scripture reference if present (Isaiah, Malachi, etc.)
    # Also extract verse-range references like (vv. 1–8) or (v. 3)
    ref_match = re.search(r'\s*\(([^)]*(?:Isaiah|Malachi|Genesis|Exodus|Psalm|Isa|Mal|Gen|Exo|Psa|Mic|Deut|Lev)[^)]*)\)\s*$', title)
    ref_html = ''
    if ref_match:
        ref_text = ref_match.group(1)
        ref_html = f'<span class="pericope-ref">{ref_text}</span>'
        title = title[:ref_match.start()]

    # Extract verse-range references like (vv. 1–8) or (v. 3)
    vv_match = re.search(r'\s*\((vv?\.\s*\d+(?:\s*\u2013\s*\d+)?)\)\s*$', title)
    vv_html = ''
    if vv_match:
        vv_text = vv_match.group(1)
        vv_html = f'<span class="pericope-vv">{vv_text}</span>'
        title = title[:vv_match.start()]

    # Split on colon for two-tier display (but not if colon is inside quotes)
    if ': ' in title and "'" not in title.split(': ')[0][-5:]:
        parts = title.split(': ', 1)
        main_title = parts[0].strip()
        subtitle = parts[1].strip()
        inner = f'<span class="pericope-main">{main_title}</span>'
        inner += f'<span class="pericope-sub">{subtitle}</span>'
        if ref_html:
            inner += ref_html
        if vv_html:
            inner += vv_html
        return f'<div class="pericope-header pericope-two-tier">{inner}</div>'
    else:
        # Single-tier: no colon split
        inner = f'<span class="pericope-main">{title}</span>'
        if ref_html:
            inner += ref_html
            if vv_html:
                inner += vv_html
            # Use pericope-with-ref class so ref gets its own line via flex
            return f'<div class="pericope-header pericope-with-ref">{inner}</div>'
        if vv_html:
            inner += vv_html
        return f'<div class="pericope-header">{inner}</div>'


def heading(text):
    """an 1830 chapter heading; the bare "CHAPTER IV." ones are left to the Analysis pages"""
    if re.fullmatch(r"CHAPTER [IVXL]+\.", text.strip()):
        return ""
    return f"<div class=\"heading-1830\">{html.escape(text.replace('--', chr(8212)), quote=False)}</div>"


def verse(book, ref, text, cuts):
    bid = m.book_id(book)
    c, v = map(int, ref.split(":"))
    para = line_html(text, m.modern_at([text], book, ref, text)[0])
    pieces = m.lines_of(text, cuts.get((book, ref), []))
    swaps = m.modern_at(pieces, book, ref, text)
    lines = [line_html(p, s) for p, s in zip(pieces, swaps)]
    lines = sentence_caps.wrap_html(lines, sentence_caps.decide(pieces, bid, c, v))
    notes = isaiah.verse_notes(NOTES.get((book, ref), []))
    if notes:    # in Lines, a hidden mark at the end of each line that ends a note, carrying that line's notes; in the
        # paragraph, one for all of them; the page writes them out under it while the notes are on (Stan, 2026-12-27). Worked out here from the word numbers and this build's lines,
        # never stored, so a corrected line table moves the marks with it (ClAM)
        for k, group in isaiah.by_line(notes, pieces, text):
            lines[k] += isaiah.mark(group)
        para += isaiah.mark(notes)
    want = text.replace("--", "\u2014")
    assert plain(para) == want, f"{bid} {ref}: {plain(para)!r}"
    assert "".join("".join(map(plain, lines)).split()) == "".join(want.split()), f"{bid} {ref}: lines"
    out = [f"<div class=\"verse\"><span class=\"verse-num\">{ref}</span>", f"  <span class=\"line-para\">{para}</span>"]
    out += [f"  {x}" for x in m.grouped([f"<span class=\"line\">{x}</span>" for x in lines], m.joined(pieces, swaps), "line-g")]
    return "\n".join(out + ["</div>"])


def book_html(book, verses, headings, cuts):
    bid = m.book_id(book)
    chapters = {}
    for ref, text in verses.items():
        chapters.setdefault(int(ref.split(":")[0]), []).append((ref, text))
    out = [f"<div id=\"book-{bid}\" class=\"book-content\">"]
    for ch, rows in chapters.items():
        p = [f"<div id=\"ch-{bid}-{ch}\" class=\"chapter-content\">", f"<div class=\"chapter-title\">Chapter {ch}</div>",
             "<div class=\"chapter-nav\">"]
        p.append(f"  <a href=\"#\" onclick=\"showChapter('{bid}', {ch - 1}); return false;\" class=\"chapter-nav-link\">"
                 f"&larr; Ch {ch - 1}</a>" if ch > 1 else "  <span class=\"chapter-nav-disabled\">&larr; Intro</span>")
        p.append(f"  <a href=\"#\" onclick=\"showChapter('{bid}', {ch + 1}); return false;\" class=\"chapter-nav-link\">"
                 f"Ch {ch + 1} &rarr;</a>" if ch < len(chapters) else "  <span class=\"chapter-nav-disabled\">End</span>")
        p.append("</div>")
        here = isaiah.of_chapter(NOTES, book, ch)
        if here:    # the help, written out at the head of a chapter that has it
            p.append(isaiah.INVITE)
        for ref, text in rows:
            title = SECTIONS.get(bid, {}).get(str(ch), {}).get(ref.split(":")[1])
            if title:
                p.append(section_heading(title))
            if (book, ref) in headings:
                p.append(heading(headings[book, ref]))
            p += isaiah.blocks(NOTES.get((book, ref), []))
            p.append(verse(book, ref, text, cuts))
        if here:
            p += [isaiah.end_list(here), isaiah.SOURCES]
        if ch == max(chapters) and (book, "end") in headings:
            p.append(heading(headings[book, "end"]))
        p.append("</div>")
        out.append("\n".join(p))
    out.append("</div>")
    return "\n".join(out) + "\n"


# what the old addresses of the earlier edition's books say: a page still open from before the switch asks for them, and would
# otherwise show two editions as one text
MOVED_BOOK = ("<div id=\"book-{0}\" class=\"book-content\"><p>This page has been replaced by a new edition. "
              "<a href=\"/?new#{0}-1\">Open the new one</a></p></div>\n")
MOVED_PAGE = ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>The Book of Mormon</title>"
                 "<link rel=\"canonical\" href=\"{0}\"><script>location.replace('{0}'+location.hash)</script>"
                 "<noscript><meta http-equiv=\"refresh\" content=\"0;url={0}\"></noscript></head>"
                 "<body><a href=\"{0}\">Read on</a></body></html>\n")


def main():
    books, headings, cuts = setup()
    NOTES.update(isaiah.load(m.WORDS, {(b, r): t for b, vs in books.items() for r, t in vs.items()}, m.DATA / "isaiah"))
    made, sums = [], {}    # every file that a reader keeps: the stamp is taken from them, and the offline store checks them

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        made.append(text)
        sums[path.name] = hashlib.sha256(text.encode("utf-8")).hexdigest()

    counts, index, vocabulary = {}, [], set()
    for i, (book, verses) in enumerate(books.items()):
        bid = m.book_id(book)
        write(OUT / "text" / f"{bid}.html", book_html(book, verses, headings, cuts))
        for ref, text in verses.items():
            c, v = map(int, ref.split(":"))
            t = text.replace("--", "\u2014")
            index.append({"b": i, "c": c, "v": v, "t": t})
            vocabulary.update(w.strip("'") for w in re.findall(r"[a-z']{2,}", t.lower()))
            counts.setdefault(bid, {}).setdefault(c, []).append(v)
    assert len(index) == 6604, len(index)
    compact = dict(ensure_ascii=False, separators=(",", ":"))
    search = json.dumps({"books": list(books), "bookIds": [m.book_id(b) for b in books], "verses": index}, **compact)
    stems = {k: sorted(v) for k, v in sorted(build_stem_map(vocabulary - {""}).items()) if len(v) >= 2}
    write(OUT / "data" / "search_index.json", search)
    write(OUT / "data" / "stem_index.json", json.dumps(stems, **compact))
    # One stamp for the release, in every address of text and search and in the name of the offline store: a changed file can
    # never be shown beside an older one, and no version has to be raised by hand
    page, worker = ((HERE / n).read_text(encoding="utf-8") for n in ("reader.html", "sw.js"))
    assert (page.count("STAMP"), worker.count("STAMP")) == (2, 1), "reader.html or sw.js: STAMP"
    need((page.count("EARLIER_RELEASES"), worker.count("EARLIER_RELEASES"), worker.count("PAGEHASH")) == (1, 1, 1), "placeholders")
    listed = earlier_releases()
    earlier = json.dumps(listed)
    # In the page each earlier stamp is written with its last letter escaped ("8514a019c\x36" is "8514a019c6" when the
    # script runs): a published worker keeps any page that holds its own stamp, so a page cut short in an update would
    # otherwise be kept in place of a reader's good one (CodAM, w405). Not the first letter: a digit's escape ends in that
    # digit ("\x38514a019c6" still holds 8514a019c6). reader_release.py checks that none stands. The worker's list stays.
    in_page = earlier
    for s in listed["stamps"]:
        in_page = in_page.replace(f'"{s}"', '"%s\\x%02x"' % (s[:-1], ord(s[-1])))
    page, worker = page.replace("EARLIER_RELEASES", in_page), worker.replace("EARLIER_RELEASES", earlier)
    stamp = hashlib.sha256("\0".join(made + [page, worker]).encode("utf-8")).hexdigest()[:10]
    need(stamp not in listed["stamps"], "this release's stamp is listed as an earlier one: its worker would delete its own store")
    # the last published release (origin/main, which the site serves) must be listed by hand before a new one is built over
    # it; building that release again is allowed. A local commit never pushed is not a release.
    shown = subprocess.run(["git", "show", "origin/main:0-data/1830/reader/sw.js"], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", check=True).stdout
    last = re.search(r"const VERSION = '([0-9a-f]{10})'", shown)[1]
    need(last == stamp or last in earlier, f"add the last published release, {last}, to the top of editions/earlier-releases.json")
    markup = page.replace("STAMP", stamp)
    assert len(sums) == 17 and (markup.count("HASHES"), worker.count("HASHES")) == (1, 1), "the files that are checked"
    markup, worker = (t.replace("HASHES", json.dumps(sums)) for t in (markup, worker))
    # the verse picker's counts, written into the page, must be these books'
    listed = markup.split("var VERSE_COUNTS = {", 1)[1].split("};", 1)[0]
    for bid, chapters in counts.items():
        row = re.search(rf"'{bid}': \{{([^}}]*)\}}", listed)
        assert row, f"no verse counts for {bid}"
        have = {int(a): int(b) for a, b in (x.split(":") for x in row[1].split(","))}
        assert have == {c: len(v) for c, v in chapters.items()}, f"{bid}: verse counts differ"
    # the worker keeps the page only whole: the page's own sha256, with its two stamps written as RELEASE
    need(markup.count(stamp) == 2, "the page's stamps")
    worker = worker.replace("STAMP", stamp).replace("PAGEHASH", hashlib.sha256(markup.replace(stamp, "RELEASE").encode("utf-8")).hexdigest())
    write(OUT / "index.html", markup)
    write(OUT / "sw.js", worker)
    for book in books:
        write(OUT / "books" / f"{m.book_id(book)}.html", MOVED_BOOK.format(m.book_id(book)))
    write(OUT / "books" / "index.html", MOVED_PAGE.format("../"))
    write(OUT / "preview" / "index.html", MOVED_PAGE.format("../../"))
    released(OUT)
    print(f"reader: {len(index)} verses read back equal to the text, {len(books)} books -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
