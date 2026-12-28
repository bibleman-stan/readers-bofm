"""The Isaiah help on the reader (w434, decided w436): a plain table of notes, checked against the text, laid on the
Isaiah chapters.

The tables are in 0-data/1830/isaiah/, one per chapter, copied whole from the wiki's research/studies/2026-12-26-isaiah/;
manifest.json beside them gives the wiki commit and each table's hash, and the build stops if the folder and the list disagree.
The chapters are whichever the tables cover: no book or chapter is named here (2 Nephi 7, 8, 12-24 and 27, 1 Nephi
20-21, Mosiah 14 and 3 Nephi 22 as of wiki 7f3b1ca7). Tab-separated, one row a heading or note:
    kind        intro (sentences at the head of the chapter, shown first), who (a name and who it is: listed under the
                introduction), heading or head (one line above a section), note (part of the verse's note), small (a
                King James difference that does not change the meaning: kept in the table and checked, not shown; Stan,
                2026-12-27, F127: after the last verse of a chapter nothing of ours follows)
    verse       "12:6"
    first_word  word number in the pinned text of the first word the row is about (intro, who, heading: the verse's first word)
    last_word   the last such word (may be empty for intro, who and heading)
    words       the text's own words from first to last, as printed; the build stops if they differ
    text        what the reader is shown; *words* in stars are set in italics
    source      what a person can look up; the build stops if it is empty
    book        "2 Nephi"; "2 Nephi" if absent
The tables are public, so they say nothing of who wrote or checked a row, and the page makes no claim that AI did or did
not do anything; each note cites its source (Stan, 2026-12-27; w439).
One switch, "Isaiah notes: off/on", at the head of each chapter that has notes and in the reader's second row: on shows
the introduction, the names, the headings and the notes, off the plain text (Stan, 2026-12-27; ClWiki). In Lines a hidden
mark ends each line that holds the last word of a note and carries that line's notes; the paragraph view has one to a
verse, carrying all of them; the page writes them out under their line while the notes are on, each with its citation
set smaller and lighter under it (Stan: "make sure there's a citation"); the introduction and each name carry theirs too.
Each citation links its commentators, verses and dictionary words (isaiah_links.py; Stan, 2026-12-28, F151); a note's
links go with it in its mark, as (start, end, address), and the page builds them as elements.
"""
import csv, hashlib, html, json, re
from pathlib import Path
import isaiah_links

KINDS = {"intro", "who", "heading", "note", "small"}
NEED = ["kind", "verse", "first_word", "last_word", "words", "text", "source"]


def load(words_at, texts, folder):
    """rows by (book, ref). words_at: (book, ref) -> [(start, end, word number)]; texts: (book, ref) -> the verse"""
    folder = Path(folder)
    listed = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["sha256"]
    files = sorted(folder.glob("notes-*.tsv"))
    found = {f.name for f in files}
    if found != set(listed):
        raise SystemExit(f"{folder}: tables not in manifest.json {sorted(found - set(listed))}, "
                         f"listed but missing {sorted(set(listed) - found)}")
    for f in files:
        if hashlib.sha256(f.read_bytes()).hexdigest() != listed[f.name]:
            raise SystemExit(f"{f}: not the table listed in manifest.json")
    out, bad = {}, []
    for f in files:
        part, more = load_one(f, words_at, texts)
        bad += more
        for k, rs in part.items():
            out.setdefault(k, []).extend(rs)
    if bad:
        raise SystemExit("Isaiah notes:\n  " + "\n  ".join(bad))
    return out


def load_one(path, words_at, texts):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:    # the same table with short names (first, last; head) is read alike
        for short, name in (("first", "first_word"), ("last", "last_word")):
            if short in r and name not in r:
                r[name] = r.pop(short)
        if r.get("kind") == "head":
            r["kind"] = "heading"
    if rows and [c for c in NEED if c not in rows[0]]:
        raise SystemExit(f"{Path(path).name}: needs the columns {NEED}")
    out, bad = {}, []
    for i, r in enumerate(rows, 2):
        where = f"{Path(path).name} row {i}"
        r = {k: (v or "").strip() for k, v in r.items()}
        book, ref, kind = r.get("book") or "2 Nephi", r["verse"], r["kind"]
        if kind not in KINDS:
            bad.append(f"{where}: kind {kind!r}")
            continue
        if not r["source"]:
            bad.append(f"{where}: no source")
        if not r["text"]:
            bad.append(f"{where}: no text")
        spans = {n: (s, e) for s, e, n in words_at.get((book, ref), [])}
        a = int(r["first_word"]) if r["first_word"] else None
        if a not in spans:
            bad.append(f"{where}: word {a} is not in {book} {ref}")
            continue
        if kind in ("note", "small") or r["last_word"]:
            b = int(r["last_word"]) if r["last_word"] else None
            if b not in spans or b < a:
                bad.append(f"{where}: words {a}-{b} are not in {book} {ref}")
                continue
            have = texts[book, ref][spans[a][0]:spans[b][1]]
            if have != r["words"]:
                bad.append(f"{where}: the text at {a}-{b} reads {have!r}, not {r['words']!r}")
                continue
            r["at"] = spans[b][1]
        out.setdefault((book, ref), []).append(dict(r, book=book))
    if not one_chapter(out):
        bad.append(f"{Path(path).name}: rows from more than one chapter")
    return out, bad


