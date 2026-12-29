"""Stan's lines enter this public repository only for the chapters he has finished (F68).

    fault(table_text, listed, words_text) -> "" when the table holds exactly the listed chapters, each with every
                                           word words.tsv has for it, else what is wrong
    is_stan_table(text) -> True for a table of Stan's lines, wherever it lies and whatever it is called
    predicted_fault(table_text, listed, words_text) -> "" when the table of predicted lines (w454, layer-draft.tsv)
                                           holds exactly the listed chapters, each whole, and no line of Stan's

Why it stays: the pin in editions/layers.json says which file layer-stan.tsv is, not what is in it, so a new file with a
new pin would let lines of an unfinished chapter in. The finished chapters are listed beside the pin ("chapters" in the
"stan" entry); the list grows only from a table ClWiki hands over, with the chapter names and the table's SHA-256,
and list, table and pin change in one commit that names ClWiki's message (editions/stan_chapters.py does all three).
checks/private_wall.py runs this at every commit that touches the table, layers.json or words.tsv, and make_reader.py
before it uses the table. A chapter is finished whole: a table missing some of its verses would show
Stan's lines in part of it and Cola in the rest. And a table of his lines is known by what it holds (the columns book,
verse, break and by, with "stan" under by), not by its name: an export copied anywhere else in the repository holds
lines Stan may not have finished (ClAM, 2026-12-23). The predicted lines (w454) are a second table, never mixed with
his: his table is refused if a row's `by` is anything but stan, verse or none, and the predicted one if a row is by
stan or a break is by anything but verse or predicted, so neither can be given as the other. Standard library only.
"""

STAN_BY = {"stan", "verse", "none"}    # the `by` of a row in Stan's table
PREDICTED_BY = {"predicted", "verse", "none"}    # and in the predicted table (w454): verse, predicted at a break, none


def chapters_in(text):
    """the chapters a line table has rows for, as "Book N" ("1 Nephi 1")"""
    rows = text.splitlines()
    if not rows:
        return set()
    head = rows[0].split("\t")
    if "book" not in head or "verse" not in head:
        raise ValueError("not a line table: no book and verse columns")
    b, v = head.index("book"), head.index("verse")
    out = set()
    for row in rows[1:]:
        if row.strip():
            f = row.split("\t")
            out.add(f"{f[b]} {f[v].split(':')[0]}")
    return out


def is_stan_table(text):
    if "\tstan" not in text:
        return False
    rows = text.splitlines()
    head = rows[0].split("\t") if rows else []
    if not {"book", "verse", "break", "by"} <= set(head):
        return False
    by = head.index("by")
    return any(len(f) > by and f[by] == "stan" for f in (r.split("\t") for r in rows[1:]))


def words_by_chapter(text, chapters=None):
    """{"Book N": set of word numbers} from a table with word, book and verse columns"""
    rows = text.splitlines()
    head = rows[0].split("\t")
    w, b, v = head.index("word"), head.index("book"), head.index("verse")
    out = {}
    for row in rows[1:]:
        if row.strip():
            f = row.split("\t")
            c = f"{f[b]} {f[v].split(':')[0]}"
            if chapters is None or c in chapters:
                out.setdefault(c, set()).add(f[w])
    return out


def by_values(text, breaks_only=False):
    """the values under `by` in a line table, of every row or of the rows that open a line"""
    rows = text.splitlines()
    head = rows[0].split("\t") if rows else []
    if "by" not in head or "break" not in head:
        raise ValueError("not a line table: no break and by columns")
    by, br = head.index("by"), head.index("break")
    return {f[by] if len(f) > by else "" for f in (r.split("\t") for r in rows[1:] if r.strip())
            if not breaks_only or (len(f) > br and f[br] == "1")}


def fault(text, listed, words=None, kind="Stan's", by_ok=STAN_BY):
    if not isinstance(listed, list) or not listed:
        return "no list of finished chapters beside the table in editions/layers.json"
    try:
        have = chapters_in(text)
        odd = sorted(by_values(text) - by_ok)
    except (ValueError, IndexError) as e:
        return str(e)
    extra, missing = sorted(have - set(listed)), sorted(set(listed) - have)
    out = []
    if odd:
        out.append(f"rows by {', '.join(odd)} in {kind} table")
    if extra:
        out.append("holds chapters Stan has not finished: " + ", ".join(extra))
    if missing:
        out.append("lacks finished chapters: " + ", ".join(missing))
    if words is None:
        out.append("no words.tsv to check each chapter is whole against")
    elif not extra:
        try:
            mine, all_ = words_by_chapter(text), words_by_chapter(words, set(listed))
        except (ValueError, IndexError) as e:
            return str(e)
        part = sorted(c for c in have if mine.get(c) != all_.get(c))
        if part:
            out.append("chapters not whole: " + ", ".join(part) + " (rows missing, or not the text's words)")
    return "; ".join(out)


def predicted_fault(text, listed, words=None):
    """the predicted table (w454): its listed chapters, each whole; by verse, predicted or none, never stan; a break by
    verse or predicted; at least one row by predicted"""
    out = [fault(text, listed, words, "the predicted", PREDICTED_BY).replace("not finished", "not listed")]
    try:
        odd = sorted(by_values(text, breaks_only=True) - {"verse", "predicted"})
        if odd:
            out.append(f"breaks by {', '.join(odd)} in the predicted table")
        if "predicted" not in by_values(text):
            out.append("no row by predicted")
    except (ValueError, IndexError) as e:
        out.append(str(e))
    return "; ".join(x for x in out if x)
