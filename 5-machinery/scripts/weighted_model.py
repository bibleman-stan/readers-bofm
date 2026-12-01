"""Weighted boundary model — offline measurement for atu-method m46/m47/m49/m50 and
readers-bofm a41 ("grammar licenses; weights decide"). NOT wired into generation: nothing
here can change the published text.

Sites.  Every grammatically licensed boundary in a gold verse: the start of each clause the
parse finds (advcl, conj / parataxis verb, a later member of a that-series, an amplifier
line), plus every break the current rules make. Laws are gated OUT (never a site): a
restrictive relative from its head, and the first that-clause completing its verb (Stan's
1 Ne 3:19 ruling) — a break there is never licensed.
Join-default sites.  A trailing reason / purpose / result clause (because, that + may /
might / should, insomuch, for) — a21's join-default.
Weights.  The seven 1/0 dimensions of `gold_revisit.grade` (clause, focus, vantage,
parallel member, marker, continuity, length) plus register (sermon = 1), EQUAL weights
(Zwaan's baseline). One threshold: break when the score >= theta.
Variants (atu-method's m50 ask):
  A  weights decide only at join-default sites (a break if score >= theta, else the
     default join); everywhere else the rules' decision stands.
  B  weights decide at every site.
  RULES  the current rules alone (the baseline).
Tuning.  theta is tuned on one half of the gold (sorted refs, even positions) and scored on
the other half (odd positions) — weights tuned on data are never scored on that data.
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/weighted_model.py [--out report.md]
"""
import argparse, io, json, re, sys, contextlib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import gold_revisit as gr      # noqa: E402

GOLD = REPO / "private" / "substrate" / "emode-substrate" / "bofm-atu-gold-yardstick.json"
RETIRED_GOLD_NOTE = ("NOTE: the gold yardstick is RETIRED (Stan, atu-nlp-wiki w26 / readers-bofm a43, "
                     "2026-12-01). Scores below are agreement with a retired gold, not accuracy; "
                     "do not tune or select rules on them. Evaluate with the self-consistency audit.")

CLAUSAL = ("advcl", "conj", "parataxis", "ccomp", "csubj", "appos")
DEFAULT_MARKS = {"because", "insomuch", "for"}
PURPOSE_AUX = {"may", "might", "should", "mayest", "mightest"}


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def breaks(lines):
    out, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(al(ln)); out.add(pos)
    return out


def subtree(t, by):
    out, front = {int(t.id)}, [t]
    while front:
        nxt = [x for x in by.values() if x.head and int(x.head) in {int(f.id) for f in front} and int(x.id) not in out]
        out |= {int(x.id) for x in nxt}; front = nxt
    return out


def sites(sents):
    """{position: is_join_default} for every licensed clause start in the verse."""
    toks = [t for s in sents for t in s]
    off, pos = {}, 0
    for t in toks:
        off[id(t)] = pos; pos += len(al(t.form or ""))
    out = {}
    for s in sents:
        by = {int(t.id): t for t in s}
        for t in s:
            rel = (t.deprel or "").split(":")[0]
            if rel not in CLAUSAL or "relcl" in (t.deprel or ""):
                continue
            if rel != "appos" and t.upos not in ("VERB", "AUX", "ADJ", "NOUN", "PRON"):
                continue
            ks = [x for x in s if x.head and int(x.head) == int(t.id)]
            marks = {(x.form or "").lower() for x in ks if (x.deprel or "") in ("mark", "cc") or x.upos == "SCONJ"}
            h = by.get(int(t.head)) if t.head else None
            if h is None:
                continue
            if rel in ("ccomp", "csubj"):
                # law: the FIRST that-clause completing its word binds; only a later member of
                # a that-series is a licensed site
                earlier = any((x.form or "").lower() == "that" and (x.deprel or "") == "mark" and int(x.id) < int(t.id)
                              and by.get(int(x.head)) is not None and by[int(x.head)].head == t.head for x in s)
                if not earlier:
                    continue
            ids = subtree(t, by)
            if int(t.id) > int(h.id):
                ids = {i for i in ids if i > int(h.id)}
            words = [by[i] for i in sorted(ids) if al(by[i].form or "")]
            if not words or int(words[0].id) <= int(h.id) < int(t.id) and False:
                continue
            p = off[id(words[0])]
            if p == 0:
                continue
            aux = {(x.form or "").lower() for x in ks if (x.deprel or "").startswith("aux")}
            trailing = int(t.id) > int(h.id)
            default = trailing and rel == "advcl" and (bool(marks & DEFAULT_MARKS)
                                                       or ("that" in marks and bool(aux & PURPOSE_AUX)))
            out[p] = out.get(p, False) or default
    return out


