"""atu-nlp-wiki w215 (framework FW-W211 block): in an opening broken under w214, each further time setting and each
absolute clause takes its own line, and the main clause starts a new one. A step after the holds.

    python 5-machinery/scripts/w215.py <out.md>                  reach report (writes no edition)
    python 5-machinery/scripts/w215.py --apply-folder <folder>   pins, Stan's override lines and w215-held.txt skipped

The openings read here: w214's first arm only, verses that open with "it came to pass" and date by "the reign of ...".
(Its second arm, a when / after / if clause of six syllables or more, is in w215's scope but not built here.) Further
settings, by the live parse:
  - an absolute clause (is_absolute): having / being as the head or its auxiliary or copula, never the spelling; a subject of
    its own; an adjunct of a clause with its own subject; standing before the main clause;
  - a time phrase headed by day / month / year / time that is the clause's adverbial, not a noun's modifier.
Not cut: a setting inside a relative clause; a setting inside a later coordinate clause (its own "and" after the date, and
its own subject: the wiki's reading of w215). A time setting the parse hangs under an absolute's participle ahead of it
keeps its own line; a clause of its own the parse hangs under an absolute is not the absolute's. Anything else standing
before the main clause leaves the verse in the held list. UNIT and MUST below are asserted on every run; a calibration
verse that is not read fails the run. w215_calibrate.py plants wrong expectations to prove the asserts bite."""
import json, os, re, sys
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses, line_starts  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al, _tree, _sub  # noqa: E402

TIMES = {"day", "month", "year", "time"}
LINK = {"and", "also", "yea"}
POSS = {"my", "thy", "his", "her", "its", "our", "your", "their"}      # a possessive subject makes a gerund (1 Ne 22:8)
RELWORD = {"who", "whom", "which", "that", "whose"}                       # a relative subject makes a relative (Mosiah 7:21)
CLAUSE = ("parataxis", "conj", "advcl", "ccomp")


def absolute_form(k, by, kids):
    """the FORM of an absolute clause headed k, read from the parse, never the spelling: a subject (not a possessive, which
    makes a gerund, nor a relative word, which makes a relative), and "having" / "being" as the head itself (a verb) or as
    the head's auxiliary or copula. The head may be of any part of speech: a copular absolute's head is its predicate
    ("they being the most acquainted", Alma 48:5; "he being the king", 3 Ne 7:12)"""
    rel = lambda c: (by[c].deprel or "").split(":")[0]
    subj = [c for c in kids.get(k, []) if rel(c) == "nsubj"]
    if not subj or any(by[c].form.lower() in POSS | RELWORD for c in subj):
        return False
    if by[k].form.lower() in ("having", "being") and by[k].upos in ("VERB", "AUX"):
        return True
    return any(by[c].form.lower() in ("having", "being") and rel(c) in ("aux", "cop") for c in kids.get(k, []))


def _formula(h, by, kids):
    """h is "came" of "it came to pass" (its xcomp "pass"): the main clause is still to come"""
    return h in by and (by[h].lemma or "").lower() == "come" and any(
        (by[c].form or "").lower() == "pass" and (by[c].deprel or "").startswith("xcomp") for c in kids.get(h, []))


def is_absolute(k, by, kids):
    """an absolute clause before its main clause (w215 as the wiki reads it beside framework l.306, atu-method eeb4f07):
    the form above, with a subject of its OWN (Quirk §15.58) - an adjunct (advcl / parataxis) of a clause that has its own
    subject, so a participle on the main clause's subject is not one (Jacob 4:1, where the parse makes "I, Jacob, having
    ministered" the that-clause itself; Mosiah 18:18) - and standing BEFORE the main clause: before the clause it hangs on,
    or anywhere after the "it came to pass" formula, whose main clause is still to come. A trailing one (Alma 48:5, Alma
    19:16) is out"""
    if not absolute_form(k, by, kids):
        return False
    rel = lambda c: (by[c].deprel or "").split(":")[0]
    if rel(k) not in ("advcl", "parataxis"):
        return False
    h = int(by[k].head or 0)
    if h not in by or not any(rel(c) in ("nsubj", "expl") and c != k for c in kids.get(h, [])):
        return False
    return k < h or _formula(h, by, kids)


