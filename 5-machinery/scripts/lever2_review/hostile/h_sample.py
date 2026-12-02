"""Independent hand-review sample: 4 present token edits per class (8 classes = 32), seed 7331,
excluding verses the reviewer sampled. Prints verse text, the edit, and the live parse for context."""
import json, random, sys
from collections import defaultdict
from h_common import *

SEED = 7331
PER = 4
edits = json.load(open(HERE / "h_edits_cls.json"))
REV = json.loads((Path(r"C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\lever2") / "sample_refs.json").read_text(encoding="utf-8"))
rev_refs = set()
def walk(x):
    if isinstance(x, str):
        rev_refs.add(x.lower())
    elif isinstance(x, list):
        for y in x: walk(y)
    elif isinstance(x, dict):
        for y in x.values(): walk(y)
walk(REV)
assert len(rev_refs) >= 80, len(rev_refs)
MERGE = {"869:CSA": "CSA", "869:LDA": "LDA", "869:BDD": "BDD", "869:LDA+CSA": "CSA", "both": "LDA"}
pool = defaultdict(list)
for e in edits:
    if e["fate"] != "present" or not e.get("cls") or e["commit"] not in JUNE:
        continue
    c = MERGE.get(e["cls"], e["cls"])
    if f"{e['book']} {e['cv']}" in rev_refs:
        continue
    pool[c].append(e)
rng = random.Random(SEED)
sample = []
for c in sorted(pool):
    items = sorted(pool[c], key=lambda e: (e["book"], e["cv"], e["pos"]))
    seen = set(); picks = []
    for e in rng.sample(items, len(items)):
        if (e["book"], e["cv"]) in seen:
            continue
        seen.add((e["book"], e["cv"])); picks.append(e)
        if len(picks) == PER:
            break
    for e in picks:
        sample.append((c, e))
json.dump([{**e, "cls": c} for c, e in sample], open(HERE / "h_sample.json", "w"), indent=1)

sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
out = []
for n, (c, e) in enumerate(sample, 1):
    W = book_at("WORK", e["book"])[e["cv"]]; Bz = book_at(BASE, e["book"])[e["cv"]]
    fw, fb = flatten(W), flatten(Bz)
    t = fw[e["pos"]]
    def hd(hp, f):
        return "ROOT" if hp == "ROOT" else f"{f[int(hp)]['form']}#{hp}"
    text = " ".join(x["form"] for x in fw)
    out.append(f"\n#{n} [{c}] {e['book']} {e['cv']} commit {e['commit']}  word '{t['form']}'#{e['pos']}")
    out.append(f"   BASE: {fb[e['pos']]['rel']} <- {hd(fb[e['pos']]['hp'], fb)}    NEW: {e['new'][1]} <- {hd(e['new'][0], fw)}")
    out.append(f"   TEXT: {text}")
    # live parse (non-punct) for the sentence holding the token, and the base for that span
    out.append("   LIVE: " + " ".join(f"{x['pos']}:{x['form']}/{x['rel']}>{x['hp']}" for x in fw if x['si'] == t['si'] and x['upos'] != 'PUNCT'))
    if len(fb) and fb[e['pos']]['si'] != 0 or len(Bz) > 1:
        out.append("   BASE-SENT-STARTS: " + str(sorted(boundaries(fb))))
sys.stdout.buffer.write("\n".join(out).encode("utf-8"))
