"""w93 witness, revised (atu-nlp-wiki 86f067a, UNAUDITED; atu-method's request 2026-12-04). Report only - builds nothing.

Candidates: an abstract head (the wiki's cause / intent / purpose / end / fact / reason class, with the near kin listed
below) or any "these" + noun, followed by a GAPLESS that-clause - "that" as a subordinator (mark), so the clause has no
gap, unlike a relative "that" - with any determiner, the clause standing right after the head's phrase or apart from it
(separated: other words between, the clause hung on the head's own clause). Per candidate: the parse's attachment
(appositive = the head's acl / appos; purpose = an advcl; complement = a ccomp; relative = acl:relcl), the published
layout at "that" (break or joined), any Stan line or pin, and the engine's current reason. Skousen is third-party:
counts only in the committed report, the per-verse column to --local. The one-line readings are added by hand to the
report (a judgment, not computed).

usage: w93_witness.py --out <report.md> --local <skousen_column.md> [--json <candidates.json>]"""
import sys, io, re, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
PINS = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
# the wiki's class (cause, intent, purpose, end, fact, reason) and its near kin: heads that name a content or a goal
ABSTRACT = {"cause", "causes", "intent", "intents", "purpose", "purposes", "end", "fact", "reason", "object", "design", "designs",
            "covenant", "oath", "promise", "decree", "desire", "desires", "hope", "sign", "token", "testimony", "witness",
            "assurance", "evidence", "knowledge", "belief", "commandment", "command", "condition", "manner", "proclamation"}
MUST = ["1nephi 4:17", "1nephi 4:36", "2nephi 10:15", "alma 46:21", "2nephi 31:17", "jacob 4:4", "mosiah 7:11", "mormon 3:20", "ether 4:1"]


def v5_verses(book):
    stem = Path(g.BOOKFILE[book]).stem.lower()
    f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
    return f, {tuple(int(x) for x in k.split(":")): v for k, v in sc.verses(f).items()}


