"""atu-nlp-wiki w211 (framework FW-W211): an opening "when", "after" or "if" clause of six syllables or more, outside
"it came to pass that", takes a break before its main clause. A step after the holds.

    python 5-machinery/scripts/w211.py <out.md>                  reach report (writes no edition)
    python 5-machinery/scripts/w211.py --apply-folder <folder>   pins, Stan's override lines and w211-held.txt skipped

Opening: the clause starts its sentence (after "and", "now", "yea", "behold" and the like), by the live parse. Held
apart (w244 and atu-method's line-end bars): the parse does not give the clause as one run, or the line would end on a
word that cannot end one; a break inside a set expression."""
import json, os, re, sys
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses, line_starts  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al, _tree, _sub  # noqa: E402
from w212 import NO_END  # noqa: E402

LEAD = {"and", "now", "yea", "behold", "but", "for", "wherefore", "therefore", "o", "then", "again", "nevertheless",
        "so", "even", "also", "lo"}
OPEN = {"when", "after", "if"}


def sites(S, V):
    """[(letter offset of the main clause's first word, sure, why not, clause)]"""
    for sent in V.sents:
        by, kids = _tree(sent)
        words = [i for i in sorted(by) if by[i].upos != "PUNCT"]
        n = 0
        while n < len(words) and by[words[n]].form.lower() in LEAD:
            n += 1
        if n >= len(words) or by[words[n]].form.lower() not in OPEN:
            continue
        first = words[n]
        before = " ".join(by[i].form.lower() for i in words[:n])
        if "came to pass" in before:
            continue
        # the clause: the largest "advcl" subtree that starts at the opening word
        heads = []
        for k in by:
            if (by[k].deprel or "").split(":")[0] != "advcl":
                continue
            span = sorted(i for i in _sub(k, kids) if by[i].upos != "PUNCT")
            lead = [i for i in span if i < first]
            if span and first in span and all(by[i].form.lower() in LEAD for i in lead):
                heads.append((k, [i for i in span if i >= first]))
        if not heads:
            yield None, False, "the parse gives no clause there", " ".join(by[i].form for i in words[n:n + 8])
            continue
        k, span = max(heads, key=lambda h: len(h[1]))
        clause = [by[i].form for i in span]
        if sum(S.syllables(w) for w in clause) < 6:
            continue
        after = [i for i in words if i > span[-1]]
        if not after:
            continue
        o = V.off.get(id(by[after[0]]))
        why = None
        if [i for i in words if span[0] <= i <= span[-1]] != span:
            why = "the parse does not give the clause as one run"
        elif by[span[-1]].form.lower() in NO_END:
            why = f"the line would end on '{by[span[-1]].form}'"
        elif by[after[0]].form.lower() in ("that", "which", "who", "whom", "of", "unto", "to"):
            why = f"what follows opens with '{by[after[0]].form}', not a main clause"
        if o:
            yield o, why is None, why, " ".join(clause)


def _skip_sources():
    """the verses the step skips, by the file that holds each: pins and Stan's override lines (a79, w205 and w208
    import it)"""
    return {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]),
            "stan-overrides.json": set(json.loads((REPO / "5-machinery/scripts/stan-overrides.json").read_text(encoding="utf-8"))["verses"])}


def _skip():
    return set().union(*_skip_sources().values())


def _changes(folder):
    import seam_sim as S
    skip = _skip_sources()
    would, doubt, errors = {}, [], []
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        if skip_protected(key, skip):
            continue
        cuts, notes, starts = [], [], line_starts(lines)
        for o, sure, why, clause in sites(S, V):
            if o in starts:
                continue
            if sure and new_layout(lines, [o]) is None:
                sure, why = False, "it would cut a set expression or a word"
            if sure:
                cuts.append(o)
                notes.append(clause)
            else:
                doubt.append((key, why, clause))
        if cuts:
            new = new_layout(lines, cuts)
            assert new and al(" ".join(new)) == al(" ".join(lines)), key
            if new != lines:
                would[key] = (lines, new, notes)
    return would, doubt, errors


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = {"w211-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w211-held.txt").read_text(encoding="utf-8").splitlines()}}
    would, _doubt, errors = _changes(folder)
    assert not errors, errors[:3]
    new_of = {k: v[1] for k, v in would.items() if not skip_protected(k, held)}
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        L, nl, spans = _verses(f)
        for cv, i, e in reversed(spans):
            if f"{book} {cv}" in new_of:
                L[i:e] = new_of[f"{book} {cv}"]
        f.write_bytes(nl.join(L).encode("utf-8"))
    return sorted(new_of)


def main(out_path):
    os.chdir(REPO)
    would, doubt, errors = _changes(None)
    show = lambda ls: [f"> {x}  " for x in ls]
    M = ["# A break after a long opening when / after / if clause (w211; review only)", "",
         f"- Verses that would change: **{len(would)}**. Held as doubtful: {len(doubt)}.", "", "## Would change", ""]
    for k, (old, new, _notes) in would.items():
        M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Held", ""] + [f"- {k}: {why}: *{c}*" for k, why, c in doubt]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    from collections import Counter
    print("would change", len(would), "| held", len(doubt), "| errors", len(errors), errors[:2])
    print(Counter(w.split(" '")[0] for _k, w, _p in doubt).most_common())


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"break after a long opening when / after / if clause: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
