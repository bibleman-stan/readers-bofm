"""m119 measurement (atu-method 64aec4a; Stan's pilot split all 8 finite trailing reason / purpose clauses):
book-wide, how often Skousen-2009's lineation STARTS a line at the opener of a trailing finite adverbial
clause, against keeping it mid-line - per opener: for / because / that + may|might. Read from the parse:
an advcl - or a parataxis, which is how the parse labels many reason "for" clauses (Jarom 1:14 "for the
plates are small": parataxis on ADJ "small") - after its governor, finite (a subject, auxiliary or copula of
its own), opened by its own mark. Left out: the phrasal "for the …" (a preposition, not a mark) and a sentence-initial "For" (a36).
Counts only; Skousen's positions never leave this machine (third-party arrangement).
Calibration (m23): Jarom 1:14 "for the plates are small" must count as a line start.

    PYTHONPATH=../atu-method python 5-machinery/scripts/m119_skousen_openers.py
"""
import sys, io, re, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, bofm_generate as g, skousen_column as sc

al = sc.al
MODAL = {"may", "might", "mayest", "mightest"}


def openers(sent):
    """[(opener token, opener class)] for the trailing finite advcl in one parsed sentence."""
    by = {int(t.id): t for t in sent if str(t.id).isdigit()}
    kids = {}
    for t in by.values():
        if t.head and t.head != "0":
            kids.setdefault(int(t.head), []).append(int(t.id))
    first = min((k for k, t in by.items() if t.upos != "PUNCT"), default=None)
    out = []
    for k, t in by.items():
        if (t.deprel or "").split(":")[0] not in ("advcl", "parataxis") or not t.head or int(t.head) not in by or k < int(t.head):
            continue
        ks = kids.get(k, [])
        finite = any((by[c].deprel or "").startswith(("nsubj", "aux", "expl", "cop")) for c in ks)
        if not finite:
            continue
        marks = [c for c in ks if (by[c].deprel or "") == "mark" and c < k]
        if not marks:
            continue
        m = by[min(marks)]
        w = (m.form or "").lower()
        if min(marks) == first:
            continue                                    # sentence-initial: a36's case, not a trailing clause
        if w in ("for", "because"):
            out.append((m, w))
        elif w == "that" and any((by[c].form or "").lower() in MODAL for c in ks if (by[c].deprel or "").startswith("aux")):
            out.append((m, "that + may/might"))
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    tally, skipped, cal = Counter(), 0, None
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        ours = Path("data/text-files/v5-published") / g._published_target(book).name
        skf = sc.skousen_file(ours, sc.SKOUSEN)
        if skf is None:
            continue
        SK = sc.verses(skf)
        for (c, v), sents in parsed.items():
            sk = SK.get(f"{c}:{v}")
            toks = [t for s in sents for t in s if str(t.id).isdigit()]
            text = al("".join(t.form or "" for t in toks))
            if not sk or al(" ".join(sk)) != text:
                skipped += 1; continue
            skb = sc.breaks(sk)
            start = {}
            acc = 0
            for t in toks:
                start[id(t)] = acc; acc += len(al(t.form or ""))
            for s in sents:
                for m, cls in openers(s):
                    line_start = start[id(m)] in skb
                    tally[(cls, "line start" if line_start else "mid-line")] += 1
                    if book == "jarom" and (c, v) == (1, 14) and cls == "for":
                        cal = line_start
    assert cal is True, "calibration: Jarom 1:14 'for the plates are small' must count as a Skousen line start"
    print(f"verses skipped (words differ from Skousen's): {skipped}\n")
    print("| opener | Skousen starts a line | Skousen keeps it mid-line | share line-start |")
    print("|---|---|---|---|")
    for cls in ("for", "because", "that + may/might"):
        a, b = tally[(cls, "line start")], tally[(cls, "mid-line")]
        print(f"| {cls} | {a} | {b} | {100 * a / max(1, a + b):.0f}% |")


if __name__ == "__main__":
    main()