def one_chapter(out):
    """one table, one chapter: a row that strays into another chapter is a slip in the table"""
    return len({(b, ref.split(":")[0]) for b, ref in out}) <= 1


def line_of(pieces, text, at):
    """the index of the line holding character `at` of the verse"""
    pos = 0
    for k, p in enumerate(pieces):
        pos = text.index(p, pos)
        if at <= pos + len(p):
            return k
        pos += len(p)
    return len(pieces) - 1


def by_line(notes, pieces, text):
    """the verse's notes grouped by the line that holds each note's last word (a note over several lines is marked on
    its last), in line order"""
    groups = {}
    for r in notes:
        groups.setdefault(line_of(pieces, text, r["at"]), []).append(r)
    return sorted(groups.items())


def rich(t):
    """escaped, with *stars* as italics"""
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", html.escape(t, quote=False))


def verse_notes(rows):
    return [r for r in rows if r["kind"] == "note"]


def mark(notes):
    """one hidden, empty element carrying the words, text and source of a line's notes (Lines) or a verse's (paragraph);
    the page writes them out under it while the notes are on. It adds no letter to the verse, so the text check is
    unchanged"""
    data = json.dumps([[r["words"], r["text"], r["source"], links(r)] for r in notes], ensure_ascii=False)
    return f"<span class=\"isa-mark\" hidden data-notes=\"{html.escape(data, quote=True)}\"></span>"


def of_chapter(notes, book, ch):
    rows = [r for (b, ref), rs in notes.items() if b == book and int(ref.split(":")[0]) == ch for r in rs]
    return sorted(rows, key=lambda r: (int(r["verse"].split(":")[1]), int(r["first_word"])))


ORDER = {"intro": 0, "who": 1, "heading": 2}    # the introduction first, then the names, then the section's line


def blocks(rows):
    """the introduction, the names and the heading at a verse, as written out before it"""
    rows = sorted((r for r in rows if r["kind"] in ORDER), key=lambda r: ORDER[r["kind"]])
    out, who = [], [r for r in rows if r["kind"] == "who"]
    for r in rows:
        if r["kind"] == "who":
            if r is who[0]:
                out.append(who_list(who))
        else:
            out.append(block(r))
    return out


def who_list(rows):
    """names and who they are, "Name: who", under the introduction; each with its source"""
    items = []
    for r in rows:
        name, _, rest = r["text"].partition(": ")
        body = f"<strong>{rich(name)}</strong>: {rich(rest)}" if rest else rich(r["text"])
        items.append(f"<li>{body}{src(r)}</li>")
    return f"<div class=\"isa-who\"><div class=\"isa-who-title\">Who is who</div><ul>{''.join(items)}</ul></div>"


# the switch at the head of a chapter that has notes, worded to say what it does and whether it is on (Stan did not find
# the earlier button, ClWiki); the same switch stands in the second row
INVITE = ("<button type=\"button\" class=\"isa-invite\" onclick=\"toggleIsaiah(this)\" aria-pressed=\"false\">"
          "Isaiah notes: <span class=\"isa-state\">off</span></button>")


def block(r):
    """an introduction or a heading: outside the verse, never searched; copied only by a selection started in it (F151)"""
    if r["kind"] == "intro":
        return f"<div class=\"isa-intro\">{rich(r['text'])}{src(r)}</div>"
    return f"<div class=\"isa-head\">{rich(r['text'])}</div>"    # a heading rests on the chapter; its source stays in the table


def links(r):
    """the links of a row's citation: [[start, end, address]], counted as the page counts (UTF-16), so no letter past U+FFFF"""
    if any(ord(c) > 0xFFFF for c in r["source"]):
        raise SystemExit(f"{r.get('book')} {r['verse']}: a letter past U+FFFF in the citation; the page would count it twice")
    return [list(x) for x in isaiah_links.spans(r["source"], r.get("book") or "2 Nephi")]


def src(r):
    """a row's citation, smaller and lighter, under it, with its links (F151); its words as in the table"""
    h = isaiah_links.linked(r["source"], r.get("book") or "2 Nephi")
    if html.unescape(re.sub(r"<[^>]*>", "", h)) != r["source"]:
        raise SystemExit(f"{r.get('book')} {r['verse']}: the linked citation changed its words")
    return f"<span class=\"isa-src\">{h}</span>"

