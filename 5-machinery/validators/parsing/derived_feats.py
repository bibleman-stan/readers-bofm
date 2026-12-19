"""Finiteness and participle status derived from what the live-parse export carries.

The export (legacy-data/parses/v0-cache-conllu) has no XPOS and no FEATS: the live parse does not
store them. Four validators read those columns (BOFM-R21, BOFM-R29, compound_coord_ud, the
retired m4), and on the export those branches would see `_` and never fire. This module derives
the values they ask for from FORM + UPOS + DEPREL + HEAD, using the engine's OWN finiteness
surface test (bofm_generate._is_finite and its bare-participle forms, which the edition's line
rules use), corrected for simple pasts and stacked auxiliaries, so the validators judge
finiteness the way the edition does. A validator calls these only when the token has no FEATS /
XPOS of its own, so a parse that carries them (llm-direct) is read exactly as before.

  clause_finite(t, sent)  - the verb heads a tensed clause: tensed itself, or a finite aux
                            child supplies tense ("IS baptized", "HAD cast"); never with an
                            infinitival `to` mark.            (stands in for Mood=Ind/Imp/Sub,
                                                               VerbForm=Fin, Tense on a head)
  token_finite(t, sent)   - the token itself carries tense ("was", "sought", "beginneth"), not a
                            bare form under an aux ("go" in "did go") or after `to`.
                                                              (stands in for XPOS MD/VBZ/VBD/VBP)
  participle(t, sent)     - a VERB not tensed on its own surface and not an infinitive
                            ("slain", "having", "smiting").    (stands in for VerbForm=Part)

Calibration (m23): calibrate() measures agreement with llm-direct's own XPOS on every VERB/AUX
token (finite = MD/VBZ/VBD/VBP; participle = VBN/VBG; llm-direct's FEATS are too sparse to be the
reference: 2,015 of its VBN verbs carry no VerbForm), needs >= 0.90 both ways, and checks
must-finds on the export.
"""
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))
from bofm_generate import _STRONG_PARTICIPLES  # noqa: E402  the engine's bare-participle forms

VERBAL = {"VERB", "AUX"}


def has_feats(t) -> bool:
    """True when the parse gave this token XPOS or FEATS (llm-direct); False on the export."""
    return bool(t.feats) or (t.xpos not in ("", "_", None))


def _kids(t, sent):
    return [c for c in sent.tokens if c.head == t.id]


def _to_infinitive(t, sent) -> bool:
    return any(c.deprel == "mark" and (c.form or "").lower() == "to" for c in _kids(t, sent))


def _auxes(t, sent):
    return sorted((c for c in _kids(t, sent) if (c.deprel or "").startswith("aux")), key=lambda c: c.id)


def _participial_surface(f) -> bool:
    """-ing, -ed, or one of the engine's bare strong participles (bofm_generate._is_finite's test)."""
    return f.endswith("ing") or f.endswith("ed") or f in _STRONG_PARTICIPLES


def _surface_tensed(t, sent) -> bool:
    """The engine's surface test (bofm_generate._is_finite), with one structural correction: an
    -ed / strong form with its OWN subject and no auxiliary is a simple past ("he commanded"),
    which the engine's test, built to err toward non-finite, counts as a participle."""
    f = (t.form or "").lower()
    if f.endswith("ing"):
        return False
    if t.upos == "AUX" or f.endswith("eth") or f.endswith("est"):
        return True
    if _participial_surface(f):
        return any((c.deprel or "").startswith("nsubj") for c in _kids(t, sent)) and not _auxes(t, sent)
    return True


def token_finite(t, sent) -> bool:
    """The token itself carries tense (stands in for XPOS MD/VBZ/VBD/VBP)."""
    if t.upos not in VERBAL or _to_infinitive(t, sent):
        return False
    if t.upos == "AUX":
        head = next((h for h in sent.tokens if h.id == t.head), None)
        if head is not None:
            if _to_infinitive(head, sent):
                return False                           # "to be"
            first = _auxes(head, sent)
            if first and first[0].id != t.id and (t.deprel or "").startswith("aux"):
                return False                           # only the leftmost aux carries tense ("had BEEN")
        return _surface_tensed(t, sent)
    if _auxes(t, sent):
        return False                                   # the aux carries the tense ("did GO", "was TAUGHT")
    return _surface_tensed(t, sent)


def clause_finite(t, sent) -> bool:
    """The verb heads a tensed clause (stands in for Mood=Ind/Imp/Sub, VerbForm=Fin, Tense on a head)."""
    if t.upos not in VERBAL or _to_infinitive(t, sent):
        return False
    aux = _auxes(t, sent)
    if aux:
        return _surface_tensed(aux[0], sent)           # the leftmost aux decides ("HAVING been born": no)
    return _surface_tensed(t, sent)


