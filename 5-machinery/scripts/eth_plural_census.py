"""Census for Stan's 2026-12-06 flag (1 Ne 12:17 "the temptations of the devil, which blindeth the eyes" -> Modern "blinds"):
every -eth verb whose subject the live parse reads as PLURAL. EModE allows -eth with a plural subject, but the Modern swap
turns every -eth into the singular -s, so these come out with the wrong number in Modern view.

Subject = the verb's nsubj (or, for a conjoined verb with none, the first conjunct's). A relative pronoun subject
(which / that / who) is replaced by the noun the relative clause hangs on (acl:relcl head). The live parse carries no
morphological features, so plural = a noun whose form differs from its lemma (temptations/temptation, men/man), a plural
pronoun (they, these, those, we, ye), or a coordinated subject (X and Y). Reads the live parse
data/parses/v0-cache/<book>.json - a measurement, not a gate; the parse's choice of antecedent is itself a reading.

    py -3 5-machinery/scripts/eth_plural_census.py [--out file.tsv]
"""
import argparse, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8")
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah",
         "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
REL = {"which", "that", "who", "whom"}
PL_PRON = {"they", "these", "those", "we", "ye"}
ETH = re.compile(r"^[a-z]+eth$")


def sentences(path):
    for ref, sents in json.loads(path.read_text(encoding="utf-8")).items():
        for s in sents:
            sent = [{"id": x[0], "head": x[1], "rel": x[2], "upos": x[3], "lemma": x[4], "form": x[5]} for x in s]
            yield ref, sent


def subject(tok, by):
    s = next((x for x in by.values() if x["head"] == tok["id"] and x["rel"].startswith("nsubj")), None)
    if s is None:
        if tok["rel"] == "conj" and tok["head"] in by:
            return subject(by[tok["head"]], by)
        return None, ""
    if s["form"].lower() in REL:
        root = tok
        while root["rel"] == "conj" and root["head"] in by:
            root = by[root["head"]]
        if root["rel"].startswith("acl") and root["head"] in by:
            return by[root["head"]], s["form"].lower()
    return s, ""


def plural(n, by):
    if n["form"].lower() in PL_PRON:
        return True
    # an inflected noun (temptations/temptation, men/man); "people" is lemmatized "person" but agrees either way - not counted
    if n["upos"] in ("NOUN", "PROPN") and n["form"].lower() != "people" and n["form"].lower() != n["lemma"].lower():
        return True
    # a coordinated subject counts only when a noun conjunct is joined by "and" (X and Y), not "or"
    for x in by.values():
        if x["head"] == n["id"] and x["rel"] == "conj" and x["upos"] in ("NOUN", "PROPN", "PRON"):
            if any(c["head"] == x["id"] and c["rel"] == "cc" and c["form"].lower() == "and" for c in by.values()):
                return True
    return False


def scan_sentence(sent):
    by = {t["id"]: t for t in sent}
    for t in sent:
        if not ETH.match(t["form"].lower()) or t["upos"] not in ("VERB", "AUX"):
            continue
        s, rel = subject(t, by)
        if s is not None and plural(s, by):
            yield t["form"], s["form"], rel


def _calibrate():
    """m23: must find 1 Ne 12:17's shape; must not flag a singular antecedent."""
    def mk(rows):
        return [{"id": i, "form": f, "lemma": l, "upos": u, "head": h, "rel": r} for i, (f, l, u, h, r) in enumerate(rows, 1)]
    good = mk([("temptations", "temptation", "NOUN", 0, "root"), ("which", "which", "PRON", 3, "nsubj"),
               ("blindeth", "blind", "VERB", 1, "acl:relcl"), ("and", "and", "CCONJ", 5, "cc"),
               ("hardeneth", "harden", "VERB", 3, "conj")])
    bad = mk([("devil", "devil", "NOUN", 0, "root"), ("which", "which", "PRON", 3, "nsubj"),
              ("blindeth", "blind", "VERB", 1, "acl:relcl")])
    got = list(scan_sentence(good))
    assert got == [("blindeth", "temptations", "which"), ("hardeneth", "temptations", "which")], got
    assert list(scan_sentence(bad)) == []


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out")
    a = ap.parse_args()
    _calibrate()
    rows = []
    for b in BOOKS:
        for ref, sent in sentences(R / "data/parses/v0-cache" / f"{b}.json"):
            for verb, subj, rel in scan_sentence(sent):
                rows.append((b, ref, verb, subj, rel, " ".join(t["form"] for t in sent)[:180]))
    if not rows:
        sys.exit("found nothing - refusing to report a zero the scan may not have earned")
    probe = [r for r in rows if r[0] == "1nephi" and r[1] == "12:17"]
    print(f"{len(rows)} -eth verbs with a plural subject; {len({r[2].lower() for r in rows})} verbs; "
          f"{sum(1 for r in rows if r[4])} through a relative pronoun; {len({(r[0], r[1]) for r in rows})} verses")
    print("1 Ne 12:17 (the flagged verse):", [(r[2], r[3]) for r in probe] or "NOT FOUND - the parse reads another antecedent")
    if a.out:
        Path(a.out).write_text("\n".join(["book\tref\tverb\tsubject\tvia_relative\tsentence"] +
                                         ["\t".join(r) for r in rows]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
