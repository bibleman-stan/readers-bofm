"""Independent class attribution of present June edits, and the wave-3 landing check."""
import json, re
from collections import Counter, defaultdict
from h_common import *

AUD = REPO / "data/parses/audit"
REF_RE = re.compile(r'"ref"\s*:\s*"([a-z0-9\- ]+ \d+:\d+)"')


def refs(*names):
    out = set()
    for n in names:
        for p in AUD.glob(n):
            out |= set(REF_RE.findall(p.read_text(encoding="utf-8")))
    return out


# detector self-test
assert REF_RE.findall('{"ref": "1nephi 4:3", "x": 1, "ref":"words-of-mormon 1:16"}') == ["1nephi 4:3", "words-of-mormon 1:16"]
assert REF_RE.findall('{"reference": "1nephi 4:3"}') == []

edits = json.load(open(HERE / "h_edits.json"))
LDA = refs("candidates-LONG_DISTANCE_ATTACHMENT.json")
BDD = refs("candidates-BIGRAM_DEPREL_DIVERGENCE.json")
LDA4 = refs("lda-wave4-pool.json", "spray-output-LDA-wave4-*.json")
BDD4 = refs("bdd-wave4-pool.json", "spray-output-BDD-wave4-*.json")
CSA = refs("v2spray-csa-conj-misattachment-candidates.json", "spray-output-CSA-chunk*.json", "csa-wave5-pool.json")
print("cand sizes LDA", len(LDA), "BDD", len(BDD), "LDA4", len(LDA4), "BDD4", len(BDD4), "CSA", len(CSA))
FIX = {"ee9adf6": "PTA", "93469eb": "PDS", "53ddb1b": "PDS", "64b4703": "PDS", "79b4083": "PDS",
       "b907034": "WH", "9190831": "and-that", "09f2834": "pure-that", "b96f9bf": "CSA"}
cls = Counter(); vs = defaultdict(set); unk = []
for e in edits:
    if e["commit"] not in JUNE or e["fate"] != "present":
        continue
    r = f"{e['book']} {e['cv']}"
    if e["commit"] in FIX:
        c = FIX[e["commit"]]
    elif e["commit"] == "869bfa8":
        tags = [n for n, s in (("LDA", LDA4), ("BDD", BDD4), ("CSA", CSA)) if r in s]
        c = "869:" + "+".join(tags) if tags else "869:none"
    else:
        l, b = r in LDA, r in BDD
        c = "both" if l and b else "LDA" if l else "BDD" if b else "LDA/BDD:none"
    e["cls"] = c
    cls[c] += 1; vs[c].add(r)
for c in sorted(cls):
    print(f"{c:16}{cls[c]:6} tokens {len(vs[c]):5} verses")
print("total", sum(cls.values()))
json.dump(edits, open(HERE / "h_edits_cls.json", "w"), indent=0)

# ---- wave-3 landing: map each survivor edit row to the token by (sentence, id) at the parent commit, then by surface position
print("\n== wave-3 landing ==")
for f in ("lda-wave3-survivors.json", "bdd-wave3-survivors.json"):
    d = json.loads((AUD / f).read_text(encoding="utf-8"))
    st = Counter()
    for s in d["survivors"]:
        book, cv = s["ref"].rsplit(" ", 1)
        for g in s["edit_groups"]:
            for ed in g["edits"]:
                si = int(ed["sent_id"].rsplit("_s", 1)[1])
                col = ed["column"].upper()
                def val(commit):
                    sents = book_at(commit, book)[cv]
                    if si >= len(sents):
                        return ("nosent",)
                    t = [t for t in sents[si] if t[0] == ed["token"]]
                    if not t:
                        return ("notok",)
                    t = t[0]
                    return (t[5], t[6], str(t[1] if col == "HEAD" else t[2]))
                pre, at, now = val("79b4083"), val("10ce1eb"), val("WORK")
                key = "pre==new" if pre[-1] == str(ed["new"]) else ("landed" if at[-1] == str(ed["new"]) else "not-landed")
                st[key] += 1
                st["pre==baseline" if pre[-1] == str(ed["baseline"]) else "pre!=baseline"] += 1
                st["now==new" if now[-1] == str(ed["new"]) else "now!=new"] += 1
    print(f, len(d["survivors"]), "records", dict(st))
