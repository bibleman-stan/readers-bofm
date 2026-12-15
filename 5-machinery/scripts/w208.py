"""atu-nlp-wiki w208: a describing relative, or an -ing / -ed aside, set between a subject and its verb takes its own
line, with a break before it and after it, where the aside has three words or more. A step after the holds; only the
verses in w208-passed.txt are applied.

    python 5-machinery/scripts/w208.py <out.md>     reach report (writes no edition)

DESCRIBING (as w47 classes it): both v3 readers said so; or a who / which relative on a name; or a "having" participle
on a definite head. A participle the parse hangs on the verb itself, between subject and verb, is an aside by that
attachment. KEPT JOINED: identifying and unclassed relatives and participles, a "that" relative, a head led by that /
those / such, a relative of four words or fewer on a singular name, an aside under three words. A bare pronoun keeps
its aside (only the break after it is made). Pins and Stan's override lines are skipped."""
import os, sys
from collections import Counter
from pathlib import Path
from publish_steps import skip_protected, take_protected_out   # C4's skip writer (step provenance, group 3)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w71_w222_counts import verses, line_starts  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al, _tree, _sub  # noqa: E402
from w212 import NO_END  # noqa: E402
from w211 import _skip_sources  # noqa: E402

REL = ("who", "which", "whom", "whose")


def describing(first, head_upos, definite, pointing, v3):
    """first: the aside's first word. v3: 'describes', 'identifies' or None. Returns a reason to keep joined, or None"""
    if pointing:
        return "a head led by that / those / such is defined"
    if first == "that":
        return "a 'that' relative defines"
    if v3 == "identifies":
        return "the two readers: identifies"
    if v3 == "describes":
        return None
    if first in REL and head_upos == "PROPN":
        return None
    if first == "having" and definite:
        return None
    return "unclassed"


assert describing("who", "PROPN", False, False, None) is None, "calibration must-find: Alma, who had fled"
assert describing("having", "NOUN", True, False, None) is None, "calibration must-find: perfective, definite head"
for _a, _why in ((("that", "NOUN", True, False, None), "a that relative"),
                 (("who", "PRON", False, True, None), "those who"),
                 (("who", "NOUN", True, False, None), "unclassed relative on a common noun"),
                 (("who", "PROPN", False, False, "identifies"), "readers said identifies")):
    assert describing(*_a) is not None, f"calibration must-not: {_why}"


def participle(form, auxes, rels):
    """by form (the live parse keeps no verb-form features): -ing, or with "having" / "being"; no subject or marker"""
    a = {x.lower() for x in auxes}
    if "mark" in rels or "nsubj" in rels or a - {"having", "being", "been"}:
        return False
    return form.lower().endswith("ing") or bool(a & {"having", "being"})


assert participle("having", [], []) and participle("fled", ["having"], []), "calibration must-find"
assert not participle("had", [], ["nsubj"]) and not participle("went", [], []), "calibration must-not"


