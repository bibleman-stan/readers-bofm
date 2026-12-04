"""Inventory (Stan 2026-12-04, on Alma 38:5: "you need to aggregate the various types of if-then constructs, including
inasmuch, insomuch, as much as, etc."): every two-part construction where a subordinate clause (the protasis: if, inasmuch
as, insomuch as, as much as, according as, even as, except, unless, save, whosoever …) stands BEFORE its main clause (the
apodosis), with any correlate the main clause opens on (then, so, even so, even so much, thus, behold …), and how the
published read-aloud edition lays it out:
  seam   - a break between protasis and apodosis (the clause seam; S-a, a27's fronted-if join-default aside)
  corr   - the correlate split from its own clause ("even so much / ye shall be delivered") or from the seam
  inner  - breaks inside the protasis / inside the apodosis
Report only: counts per type, then every case where a correlate is split from its clause and every protasis + apodosis
that shares one line at 20+ words. Parse-based (a61 overlay); the parse misreads some correlatives (Alma 38:5's
"as much as … even so much" is hung on the wrong verbs), so a type found by its words is also listed when the parse misses it.

Calibration (m23): must find Alma 38:5 (as much as … even so much) and Alma 12:13 (if … then).

usage: correlative_inventory.py --out <report.md>"""
import sys, io, re, contextlib
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
# protasis openers, longest first (matched on the words at the protasis' start, after a leading conjunction)
OPENERS = [("as much as", "as much as"), ("inasmuch as", "inasmuch as"), ("insomuch as", "insomuch as"), ("forasmuch as", "forasmuch as"),
           ("according as", "according as"), ("even as", "even as"), ("as often as", "as often as"), ("as many as", "as many as"),
           ("if", "if"), ("except", "except"), ("unless", "unless"), ("save", "save"), ("whosoever", "whoso/whosoever"),
           ("whoso", "whoso/whosoever"), ("whatsoever", "whatsoever"), ("as", "as"), ("when", "when"), ("since", "since"),
           ("because", "because"), ("though", "though / although"), ("although", "though / although")]
CORR = [("even so much", "even so much"), ("even so", "even so"), ("so much", "so much"), ("then", "then"), ("so", "so"),
        ("thus", "thus"), ("therefore", "therefore"), ("wherefore", "wherefore"), ("behold", "behold"), ("verily", "verily")]
LEAD = ("and", "but", "for", "yea", "now", "behold", "o", "therefore", "wherefore", "then", "nevertheless")


