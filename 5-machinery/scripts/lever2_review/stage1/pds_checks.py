"""PDS-specific checks.
(1) cross-sentence edits that are NOT the root re-attachment (suspected applier numbering artifacts:
    ud_apply_pds.py applies a proposal's HEAD number as merged numbering without translating it).
(2) root re-attachments whose new head is a function word / pronoun / name (implausible governor).
(3) published lines that now carry an internal sentence stop (. ? !) followed by more words, base vs live.
(4) lever-2 edits sitting in verses that parse_book re-parses at load (Skousen-affected) - dead edits.
"""
import json, re, sys, io, contextlib
from collections import Counter
from common import BOOKS, CHAIN, load_book, SCR, REPO, ID, HEAD, DEPREL, UPOS, FORM, START

rows = [r for r in json.loads((SCR / "eval_rows.json").read_text(encoding="utf-8")) if r["fate"] == "present"]
prev_of = {CHAIN[i][0]: CHAIN[i - 1][0] for i in range(1, len(CHAIN))}


def sent_index(commit, book, verse):
    out = {}
    for si, s in enumerate(load_book(commit, book)[verse]):
        for t in s:
            out[t[START]] = (si, t[UPOS], t[FORM])
    return out


# self-test of the classifier on a synthetic record
def kind(old, new, tok_sent, newhead_sent):
    if old[1] == "root":
        return "root-reattach"
    if newhead_sent is None:
        return "new-head-is-root-or-unresolved"
    return "within-sentence" if tok_sent == newhead_sent else "CROSS-SENTENCE non-root"


assert kind((-1, "root"), (5, "conj"), 1, 0) == "root-reattach"
assert kind((40, "nsubj"), (5, "nsubj"), 1, 0) == "CROSS-SENTENCE non-root"      # known-bad
assert kind((40, "nsubj"), (44, "nsubj"), 1, 1) == "within-sentence"               # known-good

pds = [r for r in rows if r["class"] == "PDS"]
kinds = Counter()
cross = []
implaus = []
FUNC = {"PRON", "ADP", "DET", "PROPN", "ADV", "PUNCT", "CCONJ", "SCONJ", "PART", "INTJ", "NUM"}
for r in pds:
    si = sent_index(prev_of[r["commit"]], r["book"], r["verse"])
    tok = si.get(r["start"])
    nh = si.get(r["new"][0]) if r["new"][0] not in (-1, None) else None
    k = kind(tuple(r["old"]), tuple(r["new"]), tok[0] if tok else None, nh[0] if nh else None)
    kinds[k] += 1
    if k == "CROSS-SENTENCE non-root":
        cross.append((r["ref"], r["form"], r["old"][1], r["new"][1], nh[2]))
    if k == "root-reattach" and nh and nh[1] in FUNC:
        implaus.append((r["ref"], r["form"], r["new"][1], nh[2], nh[1]))
print(f"PDS present token edits: {len(pds)} in {len({r['ref'] for r in pds})} verses")
for k, v in kinds.most_common():
    print(f"   {k:34} {v}")
print(f"(1) cross-sentence non-root edits: {len(cross)} in {len({c[0] for c in cross})} verses; by label kept/changed: "
      f"{dict(Counter('same-label' if c[2] == c[3] else 'label-changed' for c in cross))}")
for c in cross[:14]:
    print("      ", c)
roots = kinds["root-reattach"]
print(f"(2) root re-attachments: {roots}; new head is a pronoun/name/function word: {len(implaus)} ({len(implaus) / roots:.0%}) by head POS {dict(Counter(i[4] for i in implaus))}")
for c in implaus[:14]:
    print("      ", c)
print("    new label of the re-attached root:", dict(Counter(r["new"][1] for r in pds if r["old"][1] == "root").most_common()))

# (3) internal sentence stops on a line
base = json.loads((SCR / "lines_base.json").read_text(encoding="utf-8"))
live = json.loads((SCR / "lines_live.json").read_text(encoding="utf-8"))
STOP = re.compile(r"[.?!][\"')\]]* +\(?[A-Z]")
assert STOP.search("precious things. And thus did") and not STOP.search("precious things, and thus did") and not STOP.search("And thus it ended.")
pds_refs = {r["ref"] for r in pds}


def count(d):
    n = 0; refs = set()
    for b in d:
        for v, ls in d[b].items():
            for l in ls:
                if STOP.search(l):
                    n += 1; refs.add(f"{b} {v}")
    return n, refs


nb, rb = count(base); nl, rl = count(live)
print(f"(3) lines with an internal sentence stop followed by a capitalised word: pre-lever-2 parse {nb} (in {len(rb)} verses); live {nl} (in {len(rl)} verses)")
new_refs = rl - rb
print(f"    verses that have such a line only with the live parse: {len(new_refs)}; of these PDS-merged verses: {len(new_refs & pds_refs)}; "
      f"verses that had one only with the base parse: {len(rb - rl)}")
ex = sorted(new_refs & pds_refs)[:6]
for ref in ex:
    b, v = ref.rsplit(" ", 1)
    l = next(l for l in live[b][v] if STOP.search(l))
    print(f"      {ref}: ({len(l.split())} words) {l[:230]}")
wl = sorted(len(l.split()) for ref in new_refs & pds_refs for l in live[ref.rsplit(' ', 1)[0]][ref.rsplit(' ', 1)[1]] if STOP.search(l))
if wl:
    print(f"    words per such line (PDS verses, live only): median {wl[len(wl) // 2]}, max {wl[-1]}, n={len(wl)}")

# (4) Skousen-affected verses
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g
dead = Counter(); deadrefs = set()
for b in BOOKS:
    with contextlib.redirect_stdout(io.StringIO()):
        aff = {f"{c}:{v}" for (c, v) in g._skousen_affected_verses(b)}
    for r in rows:
        if r["book"] == b and r["verse"] in aff and not r["class"].startswith("REPAIR"):
            dead[r["class"]] += 1; deadrefs.add(r["ref"])
print(f"(4) lever-2 token edits in verses that parse_book re-parses at load (edits never reach the engine): {sum(dead.values())} in {len(deadrefs)} verses {dict(dead)}")