def _in_relative(k, by):
    """k stands inside a relative clause (Hel 3:23 "which at that time were not known")"""
    seen = set()
    while k in by and k not in seen:
        seen.add(k)
        if "relcl" in (by[k].deprel or ""):
            return True
        k = int(by[k].head or 0)
    return False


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
        # by the parse, not the spelling: an -ing/-ed test missed "having dwelt" (1 Ne 1:4)
        absolute = is_absolute(k, by, kids)
        # a time setting is the clause's adverbial, never a noun's modifier ("on the first morning / of the first month",
        # Alma 52:1, would cut inside the phrase)
        timed = by[k].form.lower() in TIMES and any(rel(c) == "case" for c in kids.get(k, [])) and rel(k) != "nmod"
        if not (absolute or timed):
            continue
        if _in_relative(k, by):
            continue                # a setting inside a relative clause is that clause's (Hel 3:23 would strand "which")
        # THE WIKI'S READING OF w215 (beside framework l.306, atu-method eeb4f07): a setting inside a later coordinate clause
        # (its own coordinator, after the date, and its own subject) belongs to that main clause, which "starts a new one",
        # not to the opening - so "and in that same year there came" (1 Ne 1:4) stays one line. The coordinator must stand
        # after the date: a verse-initial "And" coordinates nothing in the opening
        if any(q != k and q > reign and by[q].upos in ("VERB", "AUX") and k in _sub(q, kids)
               and any(rel(c) == "cc" and reign < c < k for c in kids.get(q, []))
               and any(rel(c) in ("nsubj", "expl") for c in kids.get(q, [])) for q in by):
            continue
        own = set(_sub(k, kids))
        if absolute:
            # a clause of its own that the parse hangs under the absolute (Alma 16:1: "there was a cry of war", parataxis
            # under "having been", carrying the date) is not the absolute's: the absolute ends before it
            for c in kids.get(k, []):
                if rel(c) in CLAUSE and any(rel(x) in ("nsubj", "expl") for x in kids.get(c, [])):
                    own -= set(_sub(c, kids))
            # a time setting the parse hangs under the participle ahead of it ("from this time forward, king Mosiah
            # having gone", Alma 1:1) is a setting of its own: it keeps its line, and the absolute clause starts after it
            for c in kids.get(k, []):
                if c < k and by[c].form.lower() in TIMES and any(rel(x) == "case" for x in kids.get(c, [])):
                    own -= set(_sub(c, kids))
        span = sorted(i for i in own if by[i].upos != "PUNCT")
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


def _skip_sources():
    """the verses the step skips, by the file that holds each: pins and Stan's override lines"""
    return {"final-pins.json": set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]),
            "stan-overrides.json": set(json.loads((REPO / "5-machinery/scripts/stan-overrides.json").read_text(encoding="utf-8"))["verses"])}


# calibration, read before pins are skipped (atu-method e7f30d5): what the step must find, and what it must not
MUST = {
    # must find: the absolute clause, though its participle "dwelt" ends in neither -ing nor -ed; must not: the setting
    # "in that same year", which belongs to the later coordinate clause "and ... there came"
    "1nephi 1:4": ["absolute clause: my father Lehi having dwelt at Jerusalem in all his days"],
    # must not: fold "from this time forward," into the absolute clause the parse hangs it under
    "alma 1:1": ["time setting: from this time forward",
                 "absolute clause: king Mosiah having gone the way of all the earth having warred a good warfare walking "
                 "uprightly before God leaving none to reign in his stead"],
    # l.306's anchors. Alma 16:1: the parse hangs "there was a cry of war" (and the date before "reign") under the second
    # absolute; the absolute must end before that clause of its own, or its span reaches back past "reign" and is dropped
    "alma 16:1": ["time setting: on the fifth day of the second month",
                  "absolute clause: there having been much peace in the land of Zarahemla",
                  "absolute clause: there having been no wars nor contentions for a certain number of years even until the "
                  "fifth day of the second month in the eleventh year"],
    "alma 56:1": ["time setting: on the second day in the first month"],
    # must not: "on the first morning / of the first month" (Alma 52:1, a time noun modifying another noun) and "which / at
    # that time / were not known" (Hel 3:23, a setting inside a relative clause, which would strand "which"). Both pinned
    # today, so the published lines never showed it
    "alma 52:1": [],
    "helaman 3:23": [],
}