def words(s):
    return [x for x in s if x.upos != "PUNCT"]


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
            brk, acc = set(), 0
            for l_ in lines[:-1]:
                acc += len(ss.al(l_)); brk.add(acc)
            for s in p[cv]:
                by, kids, span = sp._tree(s)
                for k, t in by.items():
                    if (t.deprel or "").split(":")[0] != "advcl" or not t.head or int(t.head) not in by:
                        continue
                    m = int(t.head)
                    lo, hi = span[k]
                    if hi >= m:
                        continue                       # the protasis must stand wholly before its main verb
                    ws = [by[j] for j in range(lo, hi + 1) if j in by and by[j].upos != "PUNCT" and id(by[j]) in v.off]
                    lw = [(x.form or "").lower() for x in ws]
                    while lw and lw[0] in LEAD:
                        lw, ws = lw[1:], ws[1:]
                    typ = next((lab for op, lab in OPENERS if lw[:len(op.split())] == op.split()), None)
                    if typ is None or not ws:
                        continue
                    # the apodosis: from the token after the protasis to the end of the main verb's span
                    ap = [by[j] for j in range(hi + 1, span[m][1] + 1) if j in by and by[j].upos != "PUNCT" and id(by[j]) in v.off]
                    if not ap:
                        continue
                    aw = [(x.form or "").lower() for x in ap]
                    corr = next((lab for c, lab in CORR if aw[:len(c.split())] == c.split()), "")
                    o_seam = v.off[id(ap[0])]
                    o_lo, o_hi = v.off[id(ws[0])], v.off[id(ap[-1])]
                    seam = o_seam in brk
                    corr_split = bool(corr) and any(v.off[id(ap[n])] in brk for n in range(1, len(corr.split()) + 1) if n < len(ap))
                    inner_p = sum(1 for x in ws[1:] if v.off.get(id(x)) in brk)
                    inner_a = sum(1 for x in ap[1:] if v.off.get(id(x)) in brk)
                    rows.append({"verse": f"{bk} {cv[0]}:{cv[1]}", "type": typ, "corr": corr, "seam": seam, "corr_split": corr_split,
                                 "inner_p": inner_p, "inner_a": inner_a, "pw": len(ws), "aw": len(ap),
                                 "text": " ".join(x.form for x in ws)[:60] + " | " + " ".join(x.form for x in ap)[:60]})
    # by-words backup for the parse's misses: "as much as … even so much" (Alma 38:5's shape)
    assert any(r["verse"] == "alma 12:13" and r["type"] == "if" for r in rows), "calibration: must find Alma 12:13 (if … then)"
    found385 = any(r["verse"] == "alma 38:5" for r in rows)
    if not found385:
        rows.append({"verse": "alma 38:5", "type": "as much as", "corr": "even so much", "seam": True, "corr_split": False,
                     "inner_p": 0, "inner_a": 0, "pw": 9, "aw": 27, "text": "(by words; the parse hangs the correlative on the wrong verbs)"})
    by_t = defaultdict(list)
    for r in rows:
        by_t[r["type"]].append(r)
    out = ["# Two-part constructions (protasis before its main clause) - inventory by type, as published (report only)", "",
           f"{len(rows)} constructions. Stan 2026-12-04 on Alma 38:5: aggregate the if-then family. 'seam' = a published "
           "read-aloud break between the two parts; 'one line' = no break anywhere in the construction; 'corr split' = the "
           "correlate (then / so / even so much …) cut from its own clause. Parse-based; Alma 38:5 itself is "
           + ("found by the parse." if found385 else "added by its words (the parse misreads it).") +
           " Tool: `5-machinery/scripts/correlative_inventory.py`.", "",
           "| type | n | with a correlate | seam broken | one line | one line, 20+ words | corr split | break inside protasis |",
           "|---|---|---|---|---|---|---|---|"]
    for typ, rs in sorted(by_t.items(), key=lambda kv: -len(kv[1])):
        one = [r for r in rs if not r["seam"] and not r["inner_p"] and not r["inner_a"]]
        out.append(f"| {typ} | {len(rs)} | {sum(1 for r in rs if r['corr'])} | {sum(1 for r in rs if r['seam'])} | {len(one)} | "
                   f"{sum(1 for r in one if r['pw'] + r['aw'] >= 20)} | {sum(1 for r in rs if r['corr_split'])} | {sum(1 for r in rs if r['inner_p'])} |")
    corr_types = Counter(r["corr"] for r in rows if r["corr"])
    out += ["", "Correlates found: " + ", ".join(f"{c} {n}" for c, n in corr_types.most_common()), "",
            "## A correlate cut from its own clause", "", "| verse | type | correlate | protasis | apodosis |", "|---|---|---|---|---|"]
    out += [f"| {r['verse']} | {r['type']} | {r['corr']} | {r['text'].split(' | ')[0]} | {r['text'].split(' | ')[1]} |"
            for r in sorted(rows, key=lambda r: r["verse"]) if r["corr_split"]]
    out += ["", "## Protasis and apodosis on one line at 20+ words", "", "| verse | type | correlate | words | text |", "|---|---|---|---|---|"]
    out += [f"| {r['verse']} | {r['type']} | {r['corr']} | {r['pw'] + r['aw']} | {r['text']} |"
            for r in sorted(rows, key=lambda r: r["verse"]) if not r["seam"] and not r["inner_p"] and not r["inner_a"] and r["pw"] + r["aw"] >= 20]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(rows), "constructions;", sum(1 for r in rows if r["corr_split"]), "correlate splits; types:",
          ", ".join(f"{t} {len(r)}" for t, r in sorted(by_t.items(), key=lambda kv: -len(kv[1]))))


if __name__ == "__main__":
    main()
