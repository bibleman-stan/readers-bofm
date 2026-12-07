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


NOMINAL = ("NOUN", "PROPN", "PRON")


def wide_candidates(t, by):
    """--wide (atu-method 2026-12-06: candidate generation beyond the parse's own antecedent): every noun that could be the
    verb's subject - the parse's subject; the other noun of an 'N of N' pair around it (1 Ne 12:17 'the temptations of the
    devil, which blindeth': the parse picks devil); for a verb with no subject in the parse, the nearest noun before it.
    Returns [(noun token, reason)]. An auxiliary (hath / doth come, bind) takes its subject from the verb it serves."""
    if t["rel"].startswith("aux") and t["head"] in by:
        t = by[t["head"]]
    s, rel = subject(t, by)
    out = []
    if s is not None:
        out.append((s, "relative" if rel else "parse"))
        if s["rel"].startswith("nmod") and s["head"] in by and by[s["head"]]["upos"] in NOMINAL:
            out.append((by[s["head"]], "N-of-N head"))
        out += [(x, "N-of-N dependent") for x in by.values()
                if x["head"] == s["id"] and x["rel"].startswith("nmod") and x["upos"] in NOMINAL]
        if rel:
            # a chained relative (Alma 31:17 "the traditions ..., which doth bind them down to a belief of Christ, which doth
            # lead"): the antecedent sits inside an earlier relative clause - that clause's antecedent is a candidate too
            n, depth = s, 0
            while n["head"] in by and depth < 5:
                n, depth = by[n["head"]], depth + 1
                if n["rel"].startswith("acl") and n["head"] in by and by[n["head"]]["upos"] in NOMINAL:
                    out.append((by[n["head"]], "earlier relative's antecedent"))
                    break
    else:
        prev = [x for x in by.values() if x["id"] < t["id"] and x["upos"] in NOMINAL and x["form"].lower() not in REL]
        if prev:
            out.append((prev[-1], "nearest noun (no subject in parse)"))
    return out


def plural_wide(n, by):
    return n["form"].lower() in ("people", "them") or plural(n, by)


HATH_DOTH = {"hath", "doth"}   # atu-method 2026-12-06: Modern renders every hath "has" and doth "does" - the same gap


def scan_sentence_wide(sent):
    by = {t["id"]: t for t in sent}
    for t in sent:
        f = t["form"].lower()
        if not (ETH.match(f) or f in HATH_DOTH) or t["upos"] not in ("VERB", "AUX"):
            continue
        hits = [(n, why) for n, why in wide_candidates(t, by) if plural_wide(n, by)]
        if hits:
            yield t["form"], "; ".join(f"{n['form']} ({why})" for n, why in hits), ""


# atu-method's calibration for --wide, on the corpus itself: (book, ref, verb) it must find, and one it must not
WIDE_MUST = [("1nephi", "12:17", "blindeth"), ("1nephi", "12:17", "hardeneth"), ("1nephi", "12:17", "leadeth"),
             ("helaman", "15:7", "leadeth"), ("helaman", "15:7", "bringeth"), ("mosiah", "12:20", "meaneth"),
             ("moroni", "7:24", "cometh"), ("2nephi", "25:6", "hath"), ("alma", "31:17", "doth")]
WIDE_MUST_COUNT = {("alma", "31:17", "doth"): 2}   # "which doth bind them ... which doth lead"
WIDE_MUST_NOT = [("1nephi", "12:18", "divideth")]   # plus every bare "the Lord hath" in the corpus (checked in main)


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
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); ap.add_argument("--wide", action="store_true")
    a = ap.parse_args()
    _calibrate()
    scan = scan_sentence_wide if a.wide else scan_sentence
    rows = []
    for b in BOOKS:
        for ref, sent in sentences(R / "data/parses/v0-cache" / f"{b}.json"):
            for verb, subj, rel in scan(sent):
                rows.append((b, ref, verb, subj, rel, " ".join(t["form"] for t in sent)[:180]))
    if not rows:
        sys.exit("found nothing - refusing to report a zero the scan may not have earned")
    if a.wide:
        got = {(r[0], r[1], r[2].lower()) for r in rows}
        miss = [m for m in WIDE_MUST if m not in got]
        leak = [m for m in WIDE_MUST_NOT if m in got]
        short = [m for m, n in WIDE_MUST_COUNT.items() if sum(1 for r in rows if (r[0], r[1], r[2].lower()) == m) < n]
        # decoy: "the Lord hath" with a bare Lord (no conjunct: 2 Ne 28:5 "the Lord and the Redeemer hath" is a real
        # compound-subject candidate) must never come out plural
        lord, n_lord = [], 0
        for b in BOOKS:
            for ref, s in sentences(R / "data/parses/v0-cache" / f"{b}.json"):
                by = {t["id"]: t for t in s}
                for i, t in enumerate(s):
                    if t["form"].lower() == "hath" and i >= 2 and [x["form"] for x in s[i - 2:i]] == ["the", "Lord"] \
                            and not any(x["head"] == s[i - 1]["id"] and x["rel"] == "conj" for x in s):
                        n_lord += 1
                        if any(plural_wide(n, by) for n, _ in wide_candidates(t, by)):
                            lord.append((b, ref))
        if miss or leak or short or lord or not n_lord:
            sys.exit(f"calibration failed - must-find missed {miss}; must-not found {leak}; count short {short}; "
                     f"'the Lord hath' reported {[(r[0], r[1]) for r in lord][:5]}; decoy sentences {n_lord}; nothing written")
        print(f"calibration ok: all {len(WIDE_MUST)} must-finds found (Alma 31:17 doth x2); 1 Ne 12:18 divideth not found; "
              f"'the Lord hath' never reported ({n_lord} decoy sentences)")
    probe = [r for r in rows if r[0] == "1nephi" and r[1] == "12:17"]
    print(f"{len(rows)} -eth verbs with a plural subject; {len({r[2].lower() for r in rows})} verbs; "
          f"{sum(1 for r in rows if r[4])} through a relative pronoun; {len({(r[0], r[1]) for r in rows})} verses")
    print("1 Ne 12:17 (the flagged verse):", [(r[2], r[3]) for r in probe] or "NOT FOUND - the parse reads another antecedent")
    if a.out:
        Path(a.out).write_text("\n".join(["book\tref\tverb\tsubject\tvia_relative\tsentence"] +
                                         ["\t".join(r) for r in rows]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
