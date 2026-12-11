"""PARSE_CACHE_BAD_LEMMAS (parse step 2; read-only): verb lemmas in the live parse that are no English word, or that
are an unreduced past form. The word list is the CMU pronouncing dictionary (pipeline interpreter only), so a rare
archaic word can show up as a false candidate: the list is for review, and nothing here changes the parse.

    .venv/Scripts/python.exe 5-machinery/scripts/lemma_scan.py <out.md>"""
import collections, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
os.chdir(REPO)
import pronouncing  # noqa: E402
import bofm_generate as g  # noqa: E402

# past forms that are their own dictionary word, so the first test cannot see them
UNREDUCED = {"slain": "slay", "smitten": "smite", "spake": "speak", "begat": "beget", "wrought": "work", "hid": "hide",
             "shewn": "shew", "arisen": "arise", "forsaken": "forsake", "begotten": "beget", "risen": "rise",
             "labore": "labor"}


def main(out_path):
    pronouncing.init_cmu()
    words = {w for w, _p in pronouncing.pronunciations}
    assert {"flee", "dwell", "labor"} <= words and "flead" not in words, "calibration of the word list"
    bad, forms, total = collections.Counter(), collections.defaultdict(collections.Counter), 0
    for book in g.BOOKFILE:
        for _cv, sents in g.parse_book(book).items():
            for sent in sents:
                for t in sent:
                    lem = (t.lemma or "").lower()
                    if t.upos not in ("VERB", "AUX") or not lem.isalpha():
                        continue
                    total += 1
                    if lem not in words or lem in UNREDUCED:
                        bad[lem] += 1
                        forms[lem][t.form.lower()] += 1
    M = ["# Verb lemmas in the live parse that look wrong (read-only)", "",
         f"- Verb tokens read: {total:,}. Distinct suspect lemmas: {len(bad)}; tokens: {sum(bad.values()):,}.", "",
         "| lemma | tokens | word forms | likely lemma |", "|---|---|---|---|"]
    M += [f"| {lem} | {n} | {', '.join(f for f, _c in forms[lem].most_common(4))} | {UNREDUCED.get(lem, '')} |"
          for lem, n in bad.most_common()]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("suspect lemmas", len(bad), "tokens", sum(bad.values()))
    print(bad.most_common(40))


if __name__ == "__main__":
    main(sys.argv[1])
