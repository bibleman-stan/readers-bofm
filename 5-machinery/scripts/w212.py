"""atu-nlp-wiki w212 (framework FW-SEAM-SC, 2026-12-10): a trailing "according to" phrase of six syllables or more takes a
break where the joined line would be seventeen syllables or more, except where the phrase is what "be" says of its
subject (1 Nephi 14:4). A step after the holds.

    python 5-machinery/scripts/w212.py <out.md>                  reach report (writes no edition)
    python 5-machinery/scripts/w212.py --apply-folder <folder>   pins and w212-held.txt are never touched

Trailing: the phrase (all that hangs on its noun, by the live parse) runs to the end of its line. Held apart (w244 and
atu-method's line-end bars, gates sec. 77): the line before would end on a relative pronoun, auxiliary, copula or "not";
fewer than three words would be left before; or the phrase does not run to the line end."""
import json, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses, line_starts  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al, _tree, _sub  # noqa: E402

BE = {"be", "is", "are", "was", "were", "am", "been", "being", "art", "wast"}
NO_END = BE | {"which", "who", "whom", "whose", "that", "not", "shall", "should", "will", "would", "may", "might", "can",
               "could", "must", "do", "did", "does", "doth", "hath", "have", "has", "had", "and", "or", "but", "even"}


def sites(S, V, lines):
    """[(letter offset of "according", sure, why not, phrase)]"""
    starts, ends, x = set(), {}, 0
    for ln in lines:
        starts.add(x)
        x += len(al(ln))
        ends[x] = ln
    for sent in V.sents:
        by, kids = _tree(sent)
        for k in sorted(by):
            t = by[k]
            if t.form.lower() != "according" or k + 1 not in by or by[k + 1].form.lower() not in ("to", "unto"):
                continue
            o = V.off.get(id(t))
            if o is None or o in starts:
                continue
            noun = int(t.head or 0)
            if noun not in by or noun <= k:
                yield o, False, "the parse gives no noun after it", t.form
                continue
            span = sorted(i for i in set(_sub(noun, kids)) | {k, k + 1} if i >= k and by[i].upos != "PUNCT")
            words = [by[i].form for i in span]
            phrase = " ".join(words)
            if sum(S.syllables(w) for w in words) < 6:
                continue
            line_start = max(s for s in starts if s < o)
            line = ends[min(e for e in ends if e > o)]
            if S.line_syllables(line.split()) < 17:
                continue
            last = V.off.get(id(by[span[-1]]))
            before = [by[i] for i in sorted(by) if i < k and by[i].upos != "PUNCT"]
            why = None
            if last is None or last + len(al(by[span[-1]].form)) not in ends or last < o:
                why = "the phrase does not run to the end of its line"
            elif (by[noun].deprel or "") == "root" and any(b.form.lower() in BE for b in before[-3:]):
                why = "what 'be' says of its subject"
            elif before and before[-1].form.lower() in BE:
                why = "what 'be' says of its subject"
            elif before and before[-1].form.lower() in NO_END:
                why = f"the line would end on '{before[-1].form}'"
            else:
                words_before = 0
                head = al(" ".join(lines))[line_start:o]
                acc = ""
                for w in reversed([b.form for b in before]):
                    if len(acc) >= len(head):
                        break
                    acc = al(w) + acc
                    words_before += 1
                if words_before < 3:
                    why = "under three words would be left before"
            yield o, why is None, why, phrase


def _pins():
    return set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])


def _changes(folder):
    import seam_sim as S
    pins = _pins()
    # Stan's own override lines outrank the rule (m92)
    pins |= set(json.loads((REPO / "5-machinery/scripts/stan-overrides.json").read_text(encoding="utf-8"))["verses"])
    would, doubt, errors = {}, [], []
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        if key in pins:
            continue
        cuts, notes = [], []
        for o, sure, why, phrase in sites(S, V, lines):
            if sure and new_layout(lines, [o]) is None:
                sure, why = False, "it would cut a set expression or a word"
            if sure:
                cuts.append(o)
                notes.append(phrase)
            else:
                doubt.append((key, why, phrase))
        if cuts:
            new = new_layout(lines, cuts)
            assert new and al(" ".join(new)) == al(" ".join(lines)), key
            if new != lines:
                would[key] = (lines, new, notes)
    return would, doubt, errors


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w212-held.txt").read_text(encoding="utf-8").splitlines()}
    would, _doubt, errors = _changes(folder)
    assert not errors, errors[:3]
    new_of = {k: v[1] for k, v in would.items() if k not in held}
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
    M = ["# A break before a trailing 'according to' phrase (w212; review only)", "",
         f"- Verses that would change: **{len(would)}**. Held as doubtful or excepted: {len(doubt)}.", "", "## Would change", ""]
    for k, (old, new, _notes) in would.items():
        M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Held", ""] + [f"- {k}: {why}: *{p}*" for k, why, p in doubt]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would change", len(would), "| held", len(doubt), "| errors", len(errors), errors[:2])
    from collections import Counter
    print(Counter(w for _k, w, _p in doubt).most_common())
    print("Jarom 1:14 in would:", "jarom 1:14" in would, would.get("jarom 1:14", ("", ""))[1][-3:])


if __name__ == "__main__":
    if sys.argv[1] == "--apply-folder":
        print(f"break before a trailing 'according to' phrase: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
