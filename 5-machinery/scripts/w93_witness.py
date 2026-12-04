"""w93 witness (atu-nlp-wiki a9ecfec, UNAUDITED; atu-method's request 2026-12-04). Report only - builds nothing.

w93: framework l.80's noun-complement bar covers only RESTRICTIVE appositive that-clauses; "this / these" + an abstract
head + a that-clause reads nonrestrictive and opens an S-c seam ("for this cause-- / that I might obtain", 1 Ne 4:17).
This lists every "this / these" + noun + appositive that-clause in the read-aloud band (v5): the that-clause is the
noun's acl with the mark "that", or - the same construction misparsed - a "that"-marked clause starting right after the
noun (only punctuation between) hung elsewhere. Per item: the published layout at the seam (break before "that" or
not), whether it is fronted (the noun before its governor) or after its verb, any Stan line or pin, and the engine's
current reason there. Skousen's layout is third-party: the committed report carries his COUNTS only; the per-verse
column goes to --local (keep it out of git).

usage: w93_witness.py --out <report.md> --local <skousen_column.md>"""
import sys, io, re, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
PINS = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])


def v5_verses(book):
    stem = Path(g.BOOKFILE[book]).stem.lower()
    f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
    return f, {tuple(int(x) for x in k.split(":")): v for k, v in sc.verses(f).items()}


def find(sent):
    by = {int(t.id): t for t in sent if str(t.id).isdigit()}
    kids = {}
    for t in by.values():
        if t.head and int(t.head) in by:
            kids.setdefault(int(t.head), []).append(int(t.id))
    out = []
    for n, t in by.items():
        if t.upos not in ("NOUN", "PROPN"):
            continue
        dets = [(by[c].form or "").lower() for c in kids.get(n, []) if (by[c].deprel or "").startswith("det")]
        if not any(d in ("this", "these") for d in dets):
            continue
        for k, c in by.items():
            if k <= n:
                continue
            mk = [m for m in kids.get(k, []) if (by[m].deprel or "") == "mark" and (by[m].form or "").lower() == "that"]
            if not mk:
                continue
            first = min([k] + [j for j in ss._sub_ids(k, kids) if j in by and by[j].upos != "PUNCT"])
            hung_on_noun = c.head and int(c.head) == n and (c.deprel or "").split(":")[0] in ("acl", "ccomp", "appos")
            adjacent = all(j in by and by[j].upos == "PUNCT" for j in range(n + 1, first))
            if hung_on_noun or adjacent:
                gov = by.get(int(t.head)) if t.head else None
                in_pp = any((by[m].deprel or "") == "case" for m in kids.get(n, []))
                tier = 1 if (hung_on_noun or in_pp) else 2
                out.append((tier, n, first, "acl on the noun" if hung_on_noun else "misparsed (hung on " + (by[int(c.head)].form if c.head and int(c.head) in by else "?") + ")",
                            "fronted" if gov is not None and int(gov.id) > n else "after its verb"))
                break
    return out


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    local = Path(sys.argv[sys.argv.index("--local") + 1])
    anchors = {f"{b} {c[0]}:{c[1]}" for b, c in ss.ANCHORS_SPLIT}
    rows, sk_rows, sk_n = [], [], {}
    for bk in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        f5, pub = v5_verses(bk)
        fs = sc.skousen_file(f5, sc.SKOUSEN)
        skv = sc.verses(fs) if fs else {}
        for cv in sorted(pub):
            if cv not in p:
                continue
            ss.CURRENT_VERSE = f"{bk} {cv[0]}:{cv[1]}"
            lines = pub[cv]
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            for s in p[cv]:
                for tier, n, first, how, place in find(s):
                    tok = next(x for x in s if str(x.id).isdigit() and int(x.id) == first)
                    o = v.off.get(id(tok))
                    if o is None:
                        continue
                    pub_break = o in sc.breaks(lines)
                    c = [(ty, s_, i_) for oo, ty, s_, i_ in v.cands if oo == o]
                    why = " ".join(ss.score(v, 0, o, len(ss.al(j)), *c[0])[2]) if c else "no seam"
                    key = f"{bk} {cv[0]}:{cv[1]}"
                    noun = next(x for x in s if str(x.id).isdigit() and int(x.id) == n).form
                    stan = [nm for nm, S in (("ANCHORS_SPLIT", anchors), ("STAN_OV", ss.STAN_OV_VERSES), ("final pin", PINS)) if key in S]
                    rows.append((key, noun, how, place, "break" if pub_break else "joined", why[:150], ", ".join(stan), tier))
                    ls = skv.get(f"{cv[0]}:{cv[1]}")
                    if ls is None or ss.al(" ".join(ls)) != ss.al(j):
                        sk = "words differ"
                    else:
                        sk = "break" if o in sc.breaks(ls) else "join"
                    sk_n[(tier, sk)] = sk_n.get((tier, sk), 0) + 1
                    sk_rows.append(f"| {key} | {noun} | tier {tier} | {sk} |")
    # calibration: must find 1 Ne 4:17 "this cause-- / that I might obtain"
    assert any(r[0] == "1nephi 4:17" and r[1] == "cause" for r in rows), "calibration: w93 witness must find 1 Ne 4:17 'this cause … that'"
    from collections import Counter
    t1 = [r for r in rows if r[7] == 1]
    t2 = [r for r in rows if r[7] == 2]
    skc = lambda t: ", ".join(f"{k[1]} {v}" for k, v in sorted(sk_n.items()) if k[0] == t)
    out = [f"# w93 witness - this / these + noun + appositive that-clause, read-aloud band", "",
           "Report only (w93 unaudited). Published = a break before \"that\" in v5. Skousen is third-party: counts only here; "
           "the per-verse column is local.", "",
           "**Tier 1** - the that-clause is the noun's acl, or the noun sits in a prepositional phrase (\"for this cause-- that\"): "
           f"{len(t1)} items. Published {dict(Counter(r[4] for r in t1))}; placement {dict(Counter(r[3] for r in t1))}; Skousen: {skc(1)}.", "",
           "**Tier 2** - a that-clause right after a this / these noun that is not in a PP (mostly a purpose or complement clause after an "
           f"object, \"these things, that ye may know\"): {len(t2)} items, listed by head only. Published {dict(Counter(r[4] for r in t2))}; "
           f"Skousen: {skc(2)}. Heads: " + ", ".join(f"{h} {c}" for h, c in Counter(r[1].lower() for r in t2).most_common()), "",
           "Alma 55:19 \"and for this cause he might not bring…\" has no that-clause (an asyndetic clause after the frame), so it is outside the class.", "",
           "## Tier 1", "", "| verse | noun | parse | placement | published | engine's reason at the seam | Stan line / pin |", "|---|---|---|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |" for r in t1]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    local.write_text("# w93 - Skousen column (LOCAL ONLY, third-party arrangement)\n\n| verse | noun | Skousen |\n|---|---|---|\n" + "\n".join(sk_rows) + "\n", encoding="utf-8")
    print("\n".join(out[:6]))


if __name__ == "__main__":
    main()