def participle(t, sent) -> bool:
    """A participle (stands in for VerbForm=Part / XPOS VBN, VBG). Under an auxiliary: a perfect or
    passive/progressive one (UD aux lemma have / be: "had MADE", "was SENT", "having FLED") makes
    a participle; do-support and modals take the bare form ("did GO", "will GO"). With no
    auxiliary: an -ing / -ed / strong form that is not a simple past."""
    if t.upos != "VERB" or _to_infinitive(t, sent):
        return False
    aux = _auxes(t, sent)
    if aux:
        return any((a.lemma or "").lower() in ("have", "be") for a in aux)
    return _participial_surface((t.form or "").lower()) and not _surface_tensed(t, sent)


def calibrate(llm_dir, export_dir, books, agreement=True):
    """Agreement with llm-direct's XPOS (agreement=True) and must-finds on the export. Returns (report, failures)."""
    from atu_method.parsing.conllu_query import load_conllu
    FIN_X = {"MD", "VBZ", "VBD", "VBP"}
    agree = {"token_finite": [0, 0, 0, 0], "participle": [0, 0, 0, 0], "clause_finite": [0, 0, 0, 0]}
    for b in (books if agreement else []):
        for s in load_conllu(Path(llm_dir) / f"{b}.conllu"):
            for t in s.tokens:
                if t.upos not in VERBAL or t.xpos in ("", "_"):
                    continue
                aux = _auxes(t, s)
                ref = aux[0] if aux else t
                # clause finiteness is a property of clause HEADS (not of an aux / cop token), and an
                # imperative (Mood=Imp, XPOS VB) is a finite clause
                head_of_clause = not (t.deprel or "").startswith(("aux", "cop"))
                clause_gold = ((ref.xpos in FIN_X or ref.feats.get("Mood") == "Imp")
                               and not _to_infinitive(t, s))
                for name, gold, got in (("token_finite", t.xpos in FIN_X, token_finite(t, s)),
                                        ("clause_finite", clause_gold if head_of_clause else None,
                                         clause_finite(t, s)),
                                        ("participle", t.upos == "VERB" and t.xpos in ("VBN", "VBG"),
                                         participle(t, s))):
                    if gold is None:
                        continue
                    a = agree[name]
                    a[0 if gold and got else 1 if got else 2 if gold else 3] += 1
    report, fails = [], []
    for name, (tp, fp, fn, tn) in (agree.items() if agreement else []):
        p, r = tp / max(1, tp + fp), tp / max(1, tp + fn)
        report.append(f"{name}: precision {p:.3f}, recall {r:.3f} against llm-direct (tp {tp}, fp {fp}, fn {fn}, tn {tn})")
        if p < 0.9 or r < 0.9:
            fails.append(f"{name} agrees with llm-direct below 0.90 (p {p:.3f}, r {r:.3f})")
    # must-finds on the export, through the loader: 1 Ne 1:1 "was" finite; Alma 'having' participle
    probes = [("1nephi", "And it came to pass", "came", "token_finite", True),
              ("1nephi", "I, Nephi, having been born of goodly parents", "born", "participle", True),
              ("1nephi", "I, Nephi, having been born of goodly parents", "born", "clause_finite", False),
              ("1nephi", "I, Nephi, having been born of goodly parents", "was", "token_finite", True),
              ("1nephi", "I, Nephi, having been born of goodly parents", "been", "token_finite", False)]
    fns = {"token_finite": token_finite, "participle": participle, "clause_finite": clause_finite}
    for book, text_start, form, fn, want in probes:
        sents = [s for s in load_conllu(Path(export_dir) / f"{book}.conllu") if s.text.startswith(text_start)]
        tok = next((t for s in sents for t in s.tokens if t.form == form), None)
        s = next((s for s in sents if tok in s.tokens), None)
        got = fns[fn](tok, s) if tok else None
        report.append(f"must-{'find' if want else 'not'}: {book} '{form}' ({text_start[:30]}...) {fn} = {got} (want {want})")
        if got != want:
            fails.append(f"probe {book} {form} {fn}: got {got}, want {want}")
    return report, fails


if __name__ == "__main__":
    REPO = Path(__file__).resolve().parent.parent.parent.parent
    BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah",
             "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
    rep, fails = calibrate(REPO / "legacy-data/parses/llm-direct", REPO / "legacy-data/parses/v0-cache-conllu", BOOKS)
    print("\n".join(rep))
    print("calibration:", "PASS" if not fails else "FAIL: " + "; ".join(fails))
    sys.exit(1 if fails else 0)
