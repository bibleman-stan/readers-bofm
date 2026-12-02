"""Test of the June premise 'parataxis is a comma-conditioned label': for every present edit whose
ORIGINAL label was parataxis, what label does the same word get when the verse is reparsed
with punctuation removed (variant A), and in llm-direct?  Also the same for root->X (PDS)."""
import json
from collections import Counter, defaultdict
from common import SCR
rows = [r for r in json.loads((SCR / "eval_rows.json").read_text(encoding="utf-8")) if r["fate"] == "present" and not r["class"].startswith("REPAIR")]
# self-check of the bucketing
assert "parataxis".split(":")[0] == "parataxis" and "acl:relcl".split(":")[0] == "acl"
for old_label in ("parataxis", "conj", "advcl", "acl"):
    sub = [r for r in rows if r["old"][1].split(":")[0] == old_label and r["new"][1].split(":")[0] != old_label]
    print(f"\noriginal label {old_label} -> relabelled to something else: {len(sub)} edits")
    for wit in ("sA_val", "sB_val", "llm_val"):
        c = Counter()
        for r in sub:
            v = r[wit]
            if not v:
                c["(unaligned)"] += 1; continue
            lab = v[1].split(":")[0]
            c["KEEPS " + old_label if lab == old_label else ("= edit's label" if lab == r["new"][1].split(":")[0] else "third label")] += 1
        n = len(sub)
        print(f"   {wit:8} " + ", ".join(f"{k} {v} ({v / n:.0%})" for k, v in c.most_common()))
    byc = defaultdict(Counter)
    for r in sub:
        v = r["sA_val"]
        lab = v[1].split(":")[0] if v else None
        byc[r["class"]]["keeps" if lab == old_label else "edit-label" if lab == r["new"][1].split(":")[0] else "third"] += 1
    for cls, c in sorted(byc.items()):
        n = sum(c.values())
        print(f"      stripped-A by class {cls:10} n={n:4d} keeps-original {c['keeps']:4d} ({c['keeps'] / n:.0%})  edit's label {c['edit-label']:4d} ({c['edit-label'] / n:.0%})  third {c['third']:4d}")
# what new labels were written: counts of edits that CREATE or REMOVE a hard-bar relation (ccomp/csubj/xcomp)
BAR = {"ccomp", "csubj", "xcomp"}
cr = [r for r in rows if r["new"][1].split(":")[0] in BAR and r["old"][1].split(":")[0] not in BAR]
rm = [r for r in rows if r["old"][1].split(":")[0] in BAR and r["new"][1].split(":")[0] not in BAR]
print(f"\nedits that WRITE a complement label (ccomp/csubj/xcomp) where there was none: {len(cr)}; by class {dict(Counter(r['class'] for r in cr))}")
print(f"edits that REMOVE a complement label: {len(rm)}; by class {dict(Counter(r['class'] for r in rm))}")
for name, sub in (("write-complement", cr), ("remove-complement", rm)):
    for wit in ("sA", "llm"):
        c = Counter(r[wit] if r[wit] in ("edit", "base") else "other" for r in sub)
        print(f"   {name:18} {wit:4} " + ", ".join(f"{k} {v} ({v / len(sub):.0%})" for k, v in c.most_common()))
rel = [r for r in rows if "relcl" in r["new"][1] and "relcl" not in r["old"][1]]
print(f"edits that WRITE acl:relcl: {len(rel)}; by class {dict(Counter(r['class'] for r in rel))}")
