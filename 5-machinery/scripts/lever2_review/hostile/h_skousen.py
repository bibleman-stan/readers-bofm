"""Are any present lever-2 edits in verses the engine re-parses at load (Skousen restorations),
so the cache entry -- and the edit -- never reaches generate()?"""
import json, re, sys
from collections import Counter
from h_common import *

sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g

edits = json.load(open(HERE / "h_edits.json"))
aff = set()
for (b, ch, v) in g._load_skousen_restorations():
    aff.add((b, f"{ch}:{v}"))
# known-good / known-bad for the membership test
assert len(aff) > 0, "restoration file empty?"
some = next(iter(aff))
assert some in aff and ("nobook", "0:0") not in aff
print("skousen-affected verses:", len(aff), sorted(aff)[:20])
pres = [e for e in edits if e["fate"] == "present" and e["commit"] in JUNE]
hit = [e for e in pres if (e["book"], e["cv"]) in aff]
print("present June edits in re-parsed verses:", len(hit), "verses:", sorted({(e['book'], e['cv']) for e in hit}))
print(Counter(e["commit"] for e in hit))
