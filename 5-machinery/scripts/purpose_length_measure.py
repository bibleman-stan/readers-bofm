"""Purpose-length measurement (atu-method 2026-12-04, after Stan's 1 Ne 5:6; report only): does Skousen keep an
INFINITIVAL purpose with its main clause longer than a FINITE one? The canon is in tension: m119's row keeps the
infinitival purpose joined; framework l.186 folds every purpose into one capped keep-reason; m122's 17 was fitted on
finite "that" anchors only.

Sites: a purpose clause AFTER its governing verb (advcl), on the parse (a61 overlay applied):
  finite      - opened by "that" with may / might / mayest / mightest, or by "lest" (also "in order that", "so that")
  infinitival - opened by "to" (also "for to", "in order to"), an advcl, not a complement (xcomp / ccomp are out)
Joined length J: words from the start of the published (v5, read-aloud) line holding the governing verb to the end of
the purpose clause - the line the join makes, the clause counted whole (m122 as atu-method ruled Q1). Bins: <=15, 16-17,
18-19, 20-22, 23+. Per bin: n, Skousen's break rate before the opener (verses whose words match his), and the
published edition's. Stan's lines of each kind are listed (his anchors / must-nots / must-joins and today's rulings).

Third-party rule: per-site Skousen columns go only to --local (scratchpad); the committed report has counts and rates.

Calibration (m23): must classify 1 Ne 5:6 "to obtain" as infinitival with J = 19, and 1 Ne 4:36 "lest" as finite.

usage: purpose_length_measure.py --out <report.md> --local <local_report.md>"""
import sys, io, re, contextlib
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
SK = REPO / "data/text-files/v1-skousen-breaks"
MODAL = ("may", "might", "mayest", "mightest")
BINS = [(0, 15, "<=15"), (16, 17, "16-17"), (18, 19, "18-19"), (20, 22, "20-22"), (23, 999, "23+")]
# Stan's purpose lines ruled today, beside the anchor lists (verse -> (opener, breaks?))
STAN_TODAY = {"1nephi 5:6": ("to obtain", False), "1nephi 4:36": ("lest", True)}


DEGREE_EXCLUDED = []      # result / degree that-clauses the detector now leaves out (context), for the report


def rel(by, k):
    return (by[k].deprel or "").split(":")[0]


def sites(s):
    """(kind, governor id, first token of the purpose clause, last token, opener text) for each trailing purpose clause."""
    by, kids, span = sp._tree(s)
    out = []
    for k, t in by.items():
        if rel(by, k) != "advcl" or not t.head or int(t.head) not in by:
            continue
        gv = int(t.head)
        lo, hi = span[k]
        while lo in by and by[lo].upos == "PUNCT":
            lo += 1
        if lo <= gv:
            continue                                   # fronted: not a trailing purpose
        marks = [(by[c].form or "").lower() for c in kids[k] if rel(by, c) == "mark"]
        aux = {(by[c].form or "").lower() for c in kids[k] if rel(by, c) == "aux"}
        w0 = (by[lo].form or "").lower()
        w01 = " ".join((by[j].form or "").lower() for j in (lo, lo + 1) if j in by)
        if "lest" in marks:
            kind = "finite"
        elif "that" in marks and aux & set(MODAL):
            # a result / degree clause is no purpose (atu-method 2026-12-05, a detector defect): a that-clause licensed by a
            # degree word on a GRADABLE word before it - "so" modifying an adjective or adverb ("so great that"), "such"
            # on a noun ("such a … that") - or opened by insomuch / inasmuch. Not an anaphoric "so" on a verb ("for so was
            # it prepared …, that", Alma 37:46 = "thus"), "even so" answering "as" (Mosiah 2:27), nor the "so" of "if it so
            # be" (Ether 1:38, Enos 1:13): those clauses are purpose. "so that" opening the clause stays a purpose opener
            prev = max((j for j in by if j < lo and by[j].upos != "PUNCT"), default=None)
            def _hd(d):
                return int(by[d].head) if by[d].head and int(by[d].head) in by else None
            graded = False
            for d in by:
                if d >= lo or _hd(d) is None:
                    continue
                w, H = (by[d].form or "").lower(), _hd(d)
                # so + a gradable word that is the clause's governor, or modifies it ("did so much that": so > much > did)
                # (not where the gradable word heads a clause of its own: Mosiah 2:7 "the multitude being so great that king
                # Benjamin could not teach them … he caused a tower to be erected, that thereby his people might hear" - the
                # result clause hangs on 'great'; the purpose clause on 'caused' is purpose)
                mod = (by[H].deprel or "").split(":")[0] in ("advmod", "amod", "obj", "obl", "nmod", "det")
                if w == "so" and d != prev and (by[d].deprel or "").startswith("advmod") and by[H].upos in ("ADJ", "ADV") \
                        and (H == gv or (mod and _hd(H) == gv)):
                    graded = True
                # such on the governing noun, or on a noun that modifies / completes the governor ("such a … that")
                if w == "such" and (H == gv or (mod and _hd(H) == gv)):
                    graded = True
            if prev is not None and (by[prev].form or "").lower() in ("insomuch", "inasmuch"):
                graded = True
            if graded:
                DEGREE_EXCLUDED.append(" ".join(by[j].form for j in range(max(1, lo - 6), lo + 6) if j in by))
                continue
            kind = "finite"
        elif "to" in marks and not any(rel(by, c) == "nsubj" for c in kids[k]):
            kind = "infinitival"
        else:
            continue
        opener = w01 if w01 in ("for to", "in order", "so that") else w0
        last = max(j for j in range(lo, hi + 1) if j in by and by[j].upos != "PUNCT")
        out.append((kind, gv, lo, last, opener, by))
    return out


