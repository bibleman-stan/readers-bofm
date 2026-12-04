"""Reach of framework l.73 / l.74 on the PUBLISHED lines (v5, read-aloud band) - report only (atu-method 2026-12-04,
ledger LINE_END_BAR_NOT_BUILT; the bar is built only after atu-method reads this).

l.73: never "end a line right after any of these, when its word, phrase or clause is still to come: a preposition, a
determiner, an auxiliary, a subordinator, a relative or interrogative word on its own, a coordinator, a focusing word
(also, even), a lone behold (w62) or the infinitive to". Exceptions as written: a stranded preposition or a postposed
"also" that ends its clause (Alma 31:28 "ornamented with; / and behold"; 1 Ne 8:33 "fruit also; / but"), and a citing
complementizer kept on the frame line (a33). A complex subordinator cut inside ("to the intent / that", Hel 14:29) is a
subordinator ending a line (atu-method's [ours] ruling). l.74: never "separate an auxiliary or copula from its verb, even
across the subject" ("did my brother Laman / stir up").

"Still to come" is read from the parse: the word's head (for a preposition, determiner, auxiliary, subordinator, "to",
a focusing word) or its clause (a relative word) lies after the break. Calibrated in-script: must find Hel 14:29; must
not flag Alma 31:28 "ornamented with;" or 1 Ne 8:33 "fruit also;".

usage: line_end_reach.py --out <report.md>"""
import sys, io, re, json, contextlib
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import seam_sim as ss, bofm_generate as g, skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
PINS = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
REL = {"which", "whom", "whose", "what", "who", "whosoever", "whither", "wherein", "whoso", "whatsoever", "whence", "where"}
COMPLEX = [(("to", "the", "intent"), "that"), (("on", "condition"), "that"), (("on", "conditions"), "that"), (("insomuch",), "that"),
           (("inasmuch",), "as"), (("forasmuch",), "as")]


def v5_verses(book):
    stem = Path(g.BOOKFILE[book]).stem.lower()
    f = next(x for x in V5.glob("*-v5.txt") if re.sub(r"^\d+-|-2020.*$", "", x.stem) == stem)
    return {tuple(int(x) for x in k.split(":")): v for k, v in sc.verses(f).items()}


def classify(x, after, by, kids, next_word):
    """the l.73 class of the line-final token x, or None; after(j) = token j lies after the break"""
    f, up, rel = (x.form or "").lower(), x.upos, (x.deprel or "").split(":")[0]
    h = int(x.head) if x.head and int(x.head) in by else None
    if f in ("also", "even") and rel == "advmod":
        return "focusing word" if h and after(h) else None          # a postposed "also" ending its clause is fine
    if f == "behold" and (x.lemma or "").lower() == "behold":
        return "lone behold" if any(after(c) for c in kids.get(int(x.id), [])) or (h and after(h)) else None
    if f == "to" and up == "PART":
        return "infinitive to" if h and after(h) else None
    if f in REL and up in ("PRON", "DET", "ADV"):
        return "relative / interrogative word alone" if h and after(h) else None
    if up == "ADP" and rel in ("case", "mark"):
        return "preposition" if h and after(h) else None            # stranded ("ornamented with") has its head before
    if up == "DET" and rel.startswith("det"):
        return "determiner" if h and after(h) else None
    if up == "SCONJ" or rel == "mark":
        if f == "that" and next_word and next_word[:1].isupper():
            return "subordinator: 'that' before a capitalised line (a33 citing complementizer? review)" if h and after(h) else None
        return "subordinator" if h and after(h) else None
    if up == "CCONJ" or rel == "cc":
        return "coordinator" if h and after(h) else None
    return None


