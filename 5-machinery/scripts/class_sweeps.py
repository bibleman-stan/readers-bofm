"""Three class sweeps over the PUBLISHED lines (v5, read-aloud) - report only (atu-method 2026-12-04: "barred lines already
live ... sweep each as a class, report the count per class").

  A  a verb cut from a complement it requires (framework l.75): the verb on one line, its object / open complement /
     clausal object starting on a later line with none of it on the verb's line ("consecrated his son / Mosiah to be a
     ruler", Mosiah 6:3; "help such as sought power / to gain power", Ether 8:16). Not a direct quotation (the cataphoric
     carve-out) and not the a73 frame's "pass".
  B  PASSIVE_AGENT_CUT: a passive verb on one line, its "by" agent opening a later line ("run over / by the beasts",
     Mosiah 12:11; "kept back / by that abominable church", 1 Ne 13:34).
  C  a quotation with its own speaker starting mid-line (m33): a speech verb's quoted words open inside a line instead of
     on a line of their own ("say, Come ye," 2 Ne 12:3; Alma 19:12; Mormon 8:31).

The parse decides attachment, so parse errors show up as hits too. Calibrated in-script on the examples above.
usage: class_sweeps.py --out <report.md>"""
import sys, io, re, json, contextlib
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
PINS = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
SPEECH = {"say", "saith", "cry", "speak", "spake", "answer", "command", "write", "declare", "exclaim"}


