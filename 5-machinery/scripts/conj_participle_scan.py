"""Typing-gap scan (atu-method 2026-12-04, Mosiah 29:45): a participle clause the parse hangs as a CONJUNCT with no
coordinator of its own ("his father died, being eighty and two years old" - "old" conj of "died", no cc), so the seam
before it is typed S-b (a member) instead of w60's S-a. Lists every such unit: opened by having / being (aux / cop) or
headed by an -ing / -ed / -en verb, no subject, no coordinator, after its governing verb; with the published
(v5, read-aloud) lines and whether a published break falls before it.

Calibration (m23): must find Mosiah 29:45 "being eighty"; must not list a coordinated participle with its own "and"
(Mosiah 18:10's "and ... being" is not asserted - any conj WITH a cc is out by construction).

usage: conj_participle_scan.py --out <report.md>"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"


def rel(by, k):
    return (by[k].deprel or "").split(":")[0]


def hits(s):
    by, kids, span = sp._tree(s)
    out = []
    for k, t in by.items():
        if rel(by, k) != "conj" or not t.head or int(t.head) not in by or int(t.head) >= span[k][0]:
            continue
        gv = by[int(t.head)]
        if gv.upos not in ("VERB", "AUX") and not any(rel(by, c) == "cop" for c in kids[int(t.head)]):
            continue                                       # governed by a predicate
        ch = kids[k]
        lo = span[k][0]
        while lo in by and by[lo].upos == "PUNCT":
            lo += 1
        # a coordinator counts only where it OPENS the conjunct: the parse hangs "eighty AND two" on "old" (Mosiah 29:45)
        if rel(by, lo) == "cc" or any(rel(by, c) in ("nsubj", "csubj", "expl", "mark") for c in ch):
            continue
        first = by.get(lo)
        opener = first is not None and (first.form or "").lower() in ("having", "being") and rel(by, lo) in ("aux", "cop")
        # a participle form, not a base verb that merely spells like one ("sing together", "lengthen thy cords", "hasten")
        part = t.upos == "VERB" and (t.form or "").lower().endswith(("ing", "ed", "en")) and lo == k \
            and (t.form or "").lower() != (t.lemma or "").lower()
        if opener or part:
            out.append((k, lo, by, span))
    return out


def finite_gov(by, kids, g_):
    """The governor is a finite clause head (a subject of its own, or a finite auxiliary / tensed form) - the unit is then a
    supplementive hung as its conjunct; a participle governor makes an asyndetic series of participles (a real member)."""
    # the parse carries no morphological features: finiteness is read from the tree
    t = by[g_]
    if any(rel(by, c) in ("nsubj", "csubj", "expl") for c in kids[g_]):
        return True
    if any(rel(by, c) == "aux" and (by[c].form or "").lower() in ss.AUX_FORMS for c in kids[g_]):
        return True
    f = (t.form or "").lower()
    if f.endswith("ing") or (f.endswith(("ed", "en")) and rel(by, g_) in ("advcl", "acl", "xcomp", "conj", "amod")):
        return False                       # a participle governor: an asyndetic series of participles
    return rel(by, g_) in ("root", "parataxis", "ccomp", "conj") and t.upos in ("VERB", "AUX")   # an imperative / bare finite


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    rows = []
    for bk, src in g.BOOKFILE.items():
        stem = Path(src).stem.lower()
        f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
        pub = {tuple(int(x) for x in k.split(":")): v for k, v in sc.verses(f).items()}
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for cv in sorted(pub):
            if cv not in p:
                continue
            lines = pub[cv]
            ss.CURRENT_VERSE = f"{bk} {cv[0]}:{cv[1]}"
            v = ss.Verse([" ".join(lines)], p[cv])
            starts, acc = set(), 0
            for l_ in lines[:-1]:
                acc += len(ss.al(l_)); starts.add(acc)
            for s in p[cv]:
                for k, lo, by, span in hits(s):
                    if id(by[lo]) not in v.off:
                        continue
                    o = v.off[id(by[lo])]
                    seg = " ".join(by[j].form for j in range(lo, span[k][1] + 1) if j in by)
                    prev = " ".join(by[j].form for j in range(max(1, lo - 6), lo) if j in by)
                    rows.append((f"{bk} {cv[0]}:{cv[1]}", prev, seg, o in starts, by[int(by[k].head)].form,
                                 finite_gov(by, sp._tree(s)[1], int(by[k].head))))
    assert any(r[0] == "mosiah 29:45" and r[2].startswith("being eighty") for r in rows), "calibration: must find Mosiah 29:45"
    brk = [r for r in rows if r[3]]
    fin = [r for r in rows if r[5]]
    out = ["# Participle clauses the parse hangs as a conjunct with no coordinator (typed S-b, not w60's S-a)", "",
           f"{len(rows)} units; a published read-aloud break falls before **{len(brk)}**. Found by tracing Mosiah 29:45 "
           "(atu-method 2026-12-04): its seam held only on D3b. Tool: `5-machinery/scripts/conj_participle_scan.py`.", "",
           f"**The typing gap is the first table:** {len(fin)} units ({sum(1 for r in fin if r[3])} at a published break) hung "
           "on a FINITE governor - a supplementive after its verb, which w60 types S-a. The second table is governed by a "
           "participle: an asyndetic series of participles (\"robbing, plundering, murdering, committing adultery\"), real "
           "members, out of the gap.", ""]
    for title, part in (("Finite governor (the gap)", fin), ("Participle governor (a series; not the gap)", [r for r in rows if not r[5]])):
        out += [f"## {title}", "", "| verse | before | participle clause | governor | published break before it |", "|---|---|---|---|---|"]
        out += [f"| {r[0]} | … {r[1]} | {r[2][:70]} | {r[4]} | {'yes' if r[3] else ''} |" for r in sorted(part, key=lambda r: (not r[3], r[0]))]
        out.append("")
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), "units;", len(brk), "at a published break")


if __name__ == "__main__":
    main()
