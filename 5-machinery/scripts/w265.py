"""w265 reach, read-only (atu-method FW-LIST-DEFAULT; Stan 2026-12-11 "Yes to all"): a list of three or more takes its
break when the joined line is past about 10 words and each side has three words or more; a list with clear groups breaks
between the groups (w223). Not connected to the publisher: this writes no edition.

    .venv/Scripts/python.exe 5-machinery/scripts/w265.py <out.md>        (PYTHONPATH=../atu-method)

A list is three or more members the parse coordinates (a head with two or more conj dependents, one of them joined by
and / or / nor) whose head is not a verb: verb series follow the verb rules. Members are placed on the published lines;
a break is offered before a member that sits inside a line of more than 10 words, left to right, taken where the piece
it closes and the piece it leaves both have three words or more. Members in couplets ("A and B, C and D") break between
the couplets only. No punctuation is read."""
import contextlib, io, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for p in (REPO / "5-machinery/scripts", REPO / "5-machinery", REPO):
    sys.path.insert(0, str(p))
import bofm_generate as g
import seam_sim as ss
from ruled_cases import verses, al

PAST, SIDE = 10, 3


def rel(t):
    return (t.deprel or "").split(":")[0]


def lists(sents, text):
    """[(member start offsets for members 2..n, couplet?, members' head forms)] for every list in the verse"""
    where, pos = {}, 0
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
        kids = {}
        for i, t in by.items():
            kids.setdefault(int(t.head or 0), []).append(i)

        def sub(i):
            return [i] + [x for c in kids.get(i, []) for x in sub(c)]

        for h, head in by.items():
            conj = sorted(c for c in kids.get(h, []) if rel(by[c]) == "conj")
            if len(conj) < 2 or head.upos in ("VERB", "AUX") or any(rel(by[c]) == "cop" for c in kids.get(h, [])):
                continue
            if {by[x].upos for x in [h] + conj} & {"NUM"} or {(by[x].lemma or "").lower() for x in [h] + conj} & {"hundred", "thousand"}:
                continue                                         # a spelled-out number is one expression, not a list
            if any(rel(by[k]) in ("nsubj", "cop") for c in conj for k in kids.get(c, [])):
                continue                                         # clauses, not list members
            ccs = [any(rel(by[k]) == "cc" for k in kids.get(c, [])) for c in conj]
            if not any(ccs):
                continue
            starts = []
            for c in conj:
                ws = [where[(sn, x)] for x in sub(c) if (sn, x) in where and by[x].upos != "PUNCT"]
                if ws:
                    starts.append(min(ws))
            if len(starts) != len(conj):
                continue
            # couplets: members 2, 4, 6 are joined by a conjunction and members 3, 5 open without one
            couplet = len(conj) >= 3 and len(conj) % 2 == 1 and all(ccs[0::2]) and not any(ccs[1::2])
            out.append((starts[1::2] if couplet else starts, couplet, [head.form] + [by[c].form for c in conj]))
    return out


def breaks(lines, sents):
    """(new lines, [(couplet?, members)]) for the lists that take a break"""
    new, done = list(lines), []
    text = al(" ".join(lines))
    for starts, couplet, members in lists(sents, text):
        took = False
        for off in starts:
            n = 0
            for i, ln in enumerate(new):
                end = n + len(al(ln))
                if n < off < end:
                    words = ln.split()
                    if len(words) > PAST:
                        k, acc = 0, n
                        while acc < off and k < len(words):
                            acc += len(al(words[k]))
                            k += 1
                        if acc == off and k >= SIDE and len(words) - k >= SIDE:
                            new[i:i + 1] = [" ".join(words[:k]), " ".join(words[k:])]
                            took = True
                    break
                n = end
        if took:
            done.append((couplet, members))
    return new, done


def main(out):
    V = verses(REPO / "data/text-files/v5-published")
    rows = []
    for book in sorted(p.stem for p in (REPO / "data/parses/v0-cache").glob("*.json")):
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        for (c, v), sents in parsed.items():
            key = f"{al(book)} {c}:{v}"
            if key not in V:
                continue
            new, done = breaks(V[key], sents)
            if done:
                assert al(" ".join(new)) == al(" ".join(V[key])), key
                assert all(len(x.split()) >= SIDE for x in new if x not in V[key]), (key, new)
                rows.append((key, V[key], new, done))
    # calibration: must change some lists, must leave a line of 10 words or fewer
    assert rows, "calibration: no list found"
    assert not any(k == "jarom 1:13" for k, *_ in rows), "calibration: 'two hundred and thirty and eight years' is a number"
    assert breaks(["with swords and with cimeters and with bows"], [])[1] == [], "calibration: no parse, no break"
    added = sum(len(b) - len(a) for _, a, b, _ in rows)
    M = ["# w265 reach: lists of three or more that would take a break (read-only; publishes nothing)", "",
         f"{len(rows)} verses, {added} new breaks; {sum(any(c for c, _ in d) for *_, d in rows)} verses break between couplets.",
         "Not checked: set formulas (w230, w231), whether the parse's list is right, other rules against the new lines.", ""]
    for key, a, b, done in rows:
        M += [f"## {key} ({'; '.join(', '.join(m) for _, m in done)})", "", "Before:", ""] + [f"    {x}" for x in a] \
            + ["", "After:", ""] + [f"    {x}" for x in b] + [""]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("verses", len(rows), "| new breaks", added)
    for key, a, b, _ in rows[:: max(1, len(rows) // 8)][:8]:
        print("  ", key, "|", " / ".join(x for x in b if x not in a)[:200])


if __name__ == "__main__":
    main(sys.argv[1])
