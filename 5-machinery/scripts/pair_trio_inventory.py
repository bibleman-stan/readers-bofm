"""Inventory of coordinated nominal pairs and trios (Stan via atu-method, 2026-12-04; W84 evidence, measurement only).

Unit: a coordination of 2 or 3 nominal members under W84's membership (like-category conjoins of one head, Quirk §13.82;
seam_sim._w84_series). Series of 4+ go to their own tab. Per unit: verse, member lemmas and text, word counts, coordinator
pattern (polysyndetic / asyndetic / mixed), a repeated determiner / possessive / preposition on every member, whether any
member has a dependent of its own under l.45's count, recurrence of the lemma set (any order, same order, reversed - Quirk
p.971's "virtually irreversible order"), member token frequencies and association (MI = log2(O/E), Brezina-2018
pp.94-95; E = f1*f2/N with N the book's nominal tokens and O the coordinations joining the two lemmas), distance in
verses to the previous occurrence of the set (Chafe's givenness), and the layout of the members (one line / split / uneven)
live (v5-published = oral), in the silent band of a run folder, and in Skousen's lines (LOCAL ONLY).

A set's occurrences include its appearance as consecutive members inside a longer series (1 Ne 2:4's five-member list holds
"gold, silver, precious things").

    python 5-machinery/scripts/pair_trio_inventory.py <silent_run_dir> <out_dir>    (venv python, PYTHONPATH=../atu-method)
writes <out_dir>/pair-trio-inventory.tsv (LOCAL: Skousen column) and <out_dir>/pair-trio-summary.md (counts only).
Calibration: 1 Ne 3:22's trinomial is linked across 2:4, 2:11, 3:22, 3:24; 2:10's "valley ... firm" is no series;
"gold" + "silver" report frequencies and an expected count."""
import sys, io, re, math, contextlib
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bofm_generate as g, seam_sim as ss, seam_probe as sp, skousen_column as sc

REPO = HERE.parents[1]
DETS = ("det", "nmod:poss", "det:predet")


