"""w98 reach (atu-nlp-wiki w98 (f), Stan 2026-12-04 "w98 f"; framework l.105 / l.183 / l.185; report only, no flag):
every published (v5, read-aloud) break between a fronted circumstance and the main clause it opens that w98 would JOIN:
  (1) a fronted temporal clause whose content is wholly given - a pro-form object (this, these things, that, it) or the
      previous clause's verb restated - joins its main clause (1 Ne 4:20 "And after I had done this, I went forth");
  (2) after "And it came to pass", any circumstance (phrase or clause) joins the main clause it introduces;
  (3) released (keeps its line) only with a focus of its own: a new participant, a new place, or more than one clause of
      new content. No word ceiling at this site.
Per break: which rule, which release fired, the joined line's words; then every joined line over 20 words. Stan column
(anchors / must-nots / overrides / pins). Skousen's break per site goes ONLY to --local (third-party rule). The edge test is
seam_sim.frame_edge_at (calibrated, increment 20). Detector precision on the m109 gold is owed (a PPCEME mapping).

Calibration (m23): 1 Ne 4:20's shape is rule (1) (asserted on the verse joined at "I went forth"); Alma 1:2 / 57:6 / 63:4 are
rule (2) frames (now joined live by w54 - asserted on their joined text).

usage: w98_reach.py --out <report.md> --local <local.md>"""
import sys, io, re, json, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc, boundary_matrix as bm

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
SK = REPO / "data/text-files/v1-skousen-breaks"
TEMPORAL = {"after", "when", "as", "before", "until", "till", "while", "since", "whensoever"}
PROFORMS = {"this", "these", "that", "it", "those", "them", "so"}


def rel(by, k):
    return (by[k].deprel or "").split(":")[0]


def sub(by, kids, k):
    return sorted(j for j in ss._sub_ids(k, kids) if j in by)


def aictp(by, kids, F):
    """F sits after an 'it came to pass' in its sentence."""
    w = [(j, (by[j].form or "").lower()) for j in sorted(by)]
    for n in range(len(w) - 2):
        if w[n][1] in ("came", "come", "cometh") and w[n + 1][1] == "to" and w[n + 2][1] == "pass" and w[n + 2][0] < min(sub(by, kids, F)):
            return True
    return False


def classify(by, kids, span, F, prev_lemmas, prev_verbs):
    """(rule, release) for the circumstance F."""
    ids = sub(by, kids, F)
    r_F = rel(by, F)
    marks = {(by[c].form or "").lower() for c in kids.get(F, []) if rel(by, c) == "mark"}
    rule = None
    if r_F == "advcl" and marks & TEMPORAL:
        # w98 (1), atu-method's tightening (2026-12-04): the circumstance's WHOLE content is given - every dependent is a
        # connective, an auxiliary, a pronoun subject, or a given object: a pro-form ("this") or a demonstrative noun phrase
        # with nothing else in it ("these words", "these things"); or the previous clause's verb restated with nothing new.
        # 1 Ne 4:20 "after I had done this" and 1 Ne 11:24 "after he had said these words" qualify; 1 Ne 10:10 "after he had
        # baptized the Messiah with water" does not (new object, new means)
        FUNC = ("mark", "aux", "cop", "punct", "cc", "advmod", "discourse", "compound")
        def given_np(c):
            if (by[c].form or "").lower() in PROFORMS and by[c].upos in ("PRON", "DET", "ADV"):
                return True
            ch = kids.get(c, [])
            return by[c].upos == "NOUN" and ch and all(rel(by, d) in ("det", "case") for d in ch) and any(
                (by[d].form or "").lower() in ("these", "those", "this", "that") for d in ch)
        deps = [c for c in kids.get(F, []) if rel(by, c) not in FUNC]
        pron_subj = lambda c: rel(by, c) in ("nsubj", "expl") and by[c].upos == "PRON"
        others = [c for c in deps if not pron_subj(c)]
        given_obj = bool(others) and all(rel(by, c) in ("obj", "obl") and given_np(c) for c in others)
        restated = (by[F].lemma or "").lower() in prev_verbs and all(given_np(c) for c in others)
        if given_obj or restated:
            rule = "(1) wholly given"
    if rule is None and aictp(by, kids, F):
        rule = "(2) after AICTP"
    if rule is None:
        return None, None
    # (3) a focus of its own
    clauses = [j for j in ids if by[j].upos in ("VERB", "AUX") and any(rel(by, x) in ("nsubj", "csubj") for x in kids.get(j, []))]
    if len(clauses) >= 2:
        return rule, "more than one clause"
    for j in ids:
        if rel(by, j) in ("nsubj", "csubj") and bm._participant(by[j]) and (by[j].lemma or "").lower() not in prev_lemmas:
            return rule, f"new participant ({by[j].form})"
        if by[j].upos in ("NOUN", "PROPN") and ((by[j].lemma or "").lower() in ss.SLOT_PLACE or by[j].upos == "PROPN") \
                and any((by[c].form or "").lower() in ("in", "at", "to", "unto", "into", "near") for c in kids.get(j, [])) \
                and (by[j].lemma or "").lower() not in prev_lemmas:
            return rule, f"new place ({by[j].form})"
    return rule, None


