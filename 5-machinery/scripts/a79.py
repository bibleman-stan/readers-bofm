"""FW-SHORT (readers-bofm a79, Stan, 2026-12-10): a line of three words or fewer stands only if it says something of its own.
One that is only a piece hung on its neighbour joins it. A step after the holds.

    python 5-machinery/scripts/a79.py <out.md>                  report of every short verbless line (writes no edition)
    python 5-machinery/scripts/a79.py --apply-folder <folder>   pins, Stan's override lines and a79-held.txt skipped

The question is asked only of a line of three words or fewer with no verb or auxiliary in it (live parse).

JOINS THE LINE BEFORE: its words hang, as a phrase or an object, on a word of that line ("to his son", "even unto
blows", "all my revelations", "one with another").
JOINS THE LINE AFTER: it is a subject or a fronted phrase whose verb is on the very next line ("For this cause / hath
the Lord God caused", "In thy seed / shall all the kindreds").

STAYS, because it has a line for another reason:
  - a member of a list ("and his brethren");
  - a form of address, or a whole utterance ("Now my son", "Brethren, adieu");
  - a renaming or title ("the Eternal God", "king of Judah"): appositives have their own rulings;
  - a "yea ..." restatement, and a subject a "yea ..." restatement follows (a1);
  - a subject whose verb is two or more lines on, a clause standing between ("Now Moroni, / when he saw their terror,
    / ..."): atu-nlp-wiki w225 gives that clause its own line;
  - a speech lead-in, an elliptical clause ("But if not"), and anything the parse does not place as above.

a79 only joins. "Stays" means this step leaves the line alone, not that the line is licensed: a lone address is still
barred unless it is the whole speech (m65), and so is a lone "behold" (w62). A missing verb alone is no reason to join
(ideas often come as parts of clauses; Chafe 1988 p.3): the line must also hang on its neighbour. Checked by atu-wiki
against w62, m65, w79, w222, w225, w227, with no conflict (2026-12-10).

Rough by nature: it reads the live parse's labels, and counts any verb form as "saying something" (so "to guard them"
is not asked about)."""
import json, os, re, sys
from collections import Counter
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses  # noqa: E402
from w214 import al, _tree  # noqa: E402
from w211 import _skip_sources  # noqa: E402

IGNORE = {"cc", "discourse", "advmod", "mark", "punct"}       # little words that ride with the phrase
BACK = {"obl", "nmod", "obj"}                                  # a phrase or object hung on the line before
FORWARD = {"nsubj", "obl"}                                     # a subject or fronted phrase of the line after


def words(s):
    return len(re.findall(r"[A-Za-z0-9']+(?:-[A-Za-z']+)*", s))


def decide(line, tops, has_adp, after=""):
    """tops: [(relation, lines from this one to the head word, or None)]. Returns (-1 | +1 | 0, why it stays)"""
    if words(line) > 3:
        return 0, "over three words"
    if line.rstrip().endswith(":"):
        return 0, "speech lead-in"
    if re.match(r"\W*yea\b", line, re.I):
        return 0, "a 'yea' restatement (a1)"
    rels = [r for r, _d in tops]
    if "vocative" in rels or "root" in rels:
        return 0, "address or whole utterance"
    if "conj" in rels:
        return 0, "list member"
    if "appos" in rels:
        return 0, "renaming or title"
    main = [(r.split(":")[0], d) for r, d in tops if r.split(":")[0] not in IGNORE]
    if not main:
        return 0, "only little words"
    if all(d == -1 and (r in BACK or (r == "parataxis" and has_adp)) for r, d in main):
        return -1, None
    if all(d == 1 and r in FORWARD for r, d in main):
        if re.match(r"\W*yea\b", after, re.I):
            return 0, "a 'yea' restatement follows (a1)"
        return 1, None
    return 0, "its verb or head is elsewhere, or another relation"