def main():
    outp = Path(sys.argv[sys.argv.index("--out") + 1])
    hits = defaultdict(list)
    anchors = {f"{b} {c[0]}:{c[1]}" for b, c in ss.ANCHORS_SPLIT}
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
            brk = sorted(sc.breaks(lines))
            if not brk:
                continue
            line_at, acc = {}, 0
            for l_ in lines[:-1]:
                acc += len(ss.al(l_)); line_at[acc] = l_
            for s in p[cv]:
                by = {int(t.id): t for t in s if str(t.id).isdigit()}
                kids = {}
                for t in by.values():
                    if t.head and int(t.head) in by:
                        kids.setdefault(int(t.head), []).append(int(t.id))
                off = {k: v.off.get(id(t)) for k, t in by.items()}
                for b in brk:
                    before = [k for k, o in off.items() if o is not None and o < b and by[k].upos != "PUNCT"]
                    if not before:
                        continue
                    last = max(before, key=lambda k: off[k])
                    if off[last] + len(ss.al(by[last].form or "")) != b:
                        continue                                    # the break is not in this sentence
                    after = lambda k: off.get(k) is not None and off[k] >= b
                    nxt = next((by[k].form for k in sorted(by) if off.get(k) is not None and off[k] >= b and by[k].upos != "PUNCT"), "")
                    tag = key + (" [Stan line]" if key in anchors else "") + (" [pinned]" if key in PINS else "")
                    ln = line_at[b]
                    # complex subordinator cut inside
                    words = [(by[k].form or "").lower() for k in sorted(by) if off.get(k) is not None and off[k] < b and by[k].upos != "PUNCT"]
                    for pre, second in COMPLEX:
                        if tuple(words[-len(pre):]) == pre and (nxt or "").lower() == second:
                            hits["complex subordinator cut inside (to the intent / that, …)"].append(f"{tag}: '… {ln[-45:]}' / '{nxt} …'")
                    c = classify(by[last], after, by, kids, nxt)
                    if c and (by[last].upos != "AUX" and (by[last].deprel or "").split(":")[0] not in ("aux", "cop")):
                        hits[c].append(f"{tag}: '… {ln[-45:]}' / '{nxt} …'")
                    # l.74: an auxiliary or copula on one side of a break, its verb on the other
                    for k, t in by.items():
                        if (t.deprel or "").split(":")[0] in ("aux", "cop") and t.head and int(t.head) in by and off.get(k) is not None \
                                and off.get(int(t.head)) is not None and off[k] < b <= off[int(t.head)]:
                            where = "at the line end" if k == last else "across the subject / words between"
                            hits[f"l.74 auxiliary / copula cut from its verb ({where})"].append(f"{tag}: '{t.form} … / {by[int(t.head)].form}' - '… {ln[-45:]}'")
    allv = {h.split(":")[0].split(" [")[0] for L in hits.values() for h in L}
    assert any(h.startswith("helaman 14:29") for h in hits["complex subordinator cut inside (to the intent / that, …)"]), \
        "calibration: the l.73 reach must find Hel 14:29 'to the intent / that'"
    assert not any(h.startswith(("alma 31:28", "1nephi 8:33")) for c, L in hits.items() if c in ("preposition", "focusing word") for h in L), \
        "calibration: the l.73 reach must not flag Alma 31:28 'ornamented with;' or 1 Ne 8:33 'fruit also;'"
    out = ["# Framework l.73 / l.74 on the published lines - reach report (report only)", "",
           "Every live (v5, read-aloud) line that ends on a word l.73 bars while its word is still to come, and every auxiliary / "
           f"copula a break cuts from its verb (l.74). {sum(len(L) for L in hits.values())} hits in {len(allv)} verses. The parse decides "
           "\"still to come\" (the word's head lies after the break), so parse errors show up here too. Calibrated: finds Hel 14:29; does "
           "not flag Alma 31:28 or 1 Ne 8:33. Tool: `5-machinery/scripts/line_end_reach.py`.", "",
           "| class | count |", "|---|---|"] + [f"| {c} | {len(L)} |" for c, L in sorted(hits.items(), key=lambda kv: -len(kv[1]))] + [""]
    for c, L in sorted(hits.items(), key=lambda kv: -len(kv[1])):
        out += [f"## {c} ({len(L)})", ""] + [f"- {h}" for h in L] + [""]
    outp.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:4 + len(hits) + 4]))


if __name__ == "__main__":
    main()
