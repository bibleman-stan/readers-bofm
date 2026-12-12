"""Build data/lexicon/participant-nouns.json - which nouns name a PARTICIPANT (the wiki's D3(a),
c5dc643: "a person, a group or a personified agent"; a time or place noun never counts).

Source: WordNet 3.0 (nltk), the noun's FIRST (most frequent) sense, judged by its hypernym
closure. A participant is under person.n.01, people.n.01, social_group.n.01,
spiritual_being.n.01 or animal.n.01. Every noun lemma that heads a subject in the live parse
(data/parses/v0-cache-conllu) is classified; a lemma WordNet does not know is left out (and
the matrix then does not count it). Run with a Python that has nltk + the wordnet corpus:

    py -3 5-machinery/scripts/build_participant_lexicon.py

Calibration (m23): "people" (the group noun; the wiki's lemma table 2026-12-12 corrected its lemma from "person"), "army", "angel", "man" must be participants; "fear",
"time", "land" must not.

AMBIGUOUS (atu-nlp-wiki 7a89b3d, D3(a)): a noun naming an event or state is not a participant even
where a lexicon also gives it a group sense ("a division among the people", Hel 10:1). Listed: a
participant whose first sense is a group only (no person, spiritual-being or animal sense on its
path) and which also has an event, act or state sense in WordNet [ours]. The matrix decides these
by context where it can and sends the rest to review. "division" and "meeting" must be ambiguous;
"king", "servant", "army", "people" must not.
"""
import json
from pathlib import Path
from nltk.corpus import wordnet as wn

REPO = Path(__file__).resolve().parent.parent.parent
CONLLU = REPO / "data" / "parses" / "v0-cache-conllu"
OUT = REPO / "data" / "lexicon" / "participant-nouns.json"
ROOTS = {"person.n.01", "people.n.01", "social_group.n.01", "spiritual_being.n.01", "animal.n.01"}
INDIVIDUAL = {"person.n.01", "spiritual_being.n.01", "animal.n.01"}
EVENTISH = {"noun.event", "noun.state", "noun.act"}


def ambiguous(lemma):
    ss = wn.synsets(lemma, pos=wn.NOUN)
    names = {s.name() for path in ss[0].hypernym_paths() for s in path}
    return not (names & INDIVIDUAL) and bool({s.lexname() for s in ss} & EVENTISH)


def participant(lemma):
    ss = wn.synsets(lemma, pos=wn.NOUN)
    if not ss:
        return None
    first = ss[0]
    names = {s.name() for path in first.hypernym_paths() for s in path}
    return bool(names & ROOTS)


def main():
    lemmas = set()
    for f in sorted(CONLLU.glob("*.conllu")):
        for line in f.read_text(encoding="utf-8").splitlines():
            c = line.split("\t")
            if len(c) >= 8 and c[3] == "NOUN" and c[7].startswith("nsubj"):
                lemmas.add(c[2].lower())
    out = {}
    for lem in sorted(lemmas):
        p = participant(lem)
        if p is not None:
            out[lem] = p
    for must in ("people", "army", "angel", "man"):        # the corrected lemma of "people" is "people" (it was "person")
        assert out.get(must) is True, f"calibration: {must} must be a participant"
    for mustnot in ("fear", "time", "land", "earth"):
        assert out.get(mustnot) is False, f"calibration: {mustnot} must not be a participant"
    amb = sorted(lem for lem, v in out.items() if v and ambiguous(lem))
    for must in ("division", "meeting"):
        assert must in amb, f"calibration: {must} must be ambiguous (group / event)"
    for mustnot in ("king", "servant", "army", "people"):
        assert mustnot not in amb, f"calibration: {mustnot} must not be ambiguous"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"source": "WordNet 3.0 first sense; roots " + ", ".join(sorted(ROOTS)),
                               "participant": out, "ambiguous": amb}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(lemmas)} subject noun lemmas; {len(out)} classified; "
          f"{sum(out.values())} participants ({len(amb)} group/event ambiguous) -> {OUT}")


if __name__ == "__main__":
    main()
