"""PDS applier artefacts, measured independently.
(1) present PDS edits: root re-attach / cross-sentence / within-sentence, by base sentence index;
(2) root re-attachment labels and the POS of the new head;
(3) proposal-side test of the s0-numbering shortcut: for every HEAD edit on a token in s_k>0 with new head != 0,
    the applier lands on s0 token #new. Does the proposer's own rationale name that word, or the word with
    that number in s_k?"""
import json, re
from collections import Counter
from h_common import *

edits = json.load(open(HERE / "h_edits_cls.json"))
pds = [e for e in edits if e.get("cls") == "PDS"]
print("PDS present token edits:", len(pds), "verses:", len({(e['book'], e['cv']) for e in pds}))

FUNC = {"PRON", "PROPN", "DET", "ADP", "CCONJ", "SCONJ", "PART", "AUX", "PUNCT", "INTJ", "NUM"}
kind = Counter(); lab = Counter(); hpos = Counter(); cross_v = set(); cross_dir = Counter(); bad_root_examples = []
for e in pds:
    fb = flatten(book_at(BASE, e["book"])[e["cv"]]); fw = flatten(book_at("WORK", e["book"])[e["cv"]])
    t = fb[e["pos"]]
    old_hp, new_hp = e["old"][0], e["new"][0]
    if old_hp == "ROOT" and new_hp != "ROOT":
        kind["root-reattach"] += 1; lab[e["new"][1]] += 1
        h = fw[int(new_hp)]
        hpos[h["upos"]] += 1
        if h["upos"] in FUNC:
            bad_root_examples.append((e["book"], e["cv"], t["form"], "->", h["form"], h["upos"], e["new"][1]))
    elif new_hp not in ("ROOT", "BAD", "DUP") and fb[int(new_hp)]["si"] != t["si"]:
        d = "earlier" if fb[int(new_hp)]["si"] < t["si"] else "later"
        kind["cross-" + d] += 1; cross_v.add((e["book"], e["cv"])); cross_dir[d] += 1
    else:
        kind["within/other"] += 1
print(dict(kind)); print("cross verses", len(cross_v))
print("root-reattach labels", lab.most_common(8))
print("root-reattach new-head UPOS", hpos.most_common())
print("new head in", sorted(FUNC), ":", len(bad_root_examples))
for x in bad_root_examples[:60]:
    print("   ", *x)

# (3) proposal-side test
AUD = REPO / "data/parses/audit"
FILES = {"93469eb": "merged-survivors-PDS.json", "53ddb1b": "pds-wave2a-survivors.json",
         "64b4703": "pds-wave2b-survivors.json", "79b4083": "pds-wave2c-survivors.json"}
PARENT = {"93469eb": "4534cce", "53ddb1b": "76dd5fe", "64b4703": "53ddb1b", "79b4083": "64b4703"}


def mentions(text, form):
    return re.search(r"[\"'`(\s]" + re.escape(form) + r"[\"'`)\s,.;:]", " " + text + " ", re.I) is not None


# detector self-test
assert mentions('attach to "nourish" (s1 token 5)', "nourish") and not mentions('attach to "nourished"', "nourish")
res = Counter(); ex = []
for c, f in FILES.items():
    d = json.loads((AUD / f).read_text(encoding="utf-8"))
    sv = d.get("survivors") or d["result"]["survivors"]
    for s in sv:
        book, cv = s["ref"].rsplit(" ", 1)
        sents = book_at(PARENT[c], book).get(cv)
        if not sents:
            continue
        g = s["edit_groups"][0]
        text = (g.get("rationale") or "") + " " + (s.get("reasoning") or "")
        for ed in g["edits"]:
            if ed["column"].upper() != "HEAD":
                continue
            si = int(ed["sent_id"].rsplit("_s", 1)[1])
            try:
                nh = int(ed["new"])
            except ValueError:
                continue
            if si == 0 or nh == 0 or si >= len(sents):
                continue
            s0 = {t[0]: t[5] for t in sents[0]}
            sk = {t[0]: t[5] for t in sents[si]}
            landed, alt = s0.get(nh), sk.get(nh)
            if landed is None:
                res["new head beyond s0 length (landed in a later sentence)"] += 1; continue
            if landed.lower() == (alt or "").lower():
                res["same form in s0 and s_k (undecidable)"] += 1; continue
            ml, ma = mentions(text, landed), mentions(text, alt or "\x00")
            key = "rationale names landed s0 word only" if ml and not ma else \
                  "rationale names s_k word only (MIS-ADDRESSED)" if ma and not ml else \
                  "names both" if ml and ma else "names neither"
            origin = "root-origin" if str(ed["baseline"]) == "0" else "nonroot-origin"
            res[(origin, key)] += 1
            if "MIS" in key and origin == "nonroot-origin":
                ex.append((c, s["ref"], ed["sent_id"], ed["token"], "landed:", landed, "meant?:", alt))
            if origin == "nonroot-origin":
                res[("nonroot-origin", "ALL")] += 1
print("\nproposal-side shortcut test:", dict(res))
for x in ex[:25]:
    print("   ", *x)
