"""Which hand-sampled PDS token edits fall in the 'cross-sentence non-root' set of pds_checks.py?"""
import json
from common import CHAIN, load_book, SCR, START, UPOS, FORM
rows = [r for r in json.loads((SCR / "eval_rows.json").read_text(encoding="utf-8")) if r["fate"] == "present" and r["class"] == "PDS"]
picked = set(json.loads((SCR / "sample_refs.json").read_text(encoding="utf-8"))["PDS"])
prev_of = {CHAIN[i][0]: CHAIN[i - 1][0] for i in range(1, len(CHAIN))}
n = 0
for r in rows:
    if r["ref"] not in picked or r["old"][1] == "root":
        continue
    si = {}
    for k, s in enumerate(load_book(prev_of[r["commit"]], r["book"])[r["verse"]]):
        for t in s:
            si[t[START]] = (k, t[FORM])
    tok, nh = si.get(r["start"]), si.get(r["new"][0])
    if tok and nh and tok[0] != nh[0]:
        n += 1
        print(r["ref"], r["form"], r["old"][1], "->", r["new"][1], "new head:", nh[1], f"(token in sentence {tok[0]}, head in sentence {nh[0]})")
print("cross-sentence non-root edits inside the hand sample:", n)
