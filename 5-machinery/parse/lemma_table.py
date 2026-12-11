"""Corrected lemmas for the export and the Text-Fabric dataset only (atu-nlp-wiki parse sweep 2026-12-10,
lemmas-features/; its 'conventions' rows are left out). The line rules keep the parser's lemmas: applying these to them
moves lines. Keys are the loader's (form lowercased, upos, lemma), plus single places read in context."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _rows(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


TABLE = {(r["form"], r["upos"], r["current_lemma"]): r["correct_lemma"] for r in _rows("lemma-corrections.tsv")}
PLACES = {(r["book"], r["ref"], int(r["sent"]), int(r["id"]), r["form"], r["upos"]): r["correct_lemma"]
          for r in _rows("lemma-corrections-tokens.tsv")}


def lookup(book, ref, sent, tid, form, upos, lemma):
    """the corrected lemma, or None where the table says nothing"""
    new = PLACES.get((book, ref, sent, tid, form, upos)) or TABLE.get((form.lower(), upos, lemma))
    return new if new and new != lemma else None


assert lookup("enos", "1:1", 0, 1, "Unto", "ADP", "to") == "unto", "calibration: lemma table - a table row"
assert lookup("omni", "1:22", 1, 44, "lay", "VERB", "lay") == "lie", "calibration: lemma table - a single place"
assert lookup("omni", "1:22", 1, 45, "lay", "VERB", "lay") is None, "calibration: lemma table - the same word elsewhere"
