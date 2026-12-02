"""Ablation in a scratch cache: revert chosen token edits in one verse to their pre-June values and
regenerate that verse. args: book cv pos[,pos...] [pos-group ...]  ('none' = no revert, control)."""
import sys, os, io, json, shutil, contextlib, copy
from h_common import *

book, cv = sys.argv[1], sys.argv[2]
groups = sys.argv[3:]
SCR = HERE / "ablate_cache"
SCR.mkdir(exist_ok=True)
for b in BOOKS:
    shutil.copy(REPO / "data/parses/v0-cache" / f"{b}.json", SCR / f"{b}.json")
os.environ["BOFM_V0_CACHE_DIR"] = str(SCR)
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g
assert str(g.CACHE_DIR) == str(SCR)
live = book_at("WORK", book)
base = book_at(BASE, book)
ch = int(cv.split(":")[0])


def revert(sents_live, sents_base, positions):
    """Set head/deprel of the given verse positions back to base, expressed in the live sentence numbering.
    Only valid when the base head lies in the same live sentence (asserted)."""
    s = copy.deepcopy(sents_live)
    fl, fb = flatten(sents_live), flatten(sents_base)
    for p in positions:
        t = fl[p]; hb = fb[p]["hp"]
        tok = s[t["si"]][[x[0] for x in s[t["si"]]].index(t["id"])]
        if hb == "ROOT":
            tok[1] = 0
        else:
            assert fl[hb]["si"] == t["si"], "base head outside the live sentence"
            tok[1] = fl[hb]["id"]
        tok[2] = fb[p]["rel"]
    return s


# self-test: reverting nothing is identity; reverting a position restores base (head pos, rel)
assert revert(live[cv], base[cv], []) == live[cv]
for grp in groups:
    pos = [] if grp == "none" else [int(x) for x in grp.split(",")]
    d = copy.deepcopy(live)
    d[cv] = revert(live[cv], base[cv], pos)
    fl = flatten(d[cv]); fb = flatten(base[cv])
    for p in pos:
        assert (fl[p]["hp"], fl[p]["rel"]) == (fb[p]["hp"], fb[p]["rel"]), p
    (SCR / f"{book}.json").write_text(json.dumps(d), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        out = g.generate(book, chap=ch)
    i = out.index(cv)
    lines = []
    for x in out[i + 1:]:
        if not x.strip():
            break
        lines.append(x)
    print(f"revert {grp}:")
    for x in lines:
        print("    |", x)