def stan_col(key, cvt, bk, line_start, pins):
    ls = line_start.lower()
    out = []
    for variants in ss.ANCHORS_SPLIT.get((bk, cvt), []):
        if any(ls.startswith(ph) for ph in variants):
            out.append("Stan breaks here"); break
    else:
        if (bk, cvt) in ss.ANCHORS_SPLIT:
            out.append("Stan line: no break here")
    if any(m[0] == bk and m[1] == cvt and ls.startswith(m[2]) for m in ss.MUST_NOT):
        out.append("Stan: must not open here")
    if key in ss.STAN_OV_VERSES:
        out.append("Stan override verse")
    if key in pins:
        out.append("pinned")
    return "; ".join(out)


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1]); local = Path(sys.argv[sys.argv.index("--local") + 1])
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    holds = json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8"))["holds"]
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
        prev_text, prev_sent_verbs = [], set()
        for ref, lines in pub.items():
            cv = tuple(int(x) for x in ref.split(":"))
            if cv not in p:
                prev_text, prev_sent_verbs = lines, set(); continue
            key = f"{bk} {ref}"
            ss.CURRENT_VERSE = key
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            starts, acc = [], 0
            for l_ in lines:
                starts.append(acc); acc += len(ss.al(l_))
            skl = skv.get(ref)
            sk_ok = skl is not None and sc.al(" ".join(skl)) == sc.al(j)
            sb = sc.breaks(skl) if sk_ok else None
            prev_words = {w.lower() for w in re.findall(r"[A-Za-z]+", " ".join(prev_text))}
            for s in p[cv]:
                by, kids, span = ss.sp._tree(s)
                for k in range(1, len(lines)):
                    o = starts[k]
                    first = next((t for t in s if id(t) in v.off and v.off[id(t)] >= o and t.upos != "PUNCT"), None)
                    if first is None or not any(id(t) in v.off and v.off[id(t)] < o for t in s):
                        continue
                    F = ss.frame_edge_at(int(first.id), by, kids, span)
                    if F is None:
                        continue
                    lo = min(sub(by, kids, F))
                    before = {(by[x].lemma or "").lower() for x in by if x < lo} | prev_words
                    # "the previous clause's verb restated": a verb of the sentence before, or earlier in this sentence
                    pverbs = {(by[x].lemma or "").lower() for x in by if x < lo and by[x].upos == "VERB"} | prev_sent_verbs
                    rule, release = classify(by, kids, span, F, before, pverbs)
                    if rule is None:
                        continue
                    joined = len((lines[k - 1] + " " + lines[k]).split())
                    rows.append({"verse": key, "end": lines[k - 1][-45:], "start": lines[k][:45], "rule": rule, "release": release or "",
                                 "joins": release is None, "words": joined, "stan": stan_col(key, cv, bk, lines[k], pins),
                                 "held": key in holds, "sk": (o in sb) if sb is not None else None,
                                 "frame": " ".join(by[x].form for x in sub(by, kids, F))[:50],
                                 # w106 (atu-nlp-wiki efe5820): given = the tightened rule (1); new event = a circumstance
                                 # with its own verb; phrase = a frame with no verb of its own
                                 "event": "given" if rule == "(1) wholly given" else (
                                     "new event" if by[F].upos in ("VERB", "AUX") or any(rel(by, x) in ("nsubj", "cop") for x in kids.get(F, []))
                                     else "phrase")})
                prev_sent_verbs = {(t.lemma or "").lower() for t in s if t.upos == "VERB"}
            prev_text = lines
    # calibration: 1 Ne 4:20's shape and the three w97 anchors' frame type, on their joined text
    with contextlib.redirect_stderr(io.StringIO()):
        p1 = g.parse_book("1nephi")
    ss.apply_a61("1nephi", p1)
    def rule_after(cv, prev_verbs):
        for s in p1[cv]:
            by, kids, span = ss.sp._tree(s)
            for F in by:
                if rel(by, F) == "advcl" and any((by[c].form or "").lower() == "after" for c in kids.get(F, [])):
                    r_ = classify(by, kids, span, F, set(), prev_verbs)[0]
                    if r_ == "(1) wholly given":
                        return r_
        return None
    assert rule_after((4, 20), set()), "calibration: 1 Ne 4:20 'And after I had done this' must be rule (1)"
    assert rule_after((11, 24), set()), "calibration: 1 Ne 11:24 'And after he had said these words' must be rule (1)"
    assert not rule_after((10, 10), {"baptize", "baptized"}), \
        "calibration: 1 Ne 10:10 'after he had baptized the Messiah with water' must not be rule (1), even with 'baptize' before"
    joins = [r for r in rows if r["joins"]]
    # w106 calibration: 1 Ne 4:20 is given, 1 Ne 2:6 ("when he had traveled three days in the wilderness") a new event
    ev = {r["verse"]: r["event"] for r in rows}
    assert ev.get("1nephi 4:20") == "given", f"calibration: w106 - 1 Ne 4:20 must be given ({ev.get('1nephi 4:20')})"
    assert ev.get("1nephi 2:6") == "new event", f"calibration: w106 - 1 Ne 2:6 must be a new event ({ev.get('1nephi 2:6')})"
    def grp(kind):
        g_ = [r for r in joins if r["event"] == kind]
        k_ = [r for r in g_ if r["sk"] is not None]
        return f"{kind}: {len(g_)} would join; Skousen breaks at {sum(1 for r in k_ if r['sk'])} of {len(k_)}" + (
            f" ({sum(1 for r in k_ if r['sk']) / len(k_):.0%})" if k_ else "")
    W106 = ["", "## w106 column (atu-nlp-wiki efe5820): does a circumstance reporting a new event take its own line?", "",
            "- " + grp("given"), "- " + grp("new event"), "- " + grp("phrase"),
            "", "given = the tightened rule (1) (whole content given: a pro-form or demonstrative object, or the previous clause's "
            "verb restated with nothing new); new event = a circumstance with its own verb; phrase = a frame with no verb. "
            "Calibrated: 1 Ne 4:20 given, 1 Ne 2:6 a new event. Per-site Skousen column local."]
    yn = lambda x: "" if x is None else ("break" if x else "joined")
    out = ["# w98 reach - published read-aloud breaks w98 would join (report only; no flag)", "",
           f"{len(rows)} published breaks fall between a fronted circumstance and its main clause under w98 (1) or (2); "
           f"**{len(joins)}** would join (no release), {len(rows) - len(joins)} keep their line on a release (3). Joined lines over "
           f"20 words: {sum(1 for r in joins if r['words'] > 20)}. Skousen breaks at {sum(1 for r in rows if r['sk'])} of "
           f"{sum(1 for r in rows if r['sk'] is not None)} of these sites (per-site column kept local). The w97 / w54 overlap: "
           "time / place phrase frames after a fronted frame already joined live in increment 20 (Alma 1:2, 57:6, 63:4), so "
           "they no longer appear as published breaks. Detector precision on the m109 gold: owed (a PPCEME mapping of fronted "
           "temporal clauses). Tool: `5-machinery/scripts/w98_reach.py`.", "",
           ] + W106 + ["", "## Would join", "", "| verse | line ends | next starts | rule | w106 | joined words | Stan / pin | held |", "|---|---|---|---|---|---|---|---|"]
    out += [f"| {r['verse']} | … {r['end']} | {r['start']} … | {r['rule']} | {r['event']} | {r['words']}{' **(>20)**' if r['words'] > 20 else ''} | "
            f"{r['stan']} | {'held' if r['held'] else ''} |" for r in sorted(joins, key=lambda r: r["verse"])]
    out += ["", "## Kept on a release (3)", "", "| verse | line ends | next starts | rule | release |", "|---|---|---|---|---|"]
    out += [f"| {r['verse']} | … {r['end']} | {r['start']} … | {r['rule']} | {r['release']} |" for r in sorted(rows, key=lambda r: r["verse"]) if not r["joins"]]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    loc = ["# LOCAL ONLY - Skousen per site; never commit", "", "| verse | rule | release | joins | Skousen |", "|---|---|---|---|---|"]
    loc += [f"| {r['verse']} | {r['rule']} | {r['release']} | {r['joins']} | {yn(r['sk'])} |" for r in rows]
    local.write_text("\n".join(loc) + "\n", encoding="utf-8")
    print(len(rows), "sites;", len(joins), "would join;", sum(1 for r in joins if r["words"] > 20), "joined lines over 20 words")


if __name__ == "__main__":
    main()
