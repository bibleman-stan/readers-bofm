"""The Isaiah help on the reader (w434, decided w436): a plain table of notes, checked against the text, laid on the
Isaiah chapters.

The tables are in 0-data/1830/isaiah/, one per chapter, copied whole from the wiki's research/studies/2026-12-26-isaiah/;
manifest.json beside them gives the wiki commit and each table's hash, and the build stops if the folder and the list disagree.
The chapters are whichever the tables cover: no chapter is named here, so 1 Nephi 20-21, Mosiah 14 or 3 Nephi 22 need
only a table. Tab-separated, one row a heading or note:
    kind        intro (sentences at the head of the chapter, shown first), who (a name and who it is: listed under the
                introduction), heading or head (one line above a section), note (part of the verse's note), small (a
                King James difference that does not change the meaning: listed at the chapter's end as "Other differences")
    verse       "12:6"
    first_word  text 9 word number of the first word the row is about (intro, who, heading: the verse's first word)
    last_word   the last such word (may be empty for intro, who and heading)
    words       the text's own words from first to last, as printed; the build stops if they differ
    text        what the reader is shown; *words* in stars are set in italics
    source      what a person can look up; the build stops if it is empty
    book        optional, "2 Nephi" if absent
    by          optional; absent or starting "AI" is labelled "AI draft" on the page (w382)
    checked     optional; who checked the row (an empty cell means unchecked; shown in no way on the page yet)
In Lines a mark ends each line that holds the last word of a note, and opens that line's notes; the paragraph view has
one mark to a verse, opening all of them (w436; ClWiki, 2026-12-26).
"""
import csv, hashlib, html, json, re
from pathlib import Path

KINDS = {"intro", "who", "heading", "note", "small"}
NEED = ["kind", "verse", "first_word", "last_word", "words", "text", "source"]
AI_TAG = " \u00b7 AI draft"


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


def ai(r):
    return not r.get("by") or r["by"].lower().startswith("ai")


def rich(t):
    """escaped, with *stars* as italics"""
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", html.escape(t, quote=False))


def verse_notes(rows):
    return [r for r in rows if r["kind"] == "note"]


def mark(notes):
    """one empty element for the verse's notes: it adds no letter to the verse, so the text check is unchanged"""
    data = json.dumps([[r["words"], r["text"], r["source"] + (AI_TAG if ai(r) else "")] for r in notes], ensure_ascii=False)
    return (f"<span class=\"isa-mark\" role=\"button\" tabindex=\"0\" aria-label=\"Isaiah note\" aria-controls=\"aid-tip\" aria-expanded=\"false\" "
            f"data-notes=\"{html.escape(data, quote=True)}\"></span>")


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
            if r["kind"] == "intro":    # a phone shows no button titles, so the page says what the dots are (ClWiki)
                out.append(TIP)
    return out


def who_list(rows):
    """names and who they are, "Name: who", under the introduction; each with its source"""
    items = []
    for r in rows:
        name, _, rest = r["text"].partition(": ")
        body = f"<strong>{rich(name)}</strong>: {rich(rest)}" if rest else rich(r["text"])
        items.append(f"<li>{body}<span class=\"isa-src\">{rich(r['source'])}</span></li>")
    tag = AI_TAG if any(ai(r) for r in rows) else ""    # said once, in the title (ClWiki)
    return f"<div class=\"isa-who\"><div class=\"isa-who-title\">Who is who{tag}</div><ul>{''.join(items)}</ul></div>"


# written out at the head of a chapter that has help (w436: "Help with Isaiah")
# shown only while the help is off: once it is on, the pill above turns it off (ClWiki); the introduction takes its place
INVITE = "<button class=\"isa-invite\" onclick=\"toggleIsaiah(this)\" aria-pressed=\"false\">Help with Isaiah</button>"


TIP = "<div class=\"isa-tip\">Tap a blue dot to read a note.</div>"


def block(r):
    """an introduction or a heading: outside the verse, never searched or copied as text"""
    if r["kind"] == "intro":    # an introduction names its source, which may be a commentary as well as the chapter
        return (f"<div class=\"isa-intro\">{rich(r['text'])}"
                f"<span class=\"isa-src\">{rich(r['source'])}{AI_TAG if ai(r) else ''}</span></div>")
    return f"<div class=\"isa-head\">{rich(r['text'])}</div>"    # a heading rests on the chapter; its source stays in the table


# one line at the chapter's end (wording agreed in round 1, with the introduction now naming its source)
SOURCES = ("<div class=\"isa-sources\">Help with Isaiah was written with a language model (AI draft) and checked against its "
           "sources. Each note and introduction names its source. The headings rest on the chapter itself.</div>")


FOUND = "Found by a program that compares each verse with the same verse of Isaiah in the King James Bible (1769)."


def end_list(rows):
    """the other differences from the King James at the chapter's end, shown with the help on, as a closed list that a
    tap opens (w436, round 1); rows a program found share one source line at the head, any other row keeps its own"""
    small = [r for r in rows if r["kind"] == "small"]
    if not small:
        return ""
    items = []
    for r in small:
        isa = re.search(r"Isaiah \d+:\d+", r["source"])
        ref = r["verse"] + (f" \u00b7 {isa.group(0)}" if isa else "")
        own = "" if r.get("by", "").lower() == "program" else f"<span class=\"isa-src\">{rich(r['source'])}{AI_TAG if ai(r) else ''}</span>"
        items.append(f"<li><span class=\"isa-ref\">{ref}</span> \u201c{html.escape(r['words'], quote=False)}\u201d"
                     f"<span class=\"isa-kj\">{rich(r['text'])}</span>{own}</li>")
    head = f"<div class=\"isa-end-src\">{FOUND}</div>" if any(r.get("by", "").lower() == "program" for r in small) else ""
    return (f"<details class=\"isa-end\"><summary class=\"isa-end-title\">Other differences from the King James Bible "
            f"({len(small)})</summary>{head}<ul>{''.join(items)}</ul></details>")
