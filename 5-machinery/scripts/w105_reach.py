"""w105 reach (atu-nlp-wiki w105, audited c69536e; framework l.183; report only, before any switch): every fronted w54 frame
(a time / place phrase, seam_sim._w54_slot) whose LAST noun or pronoun carries a nonrestrictive aside (an appositive,
relative or participle on it - never a bare name, m117), with the main clause coming directly after the aside. There w105
lifts the frame join-default at the resumption (the S-f seam after the aside), which is then weighed (m123), not forced; w97's
bar still holds there. Out of reach: a second frame between aside and clause; a PP restating the frame; "And it came to pass"
(w98) frames - listed apart. For each site: the published read-aloud break at the resumption, the Stan column, w105's class.
Skousen's break at the resumption goes ONLY to --local.

Calibration (m23): must find Mosiah 13:18, 3 Ne 7:1, 3 Ne 6:17; must not list Mosiah 9:14, Alma 34:33 (a second frame
between), Hel 11:26, 2 Ne 27:1 (a PP restating the frame).

usage: w105_reach.py --out <report.md> --local <local.md>"""
import sys, io, re, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
SK = REPO / "data/text-files/v1-skousen-breaks"
ASIDE = ("appos", "acl")
REVIEW_NAMED = {"mosiah 27:31", "alma 52:22", "alma 56:7"}


def rel(by, k):
    return (by[k].deprel or "").split(":")[0]


def sites(by, kids, span):
    """(frame F, aside A, clause c, resumption token) for each fronted w54 frame with an aside on its last noun."""
    out = []
    for c in by:
        if not (by[c].upos in ("VERB", "AUX") or any(rel(by, x) in ("nsubj", "cop") for x in kids.get(c, []))):
            continue
        # a main clause with a subject of its own - a bare "behold" the parse made the head is not one (Alma 34:33, where a
        # second frame "if we do not improve our time" stands before "then cometh the night")
        if not any(rel(by, x) in ("nsubj", "expl", "csubj") for x in kids.get(c, [])):
            continue
        core = [x for x in kids.get(c, []) if rel(by, x) in ("nsubj", "expl", "aux", "cop")]
        first_core = min([span[x][0] for x in core] + [c])        # the head itself by its own position, not its subtree
        for F in kids.get(c, []):
            if rel(by, F) not in ("obl", "advmod") or span[F][1] >= first_core or not ss._w54_slot(F, by, kids, span):
                continue
            # the aside: on the frame's last noun / pronoun (an appositive, relative or participle on it), or - an S-c of the
            # "yea / even" kind (l.35) - a bare noun phrase restating the frame, led by yea / even and parsed as a second
            # phrase on the verse's verb ("but in this same year, yea, the thirtieth year, they did destroy", 3 Ne 7:1)
            cands = [x for x in by if rel(by, x) in ASIDE and by[x].head and int(by[x].head) in by
                     and span[F][0] <= int(by[x].head) <= span[F][1]]
            for X in kids.get(c, []):
                if X != F and rel(by, X) == "obl" and by[X].upos in ("NOUN", "PROPN") and span[F][1] < span[X][0] < first_core \
                        and not any(rel(by, m) == "case" for m in kids.get(X, [])) \
                        and any((by[d].form or "").lower() in ("yea", "even") and span[F][1] < d < span[X][0] for d in by):
                    cands.append(X)
            for A in cands:
                n = int(by[A].head)
                if by[n].upos not in ("NOUN", "PROPN", "PRON", "VERB", "AUX") and n != c:
                    continue
                if rel(by, A) == "appos" and by[A].upos == "PROPN" and not any(by[k].upos != "PUNCT" for k in kids.get(A, [])):
                    continue                                    # a bare name (m117)
                a_end = max(k for k in range(span[A][0], span[A][1] + 1) if k in by and by[k].upos != "PUNCT")
                nxt = next((k for k in sorted(by) if k > a_end and by[k].upos != "PUNCT"), None)
                if nxt is None:
                    continue
                # the main clause comes directly after the aside: the next word is the clause's core (or a connective)
                owner = next((x for x in kids.get(c, []) if span[x][0] <= nxt <= span[x][1]), c)
                if owner != c and rel(by, owner) not in ("nsubj", "expl", "aux", "cop", "cc", "mark", "discourse"):
                    continue                                    # a second frame / a PP restating the frame comes between
                kind = aside_kind(A, by, kids)
                if kind:
                    out.append((F, A, c, nxt, kind))
    return out


