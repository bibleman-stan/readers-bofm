"""w259 reach, read-only (atu-method FW-PURPOSE-TO): published breaks before a "to" + verb of purpose. Such a phrase
stays with its verb at any length unless something comes between.

    .venv/Scripts/python.exe 5-machinery/scripts/w259.py <out.md> [published folder]     (PYTHONPATH=../atu-method)

A break counts when the line starts "to" / "for to" / "in order to" + a verb the parse hangs as an adverbial clause
(advcl) on a word in an earlier line. "Would join": that word is in the line just before. "Something between": it is
further back. Changes nothing."""
import contextlib, io, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for p in (REPO / "5-machinery/scripts", REPO / "5-machinery", REPO):
    sys.path.insert(0, str(p))
import bofm_generate as g
import seam_sim as ss
from ruled_cases import verses, al

OPENS = re.compile(r"^(?:and\s+|yea,?\s+|even\s+|also\s+)?(?:for\s+|in\s+order\s+)?to\b", re.IGNORECASE)


def sites(lines, sents):
    """(line number, the infinitive, its governing word, lines between) for each purpose infinitive that opens a line."""
    where, pos = {}, 0
    text = al(" ".join(lines))
    starts, n = [], 0
    for ln in lines:
        starts.append(n)
        n += len(al(ln))
    line_of = lambda off: max(i for i, s in enumerate(starts) if s <= off)
    for sn, s in enumerate(sents):
        for t in s:
            f = al(t.form or "")
            if f:
                j = text.find(f, pos)
                if j >= 0:
                    where[(sn, int(t.id))] = j
                    pos = j + len(f)
    out = []
    for sn, s in enumerate(sents):
        by = {int(t.id): t for t in s}
        for i, t in by.items():
            if (t.deprel or "").split(":")[0] != "advcl" or t.upos not in ("VERB", "AUX", "ADJ", "NOUN"):
                continue
            to = next((k for k, x in by.items() if x.head and int(x.head) == i and (x.form or "").lower() == "to"
                       and (x.deprel or "").split(":")[0] == "mark" and k < i), None)
            h = int(t.head or 0)
            if to is None or (sn, to) not in where or (sn, h) not in where:
                continue
            ln = line_of(where[(sn, to)])
            first = al(lines[ln])
            lead = where[(sn, to)] - starts[ln]
            if ln == 0 or not OPENS.match(lines[ln]) or lead > len("andinorder"):
                continue
            hl = line_of(where[(sn, h)])
            if hl < ln and first:
                out.append((ln, t.form, by[h].form, ln - hl - 1))
    return out


def run(folder):
    V = verses(folder)
    hand = {f"{al(k.rsplit(' ', 1)[0])} {k.rsplit(' ', 1)[1]}" for k in
            list(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
            + list(json.loads((REPO / "5-machinery/scripts/stan-overrides.json").read_text(encoding="utf-8"))["verses"])}
    join, between = [], []
    for book in sorted(p.stem for p in (REPO / "data/parses/v0-cache").glob("*.json")):
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        for (c, v), sents in parsed.items():
            key = f"{al(book)} {c}:{v}"
            if key not in V:
                continue
            for sent in sents:
                ss.run_repairs(sent) if hasattr(ss, "run_repairs") else None
            for ln, verb, head, gap in sites(V[key], sents):
                (join if gap == 0 else between).append((key, V[key], ln, verb, head, key in hand))
    return join, between


if __name__ == "__main__":
    join, between = run(sys.argv[2] if len(sys.argv) > 2 else REPO / "data/text-files/v5-published")
    found = {k for k, *_ in join}
    assert "alma 1:2" in found, "calibration: Alma 1:2 'to be judged' not found"
    assert not any(verb.lower() in ("earth", "lord") for _, _, _, verb, _, _ in join), "calibration: a 'to' phrase counted"
    free = [x for x in join if not x[5]]
    M = ["# w259 reach: breaks before a 'to' + verb of purpose (read-only, nothing changed)", "",
         f"- Would join (the governing word ends the line before): {len(join)} breaks in {len(found)} verses.",
         f"  - of them in hand-set verses, left alone under w257: {len(join) - len(free)}.",
         f"- Something comes between, so the break stands: {len(between)}.", "",
         "Not checked: whether the joined line passes the other rules, or whether the parse is right that the phrase is "
         "one of purpose.", "", "## Would join", ""]
    for key, lines, ln, verb, head, h in join:
        M.append(f"- **{key}**{' (hand-set)' if h else ''} ({head} … to {verb}): {lines[ln - 1]} / {lines[ln]}")
    M += ["", "## Something between", ""]
    for key, lines, ln, verb, head, h in between:
        M.append(f"- **{key}** ({head} … to {verb}): {lines[ln - 1]} / {lines[ln]}")
    Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[1]).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would join", len(join), "in", len(found), "verses | hand-set", len(join) - len(free), "| something between", len(between))
    for x in free[:8]:
        print("  ", x[0], "|", x[1][x[2] - 1][-60:], "/", x[1][x[2]][:60])