# unit calibration of the tests themselves, ungated by the opening (atu-method's lenses on the w215 fix; the wiki's reading
# beside l.306): (verse, the head's word, test, expected) - every token of that form in the verse must give expected
UNIT = [
    ("1nephi 1:4", "dwelt", "is_absolute", True),
    ("alma 1:1", "gone", "is_absolute", True),
    ("3nephi 7:12", "king", "is_absolute", True),          # a copular absolute: the head is a noun
    ("alma 48:5", "acquainted", "absolute_form", True),    # a copular absolute's form: the head is an adjective ...
    ("alma 48:5", "acquainted", "is_absolute", False),     # ... but it trails its main clause
    ("3nephi 11:25", "Having", "is_absolute", False),      # "Having authority ..., I baptize": no subject of its own
    ("3nephi 11:25", "baptize", "is_absolute", False),     # the finite root that has "Having" as a child
    ("alma 54:21", "being", "is_absolute", False),         # "being" as a noun
    ("alma 54:21", "is", "is_absolute", False),
    ("1nephi 22:8", "nourished", "is_absolute", False),    # "their being nourished": a gerund
    ("mosiah 7:21", "entered", "is_absolute", False),      # "who having entered": a relative
    ("jacob 4:1", "ministered", "is_absolute", False),     # a participle on the main clause's subject (m105 ground)
    ("mosiah 18:18", "authority", "is_absolute", False),   # "Alma, having authority from God, ordained": the same
    ("mosiah 18:18", "having", "is_absolute", False),
]
_TESTS = {"is_absolute": is_absolute, "absolute_form": absolute_form}


def _unit(key, V):
    hit = set()
    for sent in V.sents:
        by, kids = _tree(sent)
        for vk, form, fn, want in UNIT:
            if vk != key:
                continue
            for k in by:
                if by[k].form == form:
                    hit.add((form, fn))
                    assert _TESTS[fn](k, by, kids) == want, f"w215 unit calibration failed: {key} '{form}' {fn} should be {want}"
    missing = {(f, fn) for vk, f, fn, _w in UNIT if vk == key} - hit
    assert not missing, f"w215 unit calibration: no token for {key} {sorted(missing)}"


def _changes(folder):
    skip = _skip_sources()
    would, errors, seen, useen = {}, [], set(), set()
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        if any(u[0] == key for u in UNIT):
            _unit(key, V)
            useen.add(key)
        if key in MUST:
            got = sites(V, lines)[1]
            assert got == MUST[key], f"w215 calibration failed at {key}: {got}"
            seen.add(key)
        if skip_protected(key, skip):
            continue
        cuts, notes = sites(V, lines)
        cuts = [c for c in cuts if c not in line_starts(lines)]
        if cuts:
            new = new_layout(lines, cuts)
            if new and new != lines:
                assert al(" ".join(new)) == al(" ".join(lines)), key
                would[key] = (lines, new, notes)
    # unconditional: a calibration verse that errors or is missing is a failed calibration, not a skipped one
    assert seen == set(MUST), f"w215 calibration verses not read: {sorted(set(MUST) - seen)}"
    assert useen == {u[0] for u in UNIT}, f"w215 unit calibration verses not read: {sorted({u[0] for u in UNIT} - useen)}"
    return would, errors


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = {"w215-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w215-held.txt").read_text(encoding="utf-8").splitlines()}}
    would, errors = _changes(folder)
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
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"further settings in dated openings: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