def grade_site(text_lines, pos, reg):
    left, right = gr.words_from(text_lines, pos)
    before = [ln for ln in text_lines if len(al(ln)) <= len(al(" ".join(left)))]
    d = gr.grade(left, right, before, None)
    d["RG"] = int(reg == "SERMON")
    return d


DIMS = gr.DIMS + ("RG",)


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    return (2 * p * r / (p + r)) if p + r else 0.0


def run(items, theta, variant):
    tp = fp = fn = 0
    per = {}
    for it in items:
        G, R, S, sc = it["G"], it["R"], it["S"], it["score"]
        if variant == "RULES":
            out = set(R)
        else:
            out = set(R)
            for p, default in S.items():
                if variant == "A" and not default:
                    continue
                if sc[p] >= theta:
                    out.add(p)
                else:
                    out.discard(p)
        per[it["ref"]] = out
        tp += len(out & G); fp += len(out - G); fn += len(G - out)
    return prf(tp, fp, fn), fp, fn, per


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(RETIRED_GOLD_NOTE, file=sys.stderr)
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    gr.calibrate()
    gold = json.loads(GOLD.read_text(encoding="utf-8"))
    items = []
    for it in sorted(gold, key=lambda x: x["ref"]):
        ref, gl = it["ref"], it["gold_lines"]
        book, cv = ref.rsplit(" ", 1); c, v = map(int, cv.split(":"))
        with contextlib.redirect_stderr(io.StringIO()):
            text, sents = g.read_v0(book)[(c, v)], g.parse_book(book)[(c, v)]
            rl = g.verse_atu_lines(text, sents)
        G, R = breaks(gl), breaks(rl)
        S = sites(sents)
        for p in R:
            S.setdefault(p, False)
        total = len(al(text))
        S = {p: d for p, d in S.items() if 0 < p < total}
        reg = gr.register(text)
        score = {p: sum(grade_site(rl, p, reg).values()) for p in S}
        items.append({"ref": ref, "G": G, "R": R, "S": S, "score": score, "gold": gl, "rules": rl, "text": text})
    tune, test = items[0::2], items[1::2]
    lines = ["# Weighted boundary model — held-out measurement", "",
             f"Gold verses: {len(items)} (re-marked 2026-12-01); tune half {len(tune)}, test half {len(test)}. "
             "Equal weights over " + ", ".join(DIMS) + "; theta tuned on the tune half only.", ""]
    res = {}
    for variant in ("RULES", "A", "B"):
        if variant == "RULES":
            theta = None
        else:
            theta = max(range(0, len(DIMS) + 2), key=lambda th: (run(tune, th, variant)[0], -th))
        f1, fp, fn, per = run(test, theta if theta is not None else 0, variant)
        res[variant] = (theta, f1, fp, fn, per)
        lines.append(f"- **{variant}**: theta {theta}; held-out F1 **{f1:.3f}**, over-split {fp}, over-merge {fn}")
    lines += ["", "## Held-out verses where A and B differ", ""]
    ndiff = 0
    for it in test:
        a_, b_ = res["A"][4][it["ref"]], res["B"][4][it["ref"]]
        if a_ == b_:
            continue
        ndiff += 1
        G = it["G"]
        lines.append(f"### {it['ref']}")
        for name, br in (("A", a_), ("B", b_)):
            ok = len(br & G); bad = len(br - G); miss = len(G - br)
            lines.append(f"- {name}: {ok} gold breaks hit, {bad} extra, {miss} missed")
        lines.append("")
    lines.insert(len(lines) - (4 * ndiff + ndiff * 0) if False else len(lines), "")
    lines.append(f"Verses where A and B differ (held-out half): {ndiff}")
    rep = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).write_text(rep, encoding="utf-8")
    print(rep)


if __name__ == "__main__":
    main()