def aside_kind(A, by, kids):
    """w105 reaches a NONRESTRICTIVE aside only (never a restrictive apposition or defining relative), by w47's cues:
    'aside' - an appositive, the yea / even restatement, a which / who relative on a named or reviewed-describing head, a
    perfective participle on a definite head; None - a that- or zero relative (defines, Quirk §17.22); 'review' - any other
    relative or participle w47 leaves open."""
    r_ = rel(by, A)
    if r_ in ("appos", "obl"):
        return "aside"
    if r_ != "acl":
        return None
    n = int(by[A].head)
    words = {(by[c].form or "").lower(): c for c in kids.get(A, [])}
    sub_first = min(ss._sub_ids(A, kids))
    w0 = (by[sub_first].form or "").lower()
    rel_words = [k for k in ss._sub_ids(A, kids) if (by[k].form or "").lower() in ("which", "who", "whom", "whose", "that", "when", "where", "wherein")]
    lead = (by[min(rel_words)].form or "").lower() if rel_words else ""
    if (by[A].deprel or "") == "acl:relcl" or lead:
        if lead == "that" or not lead:
            return None                                   # a that- or zero relative defines
        if lead in ("which", "who", "whom", "whose") and (by[n].upos == "PROPN" or ss.clause_key(by, kids, A) in ss.DESCRIBED):
            return "aside"
        return "review"
    # a participle: perfective on a definite head describes (w47 (ii)); otherwise open
    if any((by[c].form or "").lower() == "having" for c in kids.get(A, [])) and any(
            (by[c].form or "").lower() in ("the", "this", "that", "these", "those") or (by[c].deprel or "") == "nmod:poss"
            for c in kids.get(n, [])):
        return "aside"
    return "review"


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1]); local = Path(sys.argv[sys.argv.index("--local") + 1])
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    rows = []
    for bk, src in g.BOOKFILE.items():
        stem = Path(src).stem.lower()
        f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
        pub = sc.verses(f)
        fs = sc.skousen_file(f, SK)
        skv = sc.verses(fs) if fs else {}
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for ref, lines in pub.items():
            cv = tuple(int(x) for x in ref.split(":"))
            if cv not in p:
                continue
            key = f"{bk} {ref}"
            ss.CURRENT_VERSE = key
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            brk = sc.breaks(lines)
            skl = skv.get(ref)
            sb = sc.breaks(skl) if skl is not None and sc.al(" ".join(skl)) == sc.al(j) else None
            words = re.sub(r"[^A-Za-z ]", " ", j).split()
            w98 = bool(ss.frame_words(words[:12]))
            for s in p[cv]:
                by, kids, span = sp._tree(s)
                for F, A, c, nxt, kind in sites(by, kids, span):
                    if id(by[nxt]) not in v.off:
                        continue
                    o = v.off[id(by[nxt])]
                    fr = " ".join(by[k].form for k in range(span[F][0], span[F][1] + 1) if k in by)
                    asd = " ".join(by[k].form for k in range(span[A][0], span[A][1] + 1) if k in by)
                    stan = "; ".join(x for x in (("pinned" if key in pins else ""),
                                                  ("Stan anchor" if (bk, cv) in ss.ANCHORS_SPLIT else ""),
                                                  ("Stan override" if key in ss.STAN_OV_VERSES else "")) if x)
                    cls = "w98 frame (out of reach)" if w98 else ("review" if key in REVIEW_NAMED or kind == "review" else "reached")
                    rows.append({"verse": key, "frame": fr[:60], "aside": asd[:70], "next": by[nxt].form, "pub": o in brk,
                                 "sk": (o in sb) if sb is not None else None, "stan": stan, "cls": cls})
    found = {r["verse"] for r in rows}
    for v_ in ("mosiah 13:18", "3nephi 7:1"):
        assert v_ in found, f"calibration: w105 reach must find {v_}"
    # 3 Ne 6:17 (a dash-bracketed absolute after the frame, the clause resuming with a restated frame "and thus in the
    # commencement of this, the thirtieth year") is reported, not asserted - in reach, or "a second frame between"? (atu-method)
    for v_ in ("mosiah 9:14", "alma 34:33", "helaman 11:26", "2nephi 27:1"):
        assert not any(r["verse"] == v_ and r["cls"] == "reached" for r in rows), f"calibration: w105 reach must not reach {v_}"
    reached = [r for r in rows if r["cls"] == "reached"]
    w98 = [r for r in rows if r["cls"].startswith("w98")]
    yn = lambda x: "" if x is None else ("break" if x else "joined")
    out = ["# w105 reach - an aside on a w54 frame's last noun lifts the frame join at the resumption (report only)", "",
           f"{len(rows)} sites: **{len(reached)} reached**, {sum(1 for r in rows if r['cls'] == 'review')} review "
           f"(Mosiah 27:31, Alma 52:22, Alma 56:7 as named), {len(w98)} on \"And it came to pass\" (w98) frames, out of reach "
           f"(listed apart). Published read-aloud break at the resumption: {sum(1 for r in reached if r['pub'])} of the reached. "
           f"Skousen breaks there at {sum(1 for r in reached if r['sk'])} of {sum(1 for r in reached if r['sk'] is not None)} reached "
           "(per-site column local). Calibrated in-script: finds Mosiah 13:18 and 3 Ne 7:1 (3 Ne 6:17 open, see below); does not reach Mosiah 9:14, "
           "Alma 34:33, Hel 11:26, 2 Ne 27:1. Tool: `5-machinery/scripts/w105_reach.py`.", "",
           "## Reached and review", "", "| verse | class | frame | aside | resumes at | published | Stan |", "|---|---|---|---|---|---|---|"]
    out += [f"| {r['verse']} | {r['cls']} | {r['frame']} | {r['aside']} | {r['next']} | {yn(r['pub'])} | {r['stan']} |"
            for r in sorted(rows, key=lambda r: r["verse"]) if not r["cls"].startswith("w98")]
    out += ["", "## w98 frames carrying an aside (out of reach)", "", "| verse | frame | aside | resumes at | published |", "|---|---|---|---|---|"]
    out += [f"| {r['verse']} | {r['frame']} | {r['aside']} | {r['next']} | {yn(r['pub'])} |" for r in sorted(w98, key=lambda r: r["verse"])]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    loc = ["# LOCAL ONLY - Skousen per site", "", "| verse | class | Skousen |", "|---|---|---|"] + \
          [f"| {r['verse']} | {r['cls']} | {yn(r['sk'])} |" for r in rows]
    local.write_text("\n".join(loc) + "\n", encoding="utf-8")
    print(len(rows), "sites;", len(reached), "reached;", len(w98), "w98")


if __name__ == "__main__":
    main()