def layout(lines, sents, seams_tok):
    """one line / split / uneven for the member seams (token objects opening members 2..n) in these lines."""
    j = " ".join(lines)
    v = ss.Verse([j], sents)
    starts, acc = set(), 0
    for ln in lines[:-1]:
        acc += len(ss.al(ln)); starts.add(acc)
    offs = [v.off.get(id(t)) for t in seams_tok]
    if any(o is None for o in offs):
        return "?"
    b = [o in starts for o in offs]
    return "one line" if not any(b) else "split" if all(b) else "uneven"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    silent_dir, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    units, freq, nominal_n, order = [], Counter(), 0, []
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(book)
        ss.apply_a61(book, p)
        name = g._published_target(book).name
        live = sc.verses(REPO / "data/text-files/v5-published" / name)
        silent = sc.verses(silent_dir / "silent" / name)
        skf = sc.skousen_file(REPO / "data/text-files/v5-published" / name, sc.SKOUSEN)
        sk = sc.verses(skf) if skf else {}
        for (c, vno), sents in sorted(p.items()):
            ref = f"{c}:{vno}"
            order.append((book, c, vno))
            for s in sents:
                by, kids, span = sp._tree(s)
                for t in s:
                    if ss._cat(t) == "N":
                        nominal_n += 1; freq[(t.lemma or "").lower()] += 1
                seen = set()
                for hh in sorted(by):
                    for k in kids.get(hh, []):
                        if not (by[k].deprel or "").startswith("conj") or ss._cat(by[k]) != "N":
                            continue
                        ser = ss._w84_series(k, hh, by, kids)
                        if len(ser) < 2 or tuple(ser) in seen:
                            continue
                        seen.add(tuple(ser))
                        mem_text, words, dets, preps, hasdep, ccs, firsts = [], [], [], [], [], [], []
                        for m in ser:
                            own = [m] + [d for d in kids.get(m, []) if (by[d].deprel or "").split(":")[0] not in ("conj", "cc", "punct")]
                            stack = list(own[1:])
                            while stack:
                                d = stack.pop()
                                for e in kids.get(d, []):
                                    own.append(e); stack.append(e)
                            toks = sorted(j for j in own if j in by and by[j].upos != "PUNCT")
                            mem_text.append(" ".join(by[j].form for j in toks)); words.append(len(toks))
                            dets.append(any((by[d].deprel or "") in DETS for d in kids.get(m, [])))
                            preps.append(next(((by[d].form or "").lower() for d in kids.get(m, []) if (by[d].deprel or "") == "case"), ""))
                            hasdep.append(any((by[d].deprel or "").split(":")[0] in ("nmod", "amod", "acl", "obl", "obj", "nummod", "compound")
                                              and (by[d].deprel or "") != "nmod:poss" for d in kids.get(m, [])))
                            ccs.append(any((by[d].deprel or "") == "cc" for d in kids.get(m, [])))
                            fw = [j for j in range(span[m][0], span[m][1] + 1) if j in by and by[j].upos != "PUNCT"]
                            firsts.append(by[fw[0]] if fw else by[m])
                        later = ccs[1:]
                        pat = "polysyndetic" if all(later) and len(ser) > 2 and ccs[0] is False and all(later) else \
                            "asyndetic" if not any(later) else "polysyndetic" if all(later) else "mixed"
                        if len(ser) == 2:
                            pat = "and" if later[0] else "asyndetic"
                        units.append({
                            "book": book, "ref": ref, "idx": len(order) - 1, "chap": (book, c),
                            "lemmas": [(by[m].lemma or "").lower() for m in ser], "text": mem_text, "words": words,
                            "pattern": pat, "rep_det": all(dets), "rep_prep": bool(preps[0]) and all(x == preps[0] for x in preps),
                            "dep": any(hasdep), "n": len(ser),
                            "live": layout(live.get(ref, []), sents, firsts[1:]) if ref in live else "?",
                            "silent": layout(silent.get(ref, []), sents, firsts[1:]) if ref in silent else "?",
                            "skousen": layout(sk.get(ref, []), sents, firsts[1:]) if ref in sk and
                                       ss.al(" ".join(sk[ref])) == ss.al(" ".join(live.get(ref, []))) else "?"})
    # occurrences of each 2/3 set: as a whole unit or as consecutive members of any coordination
    occ = defaultdict(list)       # frozenset -> [(unit index, same_order tuple)]
    for ui, u in enumerate(units):
        L = u["lemmas"]
        for n in (2, 3):
            for a in range(0, len(L) - n + 1):
                sub = tuple(L[a:a + n])
                occ[frozenset(sub)].append((ui, sub))
    pair_O = Counter()
    for u in units:
        L = u["lemmas"]
        for a in range(len(L) - 1):
            pair_O[frozenset(L[a:a + 2])] += 1
    rows = []
    for u in units:
        if u["n"] > 3:
            continue
        key = frozenset(u["lemmas"])
        hits = occ[key]
        same = sum(1 for _ui, sub in hits if list(sub) == u["lemmas"])
        rev = len(hits) - same
        prev = [units[ui]["idx"] for ui, _s in hits if units[ui]["idx"] < u["idx"]]
        dist = (u["idx"] - max(prev)) if prev else None
        prev_u = [units[ui] for ui, _s in hits if units[ui]["idx"] < u["idx"]]
        band = "" if dist is None else ("same chapter" if prev_u and max(prev_u, key=lambda x: x["idx"])["chap"] == u["chap"]
                                        else "within 5 chapters" if dist is not None and abs(_chap_gap(prev_u, u, order)) <= 5 else "farther")
        mis = []
        for a in range(len(u["lemmas"]) - 1):
            f1, f2 = freq[u["lemmas"][a]], freq[u["lemmas"][a + 1]]
            O = pair_O[frozenset(u["lemmas"][a:a + 2])]
            E = f1 * f2 / nominal_n if nominal_n else 0
            mis.append((f1, f2, O, E, math.log2(O / E) if O and E else float("nan")))
        rows.append(dict(u, occ=len(hits), same=same, rev=rev, never_rev=(rev == 0), dist=dist, band=band, mi=mis))
    # calibration
    gs = [r for r in rows if set(r["lemmas"]) == {"gold", "silver", "thing"}]
    linked = {r["ref"] for r in gs} | {units[ui]["ref"] for ui, _s in occ[frozenset({"gold", "silver", "thing"})]}
    assert {"2:4", "2:11", "3:22", "3:24"} <= {x for x in linked}, f"calibration: the gold / silver / precious things set must link 1 Ne 2:4, 2:11, 3:22, 3:24 ({sorted(linked)[:12]})"
    assert not any(r["book"] == "1nephi" and r["ref"] == "2:10" and "valley" in r["lemmas"] for r in rows), \
        "calibration: 1 Ne 2:10's 'valley ... firm' must not be a series"
    gsp = [r for r in rows if r["lemmas"] == ["gold", "silver"]]
    assert gsp and gsp[0]["mi"][0][0] and gsp[0]["mi"][0][3] > 0, "calibration: 'gold and silver' must report frequencies and an expected count"
    # outputs
    with open(out / "pair-trio-inventory.tsv", "w", encoding="utf-8") as fh:
        fh.write("# LOCAL ONLY - the skousen column is a third-party arrangement; never commit this file\n")
        fh.write("verse\tlemmas\ttext\twords\tpattern\trep_det\trep_prep\tdep\toccurrences\tsame_order\treversed\tnever_reversed\t"
                 "distance\tdistance_band\tfreqs\tO\tE\tMI\tlive_oral\tsilent\tskousen\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in (
                f"{r['book']} {r['ref']}", " + ".join(r["lemmas"]), " | ".join(r["text"]), ",".join(map(str, r["words"])),
                r["pattern"], r["rep_det"], r["rep_prep"], r["dep"], r["occ"], r["same"], r["rev"], r["never_rev"],
                "" if r["dist"] is None else r["dist"], r["band"], ";".join(f"{a},{b}" for a, b, *_ in r["mi"]),
                ";".join(str(m[2]) for m in r["mi"]), ";".join(f"{m[3]:.3f}" for m in r["mi"]), ";".join(f"{m[4]:.2f}" for m in r["mi"]),
                r["live"], r["silent"], r["skousen"])) + "\n")
    def share(sel, col):
        xs = [r[col] for r in sel if r[col] in ("one line", "split", "uneven")]
        return f"{sum(1 for x in xs if x == 'one line')}/{len(xs)}" + (f" ({100 * sum(1 for x in xs if x == 'one line') // len(xs)}%)" if xs else "")
    md = ["# Coordinated nominal pairs and trios: counts (2026-12-04)", "",
          "Generated by `5-machinery/scripts/pair_trio_inventory.py` (W84 membership). Counts only - Skousen's break positions "
          "are not committed. Each cell: units kept on one line / units with a layout (share). MI = log2(O/E), E = f1*f2/N over "
          f"{nominal_n} nominal tokens, O = coordinations joining the pair (Brezina-2018 pp.94-95).", "",
          f"Units: {len(rows)} pairs and trios ({sum(1 for r in rows if r['n'] == 2)} pairs, {sum(1 for r in rows if r['n'] == 3)} trios); "
          f"series of 4+: {sum(1 for u in units if u['n'] > 3)}.", "",
          "| group | units | Skousen one line | ours one line (oral) | ours one line (silent) |", "|---|---|---|---|---|"]
    groups = [("recurrence 1", lambda r: r["occ"] == 1), ("recurrence 2-3", lambda r: 2 <= r["occ"] <= 3), ("recurrence 4+", lambda r: r["occ"] >= 4),
              ("polysyndetic / and", lambda r: r["pattern"] in ("polysyndetic", "and")), ("asyndetic", lambda r: r["pattern"] == "asyndetic"),
              ("mixed", lambda r: r["pattern"] == "mixed"), ("repeated determiner / possessive", lambda r: r["rep_det"]),
              ("no repeated determiner", lambda r: not r["rep_det"]), ("never reversed (recurring)", lambda r: r["never_rev"] and r["occ"] > 1),
              ("reversed somewhere", lambda r: r["rev"] > 0), ("previous mention: same chapter", lambda r: r["band"] == "same chapter"),
              ("previous mention: within 5 chapters", lambda r: r["band"] == "within 5 chapters"), ("previous mention: farther", lambda r: r["band"] == "farther"),
              ("first mention", lambda r: r["dist"] is None), ("a member with its own dependent (l.45)", lambda r: r["dep"]),
              ("no member dependent", lambda r: not r["dep"])]
    for name, f in groups:
        sel = [r for r in rows if f(r)]
        md.append(f"| {name} | {len(sel)} | {share(sel, 'skousen')} | {share(sel, 'live')} | {share(sel, 'silent')} |")
    md += ["", "## Top recurrent sets (layout across occurrences, ours oral; Skousen as a count of layouts only)", "",
           "| set | occurrences | same order / reversed | our layouts (oral) | Skousen: distinct layouts | MI (adjacent pairs) |", "|---|---|---|---|---|---|"]
    bykey = defaultdict(list)
    for r in rows:
        bykey[frozenset(r["lemmas"])].append(r)
    for key, rs in sorted(bykey.items(), key=lambda kv: -kv[1][0]["occ"])[:25]:
        r0 = rs[0]
        md.append(f"| {' + '.join(r0['lemmas'])} | {r0['occ']} | {r0['same']} / {r0['rev']} | "
                  f"{', '.join(f'{k} {n}' for k, n in Counter(r['live'] for r in rs).items())} | "
                  f"{len({r['skousen'] for r in rs if r['skousen'] != '?'})} | {', '.join(f'{m[4]:.1f}' for m in r0['mi'])} |")
    g0 = gsp[0]["mi"][0]
    md += ["", f"Calibration receipts: the gold / silver / precious things set links {sorted(x for x in linked if x in ('2:4', '2:11', '3:22', '3:24'))} "
               f"(1 Nephi); 1 Ne 2:10 'valley ... firm' is no series; 'gold' + 'silver': f = {g0[0]}, {g0[1]}, O = {g0[2]}, E = {g0[3]:.3f}, MI = {g0[4]:.2f}."]
    (out / "pair-trio-summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:40]))


def _chap_gap(prev_u, u, order):
    p = max(prev_u, key=lambda x: x["idx"])
    if p["chap"][0] != u["chap"][0]:
        return 99
    return u["chap"][1] - p["chap"][1]


if __name__ == "__main__":
    main()
