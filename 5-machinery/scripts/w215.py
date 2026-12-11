"""atu-nlp-wiki w215 (framework FW-W211 block): in an opening broken under w214, each further time setting and each
absolute clause takes its own line, and the main clause starts a new one. A step after the holds.

    python 5-machinery/scripts/w215.py <out.md>                  reach report (writes no edition)
    python 5-machinery/scripts/w215.py --apply-folder <folder>   pins, Stan's override lines and w215-held.txt skipped

The openings read here: verses that open with "it came to pass" and date by "the reign of ...". Further settings, by the
live parse: a participle with its own subject (an absolute clause), and a time phrase headed by day / month / year /
time. Anything else standing before the main clause leaves the verse in the held list."""
import json, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses, line_starts  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al, _tree, _sub  # noqa: E402

TIMES = {"day", "month", "year", "time"}
LINK = {"and", "also", "yea"}


def sites(V, lines):
    """(letter offsets to break at, notes) for one qualifying verse: the settings after the date, then the main clause"""
    head = " ".join(lines).lower()
    if "came to pass" not in head[:60] or "reign of" not in head[:220]:
        return [], []
    cuts, notes = [], []
    sent = V.sents[0] if V.sents else []
    by, kids = _tree(sent)
    rel = lambda k: (by[k].deprel or "").split(":")[0]
    reign = next((i for i in sorted(by) if by[i].form.lower() == "reign"), None)
    if reign is None:
        return [], []
    # only what stands before the main clause: the first word after the date that opens "there" or a main-clause subject
    # is not known to the parse reliably, so a setting must begin within the opening (the first 45 words)
    spans = []
    for k in sorted(by):
        if k <= reign or k > reign + 45 or "thus ended" in head[:300]:
            continue
        absolute = by[k].form.lower().endswith(("ing", "ed")) and any(rel(c) == "nsubj" for c in kids.get(k, [])) \
            and any(by[c].form.lower() in ("having", "being") for c in kids.get(k, []) + [k])
        timed = by[k].form.lower() in TIMES and any(rel(c) == "case" for c in kids.get(k, []))
        if not (absolute or timed):
            continue
        span = sorted(i for i in _sub(k, kids) if by[i].upos != "PUNCT")
        if not span or span[0] <= reign or any(s <= span[0] and span[-1] <= e for s, e, _k in spans):
            continue
        spans = [x for x in spans if not (span[0] <= x[0] and x[1] <= span[-1])]
        spans.append((span[0], span[-1], "absolute clause" if absolute else "time setting"))
    for s, e, kind in sorted(spans):
        after = next((i for i in sorted(by) if i > e and by[i].upos != "PUNCT"), None)
        for i in (s, after):
            if i is None:
                continue
            if i - 1 in by and by[i - 1].form.lower() in LINK:
                i -= 1
            o = V.off.get(id(by[i]))
            if o:
                cuts.append(o)
        notes.append(f"{kind}: " + " ".join(by[i].form for i in range(s, e + 1) if i in by and by[i].upos != "PUNCT"))
    return sorted(set(cuts)), notes


def _skip():
    p = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    return p | set(json.loads((REPO / "5-machinery/scripts/stan-overrides.json").read_text(encoding="utf-8"))["verses"])


def _changes(folder):
    skip = _skip()
    would, errors = {}, []
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        if key in skip:
            continue
        cuts, notes = sites(V, lines)
        cuts = [c for c in cuts if c not in line_starts(lines)]
        if cuts:
            new = new_layout(lines, cuts)
            if new and new != lines:
                assert al(" ".join(new)) == al(" ".join(lines)), key
                would[key] = (lines, new, notes)
    return would, errors


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w215-held.txt").read_text(encoding="utf-8").splitlines()}
    would, errors = _changes(folder)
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
    would, errors = _changes(None)
    show = lambda ls: [f"> {x}  " for x in ls]
    M = ["# Further settings in a dated opening, each on its own line (w215; review only)", "",
         f"- Verses that would change: **{len(would)}**.", ""]
    for k, (old, new, notes) in would.items():
        M += [f"**{k}**: {'; '.join(notes)}", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would change", len(would), "| errors", len(errors), errors[:2])


if __name__ == "__main__":
    if sys.argv[1] == "--apply-folder":
        print(f"further settings in dated openings: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
