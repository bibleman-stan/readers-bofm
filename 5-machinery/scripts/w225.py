"""FW-RBAR-SUBJ as amended by atu-nlp-wiki w225 (2026-12-10): an adverbial clause between a subject and its verb takes its
own line, and so does one after a subject that a pronoun later takes up again. A step after the holds.

    python 5-machinery/scripts/w225.py <out.md>                  reach report (writes no edition)
    python 5-machinery/scripts/w225.py --apply-folder <folder>   pins and w225-held.txt are never touched

A site, from the live parse: a clause with its own opening word ("when", "as", "after" ...) and its own subject, hung on a verb or on its subject, standing after the subject and before the verb. Held apart (w244): a
clause under three words, or one whose words the parse does not give as one run."""
import json, os, sys
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses, line_starts  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al, _tree, _sub  # noqa: E402

# the words that open an adverbial clause; participle phrases are w208's, and "as" after "many" / "such" is a relative
ADVERB_MARKS = {"when", "while", "as", "after", "before", "because", "since", "until", "if", "though", "although",
                "whenever", "except", "inasmuch"}


def sites(V):
    """[(first letter offset of the clause, offset after it, verb, resumed, sure, clause words)]"""
    for sent in V.sents:
        by, kids = _tree(sent)
        rel = lambda k: (by[k].deprel or "").split(":")[0]
        for v in sorted(by):
            if by[v].upos == "PUNCT":
                continue
            subs = [c for c in kids.get(v, []) if rel(c) in ("nsubj", "csubj", "dislocated") and c < v]
            if not subs:
                continue
            first = min(subs)
            if by[first].upos == "PRON" and len(subs) == 1 and by[first].form.lower() not in ("they", "he", "she", "we", "i", "ye"):
                continue
            cands = [c for c in kids.get(v, []) + kids.get(first, []) if rel(c) == "advcl" and first < c < v]
            for c in cands:
                span = sorted(i for i in _sub(c, kids) if by[i].upos != "PUNCT")
                if not span or span[0] <= first or span[-1] >= v:
                    continue
                if by[span[0]].form.lower() not in ADVERB_MARKS:
                    continue
                prev = by.get(span[0] - 1)
                if prev is not None and prev.form.lower() in ("many", "such", "same", "so", "much"):
                    continue
                if not any(rel(k) in ("nsubj", "csubj", "expl") for i in span for k in [i] if int(by[i].head or 0) == c):
                    continue
                after = [i for i in sorted(by) if i > span[-1] and by[i].upos != "PUNCT"]
                a = V.off.get(id(by[span[0]]))
                b = V.off.get(id(by[after[0]])) if after else None
                if a is None or b is None or a == 0:
                    continue
                run = [i for i in range(span[0], span[-1] + 1) if i in by and by[i].upos != "PUNCT"]
                resumed = len(subs) > 1 and any(by[s].upos == "PRON" for s in subs if s > c)
                yield a, b, by[v].form, resumed, len(span) >= 3 and run == span, " ".join(by[i].form for i in span)


def _pins():
    return set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])


def _changes(folder):
    """{verse: (old lines, new lines, notes)} for the sure sites, and the doubtful ones apart"""
    would, doubt, errors = {}, [], []
    pins = {"final-pins.json": _pins()}
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        cuts, notes = [], []
        starts = line_starts(lines)
        for a, b, verb, resumed, sure, words in sites(V):
            if a in starts and b in starts:
                continue
            if not sure:
                doubt.append((key, verb, words, lines))
                continue
            if new_layout(lines, [a, b]) is None:
                doubt.append((key, verb, words, lines))
                continue
            cuts += [a, b]
            notes.append(f"*{words}* (before *{verb}*{', subject taken up again' if resumed else ''})")
        if cuts and not skip_protected(key, pins):
            new = new_layout(lines, cuts)
            if new and new != lines:
                assert al(" ".join(new)) == al(" ".join(lines)), key
                would[key] = (lines, new, notes)
    return would, doubt, errors


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = {"w225-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w225-held.txt").read_text(encoding="utf-8").splitlines()}}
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
    M = ["# An adverbial clause between subject and verb takes its own line (w225; review only)", "",
         f"- Verses that would change: **{len(would)}**. Held as doubtful: {len(doubt)}.", "", "## Would change", ""]
    for k, (old, new, notes) in would.items():
        M += [f"**{k}**: {'; '.join(notes)}", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Held", ""] + [f"- {k} (before *{v}*): {w}" for k, v, w, _l in doubt]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    pins = _pins()
    print("would change", len(would), "| held", len(doubt), "| errors", len(errors), errors[:2])
    print("anchor helaman 1:6 pinned:", "helaman 1:6" in pins)


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"adverbial clause between subject and verb: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