def attach(c):
    rel = c.deprel or ""
    if rel == "acl:relcl":
        return "relative"
    r0 = rel.split(":")[0]
    return {"acl": "appositive", "appos": "appositive", "advcl": "purpose", "ccomp": "complement", "csubj": "subject clause",
            "parataxis": "parataxis", "conj": "conjunct"}.get(r0, r0)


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
        if (t.lemma or "").lower() not in ABSTRACT and (t.form or "").lower() not in ABSTRACT and "these" not in dets:
            continue
        # complex subordinators, not candidates (atu-method's ruling 2026-12-04, [ours]): "to the intent that" (purpose, a21;
        # Quirk p.998 "in order that") and "on condition that" (conditional, S-a like "if")
        w = lambda j: (by[j].form or "").lower() if j in by else ""
        if (w(n) == "intent" and w(n - 1) == "the" and w(n - 2) == "to" and w(n + 1) == "that") or \
                (w(n) in ("condition", "conditions") and w(n - 1) == "on" and w(n + 1) == "that"):
            continue
        phrase_end = max(j for j in ss._sub_ids(n, kids) if j in by and by[j].upos != "PUNCT")
        # the head's chain of governors (its clause), two steps up
        chain, a = [n], t
        for _ in range(3):
            if not a.head or int(a.head) not in by:
                break
            a = by[int(a.head)]; chain.append(int(a.id))
        quals = []
        for k in sorted(by):
            if k <= n:
                continue
            c = by[k]
            marks = [m for m in kids.get(k, []) if (by[m].deprel or "") == "mark" and (by[m].form or "").lower() == "that"]
            if not marks:
                continue
            governs_head = k in chain[1:]          # the parse makes the that-clause govern the head ("for this cause, that my
            #                                        covenants may be fulfilled", 2 Ne 10:15: "cause" obl of "fulfilled")
            # a later that-clause hung on an earlier verb-complement clause also qualifies ("suffered that ye should be
            # preserved, that I might inquire", Mosiah 7:11: "inquire" hangs on "preserved")
            nested = c.head and int(c.head) in {q["clause"] for vc, q in quals if vc} \
                and (by[int(c.head)].lemma or "").lower() not in ss.SAYKNOW
            # ... but not the complement of a say / know verb inside it ("that ye may know that ye must all stand",
            # Mormon 3:20 - "stand" is what they know, not the content of "this cause")
            if not governs_head and not nested and (not c.head or int(c.head) not in chain):
                continue
            first = min(marks) if governs_head else min(j for j in ss._sub_ids(k, kids) if j in by and by[j].upos != "PUNCT")
            # the window is measured on where the clause starts ("that"), not its head (3 Ne 21:6: "repent" lies 16 on)
            if first <= n or first > phrase_end + 20:
                continue
            # the wiki's revision (86f067a+): a verb's complement standing between the head and the clause is not the
            # candidate ("for this cause … suffered that I should…, that I might inquire", Mosiah 7:11: the clause that goes
            # with "cause" is the second) - it is passed over when a later that-clause qualifies; a lone one stays (Mormon
            # 3:20 "for this cause I write unto you, that ye may know" - parsed ccomp of "write", the only clause)
            verb_compl = not nested and (c.deprel or "").split(":")[0] == "ccomp" and c.head and int(c.head) in by and n < int(c.head) < first \
                and by[int(c.head)].upos in ("VERB", "AUX")
            gap = [j for j in range(phrase_end + 1, first) if j in by and by[j].upos != "PUNCT"]
            quals.append((verb_compl, {"clause": k, "n": n, "first": first, "attach": ("governs the head (" + attach(c) + ")") if governs_head else attach(c) + ("" if int(c.head) == n else f" (hung on '{by[int(c.head)].form}')"),
                                       "separated": bool(gap), "these": "these" in dets}))
        if quals:
            pick = next((q for vc, q in quals if not vc), None) if quals[0][0] else quals[0][1]
            out.append(pick or quals[0][1])
    return out


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    local = Path(sys.argv[sys.argv.index("--local") + 1])
    js = Path(sys.argv[sys.argv.index("--json") + 1]) if "--json" in sys.argv else None
    anchors = {f"{b} {c[0]}:{c[1]}" for b, c in ss.ANCHORS_SPLIT}
    rows, sk_rows, skn = [], [], {}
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
            ss.CURRENT_VERSE = key = f"{bk} {cv[0]}:{cv[1]}"
            lines = pub[cv]
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            for s in p[cv]:
                for d in find(s):
                    tok = next(x for x in s if str(x.id).isdigit() and int(x.id) == d["first"])
                    head = next(x for x in s if str(x.id).isdigit() and int(x.id) == d["n"])
                    o = v.off.get(id(tok))
                    if o is None:
                        continue
                    c = [(ty, s_, i_) for oo, ty, s_, i_ in v.cands if oo == o]
                    why = " ".join(ss.score(v, 0, o, len(ss.al(j)), *c[0])[2]) if c else "no seam"
                    stan = [nm for nm, S in (("ANCHORS_SPLIT", anchors), ("STAN_OV", ss.STAN_OV_VERSES), ("final pin", PINS)) if key in S]
                    ls = skv.get(f"{cv[0]}:{cv[1]}")
                    sk = "words differ" if ls is None or ss.al(" ".join(ls)) != ss.al(j) else ("break" if o in sc.breaks(ls) else "join")
                    skn[sk] = skn.get(sk, 0) + 1
                    wpos = len(ss.al(j[:0]))
                    ctx = j[max(0, j.lower().find((head.form or "").lower()) - 40):][:160]
                    rows.append({"verse": key, "head": head.form, "these": d["these"], "attach": d["attach"], "separated": d["separated"],
                                 "published": "break" if o in sc.breaks(lines) else "joined", "why": why[:140], "stan": ", ".join(stan),
                                 "context": ctx})
                    sk_rows.append(f"| {key} | {head.form} | {sk} |")
    found = {r["verse"] for r in rows}
    missing = [m for m in MUST if m not in found]
    assert "1nephi 4:17" in found, "calibration: the w93 witness must find 1 Ne 4:17"
    from collections import Counter
    out = ["# w93 witness, revised - abstract head / these + noun + gapless that-clause (read-aloud band)", "",
           "Report only (w93 as revised, atu-nlp-wiki 86f067a, unaudited). Published = a break before \"that\" in v5. Skousen is "
           f"third-party: counts only here (break {skn.get('break', 0)}, join {skn.get('join', 0)}, words differ {skn.get('words differ', 0)}); "
           "the per-verse column is local. Restrictive vs nonrestrictive is a review call (namely / i.e. test), not computed.", "",
           f"- {len(rows)} candidates; attachment by the parse: {dict(Counter(r['attach'].split(' (')[0] for r in rows))}; "
           f"separated {sum(r['separated'] for r in rows)}; these + noun {sum(r['these'] for r in rows)}; published {dict(Counter(r['published'] for r in rows))}",
           f"- requested verses not found by the detector: {', '.join(missing) or 'none'}", "",
           "| verse | head | these | parse attachment | separated | published | engine's reason at the seam | Stan line / pin | reading |",
           "|---|---|---|---|---|---|---|---|---|"]
    out += [f"| {r['verse']} | {r['head']} | {'yes' if r['these'] else ''} | {r['attach']} | {'yes' if r['separated'] else ''} | "
            f"{r['published']} | {r['why']} | {r['stan']} | |" for r in rows]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    local.write_text("# w93 revised - Skousen column (LOCAL ONLY, third-party arrangement)\n\n| verse | head | Skousen |\n|---|---|---|\n" + "\n".join(sk_rows) + "\n", encoding="utf-8")
    if js:
        json.dump(rows, open(js, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("\n".join(out[:7]))


if __name__ == "__main__":
    main()
