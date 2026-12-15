"""atu-nlp-wiki w205 with w237 (framework FW-THAT-CONTENT): a finite trailing purpose clause ("that" with may, might,
should, can, could or would; "lest") takes a break before it. A "that" clause that completes command, pray, hope and the
like is not a purpose clause. A step after the holds.

    python 5-machinery/scripts/w205.py <out.md>                  reach report (writes no edition)
    python 5-machinery/scripts/w205.py --apply-folder <folder>   pins, Stan's override lines and w205-held.txt skipped

Outside by w205: complement, result and appositive clauses, a relative "that", a fronted purpose clause, a clause with
no modal and no "lest", Stan's own lines. Outside by w238: a purpose clause the sentence denies (held). The clause is
read from the live parse (an "advcl" with "that" or "lest" as its marker), so a purpose clause the parser calls
something else is not found."""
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

MODAL = {"may", "might", "should", "can", "could", "would", "mayest", "mightest", "shouldst", "shouldest", "canst",
         "couldst", "wouldst"}
# w237: verbs and adjectives whose "that" clause completes them
CONTENT = {"command", "pray", "hope", "desire", "ask", "exhort", "beseech", "entreat", "persuade", "suffer", "grant",
           "will", "would", "wish", "trust", "covenant", "swear", "promise", "say", "tell", "speak", "cry", "plead",
           "urge", "require", "charge", "write", "expect", "fear", "desirous", "request", "supplicate", "invite",
           "caution", "warn", "teach", "preach", "decree", "send", "think", "know", "see"}
# result and appositive: the words just before "that"
RESULT_NOUN = {"intent", "end", "purpose", "cause", "insomuch", "inasmuch", "except", "save", "so", "such", "order", "than", "because",
               "as", "if"}
NO_END_MORE = {"only", "therefore", "even", "so"}
RULED_JOINED = {"1nephi 13:27", "1nephi 16:3"}      # w205: Stan's own lines there stay


def kind(prev_words, head_lemma, modal, marker, denied):
    """None = a ruled site; else why it is outside or held"""
    if marker == "that" and not modal:
        return "no modal"
    if prev_words and prev_words[-1] in RESULT_NOUN:
        return "result or appositive wording before 'that'"
    if marker == "that" and any(w in ("so", "such") for w in prev_words[-8:]):
        return "held: 'so' or 'such' before it (a result clause?)"
    if head_lemma in CONTENT:
        return "held: completes a verb of speech, request or knowing (w237)"
    if denied:
        return "held: the clause may be what the sentence denies (w238)"
    return None


assert kind(["gather", "them", "together"], "gather", True, "that", False) is None, "calibration must-find"
assert kind(["flee"], "flee", False, "lest", False) is None, "calibration must-find: lest"
for _a, _why in (((["commanded", "them"], "command", True, "that", False), "w237 command"),
                 ((["to", "the", "intent"], "gather", True, "that", False), "appositive after a noun"),
                 ((["so", "great", "was", "it"], "be", True, "that", False), "result"),
                 ((["gather"], "gather", False, "that", False), "no modal")):
    assert kind(*_a) is not None, f"calibration must-not: {_why}"


def sites(S, V):
    """[(letter offset of the clause's first word, why not, the clause)]"""
    for sent in V.sents:
        by, kids = _tree(sent)
        words = [i for i in sorted(by) if by[i].upos != "PUNCT"]
        for k in by:
            t = by[k]
            if (t.deprel or "").split(":")[0] != "advcl" or not t.head or int(t.head) not in by:
                continue
            marks = [by[c] for c in kids.get(k, []) if (by[c].deprel or "").split(":")[0] == "mark"
                     and by[c].form.lower() in ("that", "lest")]
            if not marks:
                continue
            marker = marks[0].form.lower()
            span = sorted(i for i in _sub(k, kids) if by[i].upos != "PUNCT")
            head = int(t.head)
            if not span or span[0] < head and head not in span and span[-1] < head:
                continue                                   # fronted
            first = span[0]
            if by[first].form.lower() not in ("that", "lest", "and", "or", "nor", "in"):
                continue                                   # "than that ..." is a comparison, not purpose
            before = [i for i in words if i < first]
            if len(before) < 3:
                continue
            prev = [by[i].form.lower() for i in before]
            modal = any(by[c].form.lower() in MODAL and (by[c].deprel or "").split(":")[0] == "aux"
                        for c in kids.get(k, []))
            h = by[head]
            denied = any(by[c].form.lower() in ("not", "no", "never") for c in kids.get(head, [])) and \
                any(by[i].form.lower() == "but" for i in words if i > span[-1])
            why = kind(prev, (h.lemma or "").lower(), modal, marker, denied)
            if why == "no modal":
                continue
            if why is None and (prev[-1] in NO_END or prev[-1] in NO_END_MORE):
                why = f"held: the line would end on '{prev[-1]}'"
            if why is None and len(span) < 3:
                why = "held: under three words"
            if why is None and [i for i in words if first <= i <= span[-1]] != span:
                why = "held: the parse does not give the clause as one run"
            o = V.off.get(id(by[first]))
            if o:
                yield o, why, " ".join(by[i].form for i in span)


def _changes(folder):
    import seam_sim as S
    skip = _skip_sources()
    would, out, errors, already = {}, [], [], 0
    for key, lines, V, err in verses(folder):
        if err:
            errors.append((key, err))
            continue
        cuts, starts = [], line_starts(lines)
        for o, why, clause in sites(S, V):
            if o in starts:
                already += why is None
                continue
            if skip_protected(key, {**skip, "RULED_JOINED": RULED_JOINED}):
                continue
            if why is None and new_layout(lines, [o]) is None:
                why = "held: it would cut a set expression or a word"
            if why is None:
                cuts.append(o)
            else:
                out.append((key, why, clause))
        if cuts:
            new = new_layout(lines, sorted(set(cuts)))
            assert new and al(" ".join(new)) == al(" ".join(lines)), key
            if new != lines:
                would[key] = (lines, new)
    return would, out, errors, already


def apply_folder(folder):
    os.chdir(REPO)
    from w218 import _verses
    held = {"w205-held.txt": {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w205-held.txt").read_text(encoding="utf-8").splitlines()}}
    would, _out, errors, _already = _changes(folder)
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
    would, out, errors, already = _changes(None)
    show = lambda ls: [f"> {x}  " for x in ls]
    M = ["# A break before a finite trailing purpose clause (w205, w237; review only)", "",
         f"- Verses that would change: **{len(would)}**. Sites already broken: {already}. Sites held or outside: "
         f"{len(out)}.", ""]
    M += [f"- {n}: {w}" for w, n in Counter(w for _k, w, _c in out).most_common()]
    M += ["", "## Mosiah 18", ""]
    for k, (old, new) in would.items():
        if k.startswith("mosiah 18:"):
            M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Would change", ""]
    for k, (old, new) in would.items():
        M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Held or outside", ""] + [f"- {k}: {w}: *{c}*" for k, w, c in out]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would change", len(would), "| already broken", already, "| held", len(out), "| errors", len(errors), errors[:2])
    print(Counter(w for _k, w, _c in out).most_common())
    print("mosiah 18:", [k for k in would if k.startswith("mosiah 18:")])


if __name__ == "__main__":
    take_protected_out()   # C4: takes '--protected-out <path>' off sys.argv before anything reads it
    if sys.argv[1] == "--apply-folder":
        print(f"break before a finite trailing purpose clause: {len(apply_folder(sys.argv[2]))} verses")
    else:
        main(sys.argv[1])
