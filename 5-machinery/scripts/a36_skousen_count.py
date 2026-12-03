"""m119 item 4 (atu-method 68d7135): a36 joins a sentence-initial reason "For" to the sentence before
when that sentence is ONE clause. How often does Skousen-2009 start a line at such a "For"? Uses a36's own
tests (bofm_decisions.for_job_join): the For is the clause's mark / cc; the sentence before has one clause
atom (the fabric's clause_atoms); not a series of For-reasons; not after a colon. Counts only.
Calibration (m23): 2 Ne 9:20, a36's own example, must be found. (Alma 30:13 is one sentence in the parse, so a36 never sees it.)
    PYTHONPATH=../atu-method python 5-machinery/scripts/a36_skousen_count.py"""
import sys, io, re, contextlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, bofm_generate as g, skousen_column as sc
from bofm_v1_fabric import clause_atoms

al = sc.al
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
tally, cal, skipped = Counter(), False, 0
CAL = ("2nephi", (9, 20))   # a36's own example: "O how great the holiness of our God! For he knoweth all things"
for book in g.BOOKFILE:
    with contextlib.redirect_stderr(io.StringIO()):
        parsed = g.parse_book(book)
    ss.apply_a61(book, parsed)
    ours = Path("data/text-files/v5-published") / g._published_target(book).name
    SK = sc.verses(sc.skousen_file(ours, sc.SKOUSEN))
    for (c, v), sents in parsed.items():
        sk = SK.get(f"{c}:{v}")
        toks = [t for s in sents for t in s if str(t.id).isdigit()]
        if not sk or al(" ".join(sk)) != al("".join(t.form or "" for t in toks)):
            skipped += 1; continue
        skb = sc.breaks(sk)
        start, acc = {}, 0
        for t in toks:
            start[id(t)] = acc; acc += len(al(t.form or ""))
        for si in range(1, len(sents)):
            cur, prev = sents[si], sents[si - 1]
            first = next((t for t in cur if re.search(r"\w", t.form or "")), None)
            if first is None or (first.form or "").lower() != "for" or (first.deprel or "").split(":")[0] not in ("mark", "cc"):
                continue
            pfirst = next((t for t in prev if re.search(r"\w", t.form or "")), None)
            if pfirst is not None and (pfirst.form or "").lower() == "for":
                continue
            if any((t.form or "") == ":" for t in prev[-2:]):
                continue
            n = len(clause_atoms(g.Sent(prev)))
            key = "one-clause sentence before (a36 joins)" if n == 1 else "two or more clauses before (a36 lets it stand)"
            line_start = start[id(first)] in skb
            tally[(key, line_start)] += 1
            if n == 1 and "--list" in sys.argv and tally[(key, line_start)] <= 3:
                print("case:", book, f"{c}:{v}", line_start, "|", " ".join(t.form for t in prev)[-50:], "|", " ".join(t.form for t in cur)[:40])
            if book == CAL[0] and (c, v) == CAL[1] and n == 1:
                cal = True
assert cal, "calibration: 2 Ne 9:20 (a36's own example) must be found as a one-clause-before case"
print(f"verses skipped (words differ): {skipped}\n")
print("| sentence before the For | Skousen starts a line | keeps it on the line | share line-start |")
print("|---|---|---|---|")
for key in ("one-clause sentence before (a36 joins)", "two or more clauses before (a36 lets it stand)"):
    a, b = tally[(key, True)], tally[(key, False)]
    print(f"| {key} | {a} | {b} | {100 * a / max(1, a + b):.0f}% |")