assert decide("to his son,", [("obl", -1)], True)[0] == -1, "calibration must-find: Mosiah 1:15"
assert decide("For this cause", [("obl", 1)], True)[0] == 1, "calibration must-find: Hel 13:23"
assert decide("For the atonement", [("mark", 1), ("nsubj", 1)], False)[0] == 1, "calibration must-find: 2 Ne 9:26"
for _case, _why in (
        (("and his brethren,", [("conj", -1)], False), "a list member"),
        (("Now my son,", [("advmod", 1), ("vocative", 1)], False), "an address"),
        (("king of Judah;", [("appos", -1)], True), "a title"),
        (("yea, in darkness,", [("nmod", -1)], True), "a yea restatement"),
        (("Now Moroni,", [("advmod", 2), ("nsubj", 2)], False), "a clause stands between subject and verb"),
        (("no not one.", [("parataxis", -1)], False), "an elliptical statement"),
        (("But if not,", [("cc", 1), ("advcl", 1)], False), "an elliptical clause"),
        (("and the Father,", [("cc", 1), ("nsubj", 1)], False, "yea, the Eternal Father"), "a yea restatement follows")):
    assert decide(*_case)[0] == 0, f"calibration must-not: {_why}"


def sites(lines, V):
    """[(line index, -1 | +1 | 0, why it stays)] for each short verbless line"""
    starts, pos = [], 0
    for ln in lines:
        starts.append(pos)
        pos += len(al(ln))
    for i, ln in enumerate(lines):
        if words(ln) > 3:
            continue
        a, b = starts[i], starts[i] + len(al(ln))
        for s in V.sents:
            by, _kids = _tree(s)
            ids = [k for k, t in by.items() if id(t) in V.off and a <= V.off[id(t)] < b and t.upos != "PUNCT"]
            if ids:
                break
        if not ids or any(by[k].upos in ("VERB", "AUX") for k in ids):
            continue
        tops = []
        for k in ids:
            h = int(by[k].head or 0)
            if h in ids:
                continue
            d = None
            if h in by and id(by[h]) in V.off:
                d = max(n for n in range(len(lines)) if starts[n] <= V.off[id(by[h])]) - i
            tops.append((by[k].deprel or "", d))
        move, why = decide(ln, tops, any(by[k].upos == "ADP" for k in ids), lines[i + 1] if i + 1 < len(lines) else "")
        if move and not 0 <= i + move < len(lines):
            move, why = 0, "no neighbour in the verse"
        yield i, move, why


def _changes(folder):
    skip = _skip_sources()
    would, stays, errors = {}, [], []
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        drop = set()                                       # line starts to remove
        for i, move, why in sites(lines, V):
            if skip_protected(key, skip):
                stays.append((key, "a pinned or Stan-edited verse", lines[i]))
            elif move:
                drop.add(i if move < 0 else i + 1)
            else:
                stays.append((key, why, lines[i]))
        if drop:
            new = []
            for i, ln in enumerate(lines):
                if i in drop:
                    new[-1] = new[-1].rstrip() + " " + ln.lstrip()
                else:
                    new.append(ln)
            assert al(" ".join(new)) == al(" ".join(lines)), key
            would[key] = (lines, new)
    return would, stays, errors


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = {"a79-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/a79-held.txt").read_text(encoding="utf-8").splitlines()}}
    would, _stays, errors = _changes(folder)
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
    would, stays, errors = _changes(None)
    show = lambda ls: [f"> {x}  " for x in ls]
    M = ["# Short lines that say nothing of their own (readers-bofm a79)", "",
         f"- Verses that would change: **{len(would)}**. Short verbless lines that stay: {len(stays)}.", ""]
    M += [f"- stays, {w}: {n}" for w, n in Counter(w for _k, w, _l in stays).most_common()]
    M += ["", "## Joined", ""]
    for k, (old, new) in would.items():
        M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Stays", ""] + [f"- {k}: {w}: *{ln}*" for k, w, ln in stays]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would change", len(would), "| stays", len(stays), "| errors", len(errors), errors[:2])
    for k, (old, new) in would.items():
        print(f"{k}: " + " // ".join(x for x in new if x not in old))


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"short lines joined to the line they hang on: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