def v5_verses(book):
    stem = Path(g.BOOKFILE[book]).stem.lower()
    f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
    return {tuple(int(x) for x in k.split(":")): v for k, v in sc.verses(f).items()}


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    hits = defaultdict(list)
    for bk in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        pub = v5_verses(bk)
        for cv in sorted(pub):
            if cv not in p:
                continue
            key = f"{bk} {cv[0]}:{cv[1]}"
            ss.CURRENT_VERSE = key
            lines = pub[cv]
            j = " ".join(lines)
            v = ss.Verse([j], p[cv])
            starts, acc = [0], 0
            for l_ in lines[:-1]:
                acc += len(ss.al(l_)); starts.append(acc)
            line_of = lambda o: max(i for i, s in enumerate(starts) if s <= o)
            tag = key + (" [pinned]" if key in PINS else "")
            for s in p[cv]:
                by = {int(t.id): t for t in s if str(t.id).isdigit()}
                kids = {}
                for t in by.values():
                    if t.head and int(t.head) in by:
                        kids.setdefault(int(t.head), []).append(int(t.id))
                off = {k: v.off.get(id(t)) for k, t in by.items()}
                L = lambda k: line_of(off[k]) if off.get(k) is not None else None
                for k, t in by.items():
                    if off.get(k) is None or t.upos == "PUNCT":
                        continue
                    sub = [j_ for j_ in ss._sub_ids(k, kids) if j_ in by and by[j_].upos != "PUNCT" and off.get(j_) is not None]
                    first = min(sub, key=lambda j_: off[j_]) if sub else k
                    h = int(t.head) if t.head and int(t.head) in by else None
                    rel = (t.deprel or "").split(":")[0]
                    if h is None or off.get(h) is None:
                        continue
                    hv = by[h]
                    # A: verb | required complement
                    if rel in ("obj", "xcomp", "ccomp") and hv.upos in ("VERB", "AUX") and (hv.lemma or "").lower() != "pass" \
                            and L(h) is not None and L(first) is not None and L(first) > L(h) and off[first] > off[h]:
                        quote = (by[first].form or "")[:1].isupper() and (hv.lemma or "").lower() in SPEECH
                        # allowed by the canon: a later coordinated complement with an earlier one kept on the verb's line
                        # (l.75's S-b allowance; §2.2's parallel subordinator stack), and a complement opened by the
                        # amplifier "yea" / "even" (§2.2's registry marker)
                        coordinated = any((by[c].deprel or "").split(":")[0] == rel and c != k
                                          and L(c) == L(h) for c in kids.get(h, []))
                        amplifier = (by[first].form or "").lower() in ("yea", "even")
                        sub_cls = "speech / cognition frame + content clause" if (hv.lemma or "").lower() in ss.SAYKNOW | SPEECH \
                            and rel == "ccomp" else "other verb"
                        if not quote and not coordinated and not amplifier:
                            hits[f"A verb cut from a complement it requires - {sub_cls}"].append(
                                f"{tag}: '{hv.form}' / '{by[first].form} …' ({t.deprel}) - '… {lines[L(h)][-40:]}'")
                    # B: passive agent cut
                    if (t.deprel or "") == "obl:agent" and any((by[c].deprel or "") == "aux:pass" for c in kids.get(h, [])) \
                            and L(h) is not None and L(first) is not None and L(first) > L(h) and off[first] > off[h]:
                        hits["B PASSIVE_AGENT_CUT: a passive verb cut from its by-agent"].append(
                            f"{tag}: '{hv.form}' / '{' '.join(by[j_].form for j_ in sorted(sub)[:4])} …' - '… {lines[L(h)][-40:]}'")
                # C: a quotation opening mid-line - read from the surface (the parse often hangs the quote elsewhere: 2 Ne
                # 12:3 "say, Come ye" has "Come" under "go"): a speech verb, then only "," or ":", then a capitalised word
                # that is no name, on the same line and not at its start
                order = sorted(by)                  # by token id: punctuation has no text offset
                order = [k for k in order if off.get(k) is not None or by[k].upos == "PUNCT"]
                for a_, k in enumerate(order):
                    t = by[k]
                    if off.get(k) is None or ((t.lemma or "").lower() not in SPEECH and (t.form or "").lower() not in ("saying", "saith", "said")):
                        continue
                    b_ = a_ + 1
                    while b_ < len(order) and by[order[b_]].upos == "PUNCT" and (by[order[b_]].form or "") in (",", ":"):
                        b_ += 1
                    if b_ == a_ + 1 or b_ >= len(order):
                        continue
                    n_ = order[b_]
                    w_ = by[n_].form or ""
                    if w_[:1].isupper() and by[n_].upos != "PROPN" and L(n_) == L(k) and starts[L(n_)] != off[n_]:
                        hits["C a quotation with its own speaker opening mid-line (m33)"].append(
                            f"{tag}: '… {lines[L(n_)][:80]}'")
    flat = lambda c: [h.split(": '")[0].split(" [")[0] for h in hits[c]]
    A = flat("A verb cut from a complement it requires - other verb") + flat("A verb cut from a complement it requires - speech / cognition frame + content clause")
    B, C = (flat(c) for c in ("B PASSIVE_AGENT_CUT: a passive verb cut from its by-agent",
                                 "C a quotation with its own speaker opening mid-line (m33)"))
    for v_ in ("mosiah 6:3",):              # Ether 8:16 is missed: the parse reads "to gain power" as a purpose advcl (C5)
        assert v_ in A, f"calibration: sweep A must find {v_}"
    for v_ in ("mosiah 12:11", "1nephi 13:34"):
        assert v_ in B, f"calibration: sweep B must find {v_}"
    for v_ in ("2nephi 12:3", "alma 19:12", "mormon 8:31"):
        assert v_ in C, f"calibration: sweep C must find {v_}"
    out = ["# Class sweeps on the published lines - verb | complement, passive agent, mid-line quotation (report only)", "",
           "The parse decides attachment, so a parse error shows up as a hit too. Calibrated in-script on atu-method's examples "
           "(A: Mosiah 6:3 - Ether 8:16 is missed because the parse reads 'to gain power' as a purpose clause of 'sought', which is C5's question; B: Mosiah 12:11, 1 Ne 13:34; C: 2 Ne 12:3, Alma 19:12, Mormon 8:31). Tool: "
           "`5-machinery/scripts/class_sweeps.py`.", "", "| class | hits | verses |", "|---|---|---|"]
    out += [f"| {c} | {len(Lh)} | {len({h.split(": '")[0] for h in Lh})} |" for c, Lh in sorted(hits.items())] + [""]
    for c, Lh in sorted(hits.items()):
        out += [f"## {c} ({len(Lh)})", ""] + [f"- {h}" for h in Lh] + [""]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:8 + len(hits)]))


if __name__ == "__main__":
    main()
