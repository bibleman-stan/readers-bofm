"""Stan's lines enter this public repository only for the chapters he has finished (F68).

    fault(table_text, listed) -> "" when the table holds exactly the listed chapters, else what is wrong

Why it stays: the pin in editions/layers.json says which file layer-stan.tsv is, not what is in it, so a new file with a
new pin would let lines of an unfinished chapter in. The finished chapters are listed beside the pin ("chapters" in the
"stan" entry); the list grows only from a table ClWiki hands over, with the chapter names and SHA-256 of the
summary.json that the wiki's export_lines.py writes, and list, table and pin change in one commit that names ClWiki's
message. checks/private_wall.py runs this at every commit that touches the table or layers.json, and make_reader.py
before it uses the table. Standard library only.
"""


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


def fault(text, listed):
    if not isinstance(listed, list) or not listed:
        return "no list of finished chapters beside the table in editions/layers.json"
    try:
        have = chapters_in(text)
    except (ValueError, IndexError) as e:
        return str(e)
    extra, missing = sorted(have - set(listed)), sorted(set(listed) - have)
    out = []
    if extra:
        out.append("holds chapters Stan has not finished: " + ", ".join(extra))
    if missing:
        out.append("lacks finished chapters: " + ", ".join(missing))
    return "; ".join(out)