def sites(S, V):
    """[(cuts (letter offsets), why held, the aside)]"""
    for sent in V.sents:
        by, kids = _tree(sent)
        words = [i for i in sorted(by) if by[i].upos != "PUNCT"]
        span = lambda k: sorted(i for i in _sub(k, kids) if by[i].upos != "PUNCT")
        for s in by:
            subj = by[s]
            if (subj.deprel or "").split(":")[0] != "nsubj" or not subj.head or int(subj.head) not in by:
                continue
            p = int(subj.head)
            if p <= s:
                continue
            asides = [(a, "noun") for a in kids.get(s, []) if (by[a].deprel or "").split(":")[0] == "acl" and s < a < p]
            asides += [(a, "verb") for a in kids.get(p, []) if (by[a].deprel or "") == "advcl" and s < a < p
                       and participle(by[a].form, [by[c].form for c in kids.get(a, []) if (by[c].deprel or "").startswith("aux")],
                                      [(by[c].deprel or "").split(":")[0] for c in kids.get(a, [])])]
            for a, hangs in asides:
                sp = span(a)
                if not sp or sp[-1] >= p or sp[0] <= s:
                    continue
                first = by[sp[0]].form.lower()
                text = " ".join(by[i].form for i in sp)
                if len(sp) < 3:
                    continue
                if hangs == "noun":
                    pointing = subj.form.lower() in ("those", "that", "such") or any(
                        by[c].form.lower() in ("that", "those", "such") and (by[c].deprel or "") == "det"
                        for c in kids.get(s, []))
                    definite = subj.upos == "PROPN" or any(
                        by[c].form.lower() in ("the", "this", "these") or (by[c].deprel or "") == "nmod:poss"
                        for c in kids.get(s, []))
                    key = S.clause_key(by, kids, a)
                    v3 = "describes" if key in S.DESCRIBED else "identifies" if key in S.IDENTIFIED else None
                    why = describing(first, subj.upos, definite, pointing, v3)
                    if why:
                        yield [], "joined: " + why, text
                        continue
                    if first in REL and subj.upos == "PROPN" and len(sp) <= 4:
                        yield [], "joined: four words or fewer on a name", text
                        continue
                after = [i for i in words if sp[-1] < i <= p]
                rest = [i for i in words if i > sp[-1]]
                why = None
                if [i for i in words if sp[0] <= i <= sp[-1]] != sp:
                    why = "held: the parse does not give the aside as one run"
                elif any(int(by[i].head or 0) != p for i in after if i != p):
                    why = "held: something else stands between the aside and its verb"
                elif by[rest[0]].form.lower() in ("that", "which", "who", "whom", "whose", "of", "unto", "to") if rest else False:
                    why = f"held: what follows opens with '{by[rest[0]].form}', still part of the aside"
                elif len(rest) < 2:
                    why = "held: under two words after the aside"
                elif by[sp[-1]].form.lower() in NO_END:
                    why = f"held: the aside would end on '{by[sp[-1]].form}'"
                cuts = [V.off.get(id(by[rest[0]]))] if rest else []
                if subj.upos != "PRON":
                    before = [i for i in words if i < sp[0]]
                    if before and by[before[-1]].form.lower() in NO_END:
                        why = why or f"held: the line would end on '{by[before[-1]].form}'"
                    cuts.append(V.off.get(id(by[sp[0]])))
                yield [c for c in cuts if c], why, text


def apply_folder(folder):
    """only the verses the gate passed (w208-passed.txt); a new site waits for its own gate"""
    os.chdir(REPO)
    from w218 import _verses
    passed = {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w208-passed.txt").read_text(encoding="utf-8").splitlines()} - {""}
    would, _out, errors, _already = _changes(folder)
    assert not errors, errors[:3]
    new_of = {k: v[1] for k, v in would.items() if k in passed}
    for f in sorted(Path(folder).glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        L, nl, spans = _verses(f)
        for cv, i, e in reversed(spans):
            if f"{book} {cv}" in new_of:
                L[i:e] = new_of[f"{book} {cv}"]
        f.write_bytes(nl.join(L).encode("utf-8"))
    return sorted(new_of)


def _changes(folder):
    import seam_sim as S
    skip = _skip_sources()
    would, out, errors, already = {}, [], [], 0
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        if skip_protected(key, skip):
            continue
        cuts, starts = [], line_starts(lines)
        for cs, why, text in sites(S, V):
            new_cuts = [c for c in cs if c not in starts]
            if why is None and not new_cuts:
                already += 1
                continue
            if why is None and new_layout(lines, sorted(new_cuts)) is None:
                why = "held: it would cut a set expression or a word"
            if why is None:
                cuts += new_cuts
            else:
                out.append((key, why, text))
        if cuts:
            new = new_layout(lines, sorted(set(cuts)))
            assert new and al(" ".join(new)) == al(" ".join(lines)), key
            if new != lines:
                would[key] = (lines, new)
    return would, out, errors, already


def main(out_path):
    os.chdir(REPO)
    would, out, errors, already = _changes(None)
    show = lambda ls: [f"> {x}  " for x in ls]
    M = ["# A describing aside between subject and verb takes its line (w208; review only)", "",
         f"- Verses that would change: **{len(would)}**. Asides already on their own line: {already}. Kept joined or held: "
         f"{len(out)}.", ""]
    M += [f"- {w}: {n}" for w, n in Counter(w for _k, w, _c in out).most_common()]
    M += ["", "## Mosiah 18", ""]
    for k, (old, new) in would.items():
        if k.startswith("mosiah 18:"):
            M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Would change", ""]
    for k, (old, new) in would.items():
        M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Kept joined or held", ""] + [f"- {k}: {w}: *{c}*" for k, w, c in out]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would change", len(would), "| already", already, "| joined/held", len(out), "| errors", len(errors), errors[:2])
    print(Counter(w for _k, w, _c in out).most_common())


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"describing aside between subject and verb on its own line: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
