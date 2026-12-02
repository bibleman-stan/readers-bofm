"""Per class: verses with a present edit whose generated lines differ (pre-June vs live parse)."""
import json
from collections import defaultdict
from h_common import *
edits = json.load(open(HERE / "h_edits_cls.json"))
diff = set(json.load(open(HERE / "h_lines_diff.json")))
assert "4nephi 1:41" in diff and "1nephi 1:1" not in diff  # known in / known out
MERGE = {"869:CSA": "CSA", "869:LDA": "LDA", "869:BDD": "BDD", "869:LDA+CSA": "CSA"}
vs = defaultdict(set)
for e in edits:
    if e["fate"] == "present" and e.get("cls"):
        vs[MERGE.get(e["cls"], e["cls"])].add(f"{e['book']} {e['cv']}")
for c in sorted(vs):
    print(f"{c:10} verses {len(vs[c]):4}  lines differ {len(vs[c] & diff):4}")
allv = set().union(*vs.values())
print("verses with a present June edit:", len(allv), "of which lines differ:", len(allv & diff), "; differing verses with no June edit:", len(diff - allv))
