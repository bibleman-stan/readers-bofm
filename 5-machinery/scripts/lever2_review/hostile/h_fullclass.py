"""781 full-class candidates: were they all run? Counts the chunk outputs and the gated survivors."""
import json, re
from collections import Counter
from h_common import *
AUD = REPO / "data/parses/audit"
cand = json.loads((AUD / "ud-correction-fullclass-candidates.json").read_text(encoding="utf-8"))
REF_RE = re.compile(r'"ref"\s*:\s*"([a-z0-9\- ]+ \d+:\d+)"')
crefs = set(REF_RE.findall(json.dumps(cand)))
print("candidate file top keys:", list(cand)[:10] if isinstance(cand, dict) else type(cand), "distinct refs", len(crefs))
tot = Counter(); prefs = set(); wedit = set(); nocorr = set()
for p in sorted(AUD.glob("spray-output-UD-fullclass-chunk*of8.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    r = d.get("result", d)
    for k in ("total", "returned", "with_edits", "no_corrections"):
        tot[k] += r.get(k, 0) or 0
    for pr in r.get("proposals", []):
        prefs.add(pr["ref"])
        eds = [e for g in pr.get("edit_groups", []) for e in g.get("edits", [])] if "edit_groups" in pr else pr.get("edits", [])
        (wedit if eds else nocorr).add(pr["ref"])
print("chunk sums:", dict(tot))
print("distinct proposal refs:", len(prefs), "with edits:", len(wedit), "without:", len(nocorr))
print("candidate refs never returned:", len(crefs - prefs), sorted(crefs - prefs)[:10])
g = json.loads((AUD / "ud-fullclass-gated-survivors.json").read_text(encoding="utf-8"))
grefs = set(REF_RE.findall(json.dumps(g)))
print("gated survivors refs:", len(grefs), "keys:", list(g)[:8] if isinstance(g, dict) else "")
if isinstance(g, dict):
    for k, v in g.items():
        if not isinstance(v, list):
            print("  ", k, str(v)[:300])
print("with-edit refs not gated through:", len(wedit - grefs))
