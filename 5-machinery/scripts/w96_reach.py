"""w96 reach (atu-method 2026-12-04): for each of the 21 that-clauses the w93 review read nonrestrictive, whether a read-aloud
break falls before its "that" in the published edition (v5), the base simulation and the SEAM_W96 simulation, with
after / fronted, and Stan's lines. Skousen's break per site goes ONLY to --local (third-party rule); the committed report
carries his counts.

usage: w96_reach.py <base sim dir> <w96 sim dir> --out <report.md> --local <local.md>"""
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
SK = REPO / "data/text-files/v1-skousen-breaks"
FRONTED = {"2nephi 10:15", "alma 9:25", "helaman 12:22"}


def that_offsets(lines, head):
    """alnum offsets of each 'that' directly after the head noun (an optional dash / comma between)."""
    j = " ".join(lines)
    out = []
    for m in re.finditer(r"\b" + re.escape(head) + r"s?\b[\s,;:\-–—]*that\b", j, re.I):
        k = j.lower().index("that", m.start() + len(head))
        out.append(len(sc.al(j[:k])))
    return out


BOOKNAME = {"1 Nephi": "1nephi", "2 Nephi": "2nephi", "3 Nephi": "3nephi", "4 Nephi": "4nephi", "Words of Mormon": "words-of-mormon"}
assert set(BOOKNAME.values()) <= set(g.BOOKFILE), "BOOKNAME names a book the engine does not key"   # engine keys: "words-of-mormon"


def clause_starts(review_input):
    """(verse key, head) -> the clause's first words, from the w93 review input (the clause is marked ⟨ … ⟩)."""
    out = {}
    for it in json.loads(Path(review_input).read_text(encoding="utf-8")):
        bkname, cv = it["verse"].rsplit(" ", 1)
        key = f"{BOOKNAME.get(bkname, bkname.lower().replace(' ', ''))} {cv}"
        m = re.search(r"⟨(.*?)⟩", it["text"])
        if m:
            out[(key, it["head"].lower())] = " ".join(m.group(1).split()[:6])
    return out


def main():
    base, new = Path(sys.argv[1]), Path(sys.argv[2])
    outp = Path(sys.argv[sys.argv.index("--out") + 1]); local = Path(sys.argv[sys.argv.index("--local") + 1])
    starts_of = clause_starts(sys.argv[sys.argv.index("--review-input") + 1]) if "--review-input" in sys.argv else {}
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    holds = json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8"))["holds"]
    rows, cache = [], {}
    for key, head in sorted(ss.W96_NONRESTRICTIVE):
        bk, cvk = key.split(" ")
        stem = Path(g.BOOKFILE[bk]).stem.lower()
        f5 = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
        if f5 not in cache:
            cache[f5] = (sc.verses(f5), sc.verses(base / "oral" / f5.name), sc.verses(new / "oral" / f5.name),
                         sc.verses(sc.skousen_file(f5, SK)) if sc.skousen_file(f5, SK) else {})
        v5, b, n, sk = cache[f5]
        offs = that_offsets(v5[cvk], head)
        st = starts_of.get((key, head)) or starts_of.get((key, head + "s"))
        if st:
            A = sc.al(" ".join(v5[cvk]))
            p_ = A.find(sc.al(st))
            if p_ >= 0:
                offs = [p_]
        if not offs:
            rows.append((key, head, "?", None, None, None, None)); continue
        o = offs[0]
        skl = sk.get(cvk)
        sk_ok = skl is not None and sc.al(" ".join(skl)) == sc.al(" ".join(v5[cvk]))
        stan = "pinned" if key in pins else ("held" if key in holds else "")
        if key == "1nephi 4:17":
            stan = (stan + "; " if stan else "") + "Stan's m132 (v4 layout protected)"
        rows.append((key, head, "fronted" if key in FRONTED else "after", o in sc.breaks(v5[cvk]), o in sc.breaks(b[cvk]),
                     o in sc.breaks(n[cvk]), (o in sc.breaks(skl)) if sk_ok else None, stan))
    yn = lambda x: "" if x is None else ("break" if x else "joined")
    out = ["# w96 reach - the 21 reviewed-nonrestrictive that-clauses (report only)", "",
           "SEAM_W96: after its main clause's verb the that-clause takes the clause default (S-a); fronted, no default (the "
           "noun | that seam is S-c, below-the-clause activation); a21's purpose join-default reaches neither (l.250). "
           f"Layout changes (oral): **{sum(1 for r in rows if r[4] is not None and r[4] != r[5])}**. Skousen breaks before "
           f"\"that\" at {sum(1 for r in rows if r[6])} of {sum(1 for r in rows if r[6] is not None)} sites whose words match his "
           "(per-site column kept local). Tool: `5-machinery/scripts/w96_reach.py`.", "",
           "| verse | head | position | published | base sim | w96 sim | Stan / pin / hold |", "|---|---|---|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {yn(r[3])} | {yn(r[4])} | {yn(r[5])} | {r[7] if len(r) > 7 else ''} |" for r in rows]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    loc = ["# LOCAL ONLY - Skousen per site; never commit", "", "| verse | head | position | published | w96 sim | Skousen |", "|---|---|---|---|---|---|"]
    loc += [f"| {r[0]} | {r[1]} | {r[2]} | {yn(r[3])} | {yn(r[5])} | {yn(r[6])} |" for r in rows]
    local.write_text("\n".join(loc) + "\n", encoding="utf-8")
    print(len(rows), "sites")


if __name__ == "__main__":
    main()