def stan_col(bk, cv, line_start):
    key = f"{bk} {cv[0]}:{cv[1]}"
    ls = line_start.lower()
    if key in STAN_TODAY and ls.startswith(STAN_TODAY[key][0]):
        return "breaks" if STAN_TODAY[key][1] else "joins"
    for variants in ss.ANCHORS_SPLIT.get((bk, cv), []):
        if any(ph.startswith(" ".join(ls.split()[:3])) or ls.startswith(ph) for ph in variants):
            return "breaks"
    for m in ss.MUST_NOT:
        if m[0] == bk and m[1] == cv and ls.startswith(m[2]):
            return "joins"
    for m in getattr(ss, "MUST_JOIN", []):
        if m[0] == bk and m[1] == cv and any(ls.startswith(x) for x in m[2][1:]):
            return "joins"
    return ""


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    local = Path(sys.argv[sys.argv.index("--local") + 1])
    rows, skipped = [], 0
    for bk, src in g.BOOKFILE.items():
        stem = Path(src).stem.lower()
        f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
        fs = sc.skousen_file(f, SK)
        pub = sc.verses(f)
        skv = sc.verses(fs) if fs else {}
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        for ref, lines in pub.items():
            cv = tuple(int(x) for x in ref.split(":"))
            if cv not in p:
                continue
            ss.CURRENT_VERSE = f"{bk} {ref}"
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            starts, acc = [], 0
            for l_ in lines:
                starts.append(acc); acc += len(ss.al(l_))
            pb = sc.breaks(lines)
            ls = skv.get(ref)
            sk_ok = ls is not None and sc.al(" ".join(ls)) == sc.al(j)
            sb = sc.breaks(ls) if sk_ok else None
            for s in p[cv]:
                for kind, gv, lo, last, opener, by in sites(s):
                    if any(id(by[x]) not in v.off for x in (gv, lo, last)):
                        continue
                    o, og, oe = v.off[id(by[lo])], v.off[id(by[gv])], v.off[id(by[last])]
                    li = max(n for n, st in enumerate(starts) if st <= og)
                    line_start_off = starts[li]
                    words = [x for x in s if x.upos != "PUNCT" and id(x) in v.off and line_start_off <= v.off[id(x)] <= oe]
                    words += [x for s2 in p[cv] if s2 is not s for x in s2
                              if x.upos != "PUNCT" and id(x) in v.off and line_start_off <= v.off[id(x)] <= oe]
                    J = len(" ".join(x.form for x in words).split())
                    lstart = next((lines[n] for n, st in enumerate(starts) if st == o), "")
                    rows.append({"verse": f"{bk} {ref}", "kind": kind, "opener": opener, "J": J, "pub": o in pb,
                                 "sk": (o in sb) if sk_ok else None,
                                 "stan": stan_col(bk, cv, lstart if lstart else " ".join(x.form for x in s if id(x) in v.off and v.off[id(x)] >= o)[:60]),
                                 "ctx": " ".join(x.form for x in s if id(x) in v.off and o <= v.off[id(x)] <= oe)[:70]})
            if not sk_ok:
                skipped += 1
    c56 = [r for r in rows if r["verse"] == "1nephi 5:6" and r["opener"] == "to"]
    assert c56 and c56[0]["kind"] == "infinitival" and c56[0]["J"] == 19, f"calibration: 1 Ne 5:6 'to obtain' infinitival, J=19 ({c56})"
    c436 = [r for r in rows if r["verse"] == "1nephi 4:36" and r["opener"] == "lest"]
    assert c436 and c436[0]["kind"] == "finite", f"calibration: 1 Ne 4:36 'lest' finite ({c436})"
    # the degree exclusion (atu-method 2026-12-05): result / degree that-clauses are no purpose; a plain that … may is
    # the four first flagged were misread (readers-bofm's own rough flag): an anaphoric so, even so, if it so be - their
    # that-clauses are purpose and must stay counted (Enos 1:13's is misheaded by the parse on 'power', opener 'even')
    for v_ in ("alma 37:46", "ether 1:38", "mosiah 2:27", "mosiah 18:10"):
        assert any(r["verse"] == v_ and r["kind"] == "finite" for r in rows), \
            f"calibration: {v_}'s purpose that-clause is not counted"
    # must-not-purpose: a planted 'so great that … might' (so advmod of an ADJ governor)
    class _T:
        def __init__(s, i, f, h, r, u):
            s.id, s.form, s.head, s.deprel, s.upos = i, f, h, r, u
    pl = [_T(1, "it", 3, "nsubj", "PRON"), _T(2, "so", 4, "advmod", "ADV"), _T(3, "was", 4, "cop", "AUX"),
          _T(4, "great", 0, "root", "ADJ"), _T(5, "that", 8, "mark", "SCONJ"), _T(6, "they", 8, "nsubj", "PRON"),
          _T(7, "might", 8, "aux", "AUX"), _T(8, "fall", 4, "advcl", "VERB")]
    pl[0].id, pl[0].head = 1, 4
    assert not sites(pl), f"calibration: a planted 'so great that … might' counted as purpose ({sites(pl)})"
    out = ["# Purpose clauses: Skousen's break rate by the joined line's length, finite vs infinitival (report only)", "",
           "atu-method 2026-12-04, after Stan's 1 Ne 5:6. Sites: a trailing purpose clause (advcl) after its verb, on the parse. "
           "J = words from the start of the published read-aloud line holding the governing verb to the end of the purpose "
           "clause (the clause counted whole). Rates = share of sites with a break before the opener; Skousen's only on verses "
           "whose words match his. Counts and rates only (third-party rule). Tool: `5-machinery/scripts/purpose_length_measure.py`.", "",
           "| kind | J | n | Skousen n | Skousen breaks | published breaks |", "|---|---|---|---|---|---|"]
    for kind in ("finite", "infinitival"):
        for lo_, hi_, lab in BINS:
            b = [r for r in rows if r["kind"] == kind and lo_ <= r["J"] <= hi_]
            bs = [r for r in b if r["sk"] is not None]
            rate = lambda xs, key: f"{sum(1 for r in xs if r[key]) / len(xs):.0%} ({sum(1 for r in xs if r[key])})" if xs else "-"
            out.append(f"| {kind} | {lab} | {len(b)} | {len(bs)} | {rate(bs, 'sk')} | {rate(b, 'pub')} |")
    stan = [r for r in rows if r["stan"]]
    out += ["", f"## Stan's lines at a purpose site ({len(stan)})", "", "| verse | kind | opener | J | Stan | purpose clause |", "|---|---|---|---|---|---|"]
    out += [f"| {r['verse']} | {r['kind']} | {r['opener']} | {r['J']} | {r['stan']} | {r['ctx']} |" for r in sorted(stan, key=lambda r: (r['kind'], r['J']))]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    loc = ["# LOCAL ONLY (Skousen per site) - never commit", "", "| verse | kind | opener | J | Skousen breaks | published | Stan | clause |", "|---|---|---|---|---|---|---|---|"]
    loc += [f"| {r['verse']} | {r['kind']} | {r['opener']} | {r['J']} | {'' if r['sk'] is None else ('yes' if r['sk'] else 'no')} | "
            f"{'yes' if r['pub'] else 'no'} | {r['stan']} | {r['ctx']} |" for r in sorted(rows, key=lambda r: (r['kind'], r['J'], r['verse']))]
    local.write_text("\n".join(loc) + "\n", encoding="utf-8")
    print(len(rows), "sites;", sum(1 for r in rows if r["kind"] == "finite"), "finite;", sum(1 for r in rows if r["kind"] == "infinitival"),
          "infinitival; verses not matching Skousen:", skipped)
    print(f"result / degree that-clauses left out: {len(DEGREE_EXCLUDED)}")
    for x in DEGREE_EXCLUDED:
        print("   ", x)


if __name__ == "__main__":
    main()
