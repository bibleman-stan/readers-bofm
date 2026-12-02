"""Tree check on the parse the ENGINE loads (cache + Skousen re-parse + load-time repairs),
for the live cache and for a scratch copy of the pre-June cache; attribute any loop to the repair
function that made it. Nothing is written to the repo."""
import sys, os, io, json, subprocess, contextlib
from collections import Counter
from h_common import *
from h_tree import check_sentence

sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
sys.path.insert(0, str(REPO / "5-machinery"))
import bofm_generate as g
import parse_repair as pr

BASEDIR = HERE / "basecache"
BASEDIR.mkdir(exist_ok=True)
for b in BOOKS:
    p = BASEDIR / f"{b}.json"
    if not p.exists():
        p.write_bytes(subprocess.run(["git", "-C", str(REPO), "show", f"{BASE}:data/parses/v0-cache/{b}.json"],
                                     capture_output=True).stdout)


def as_lists(sent):
    return [[t.id, t.head, t.deprel] for t in sent]


# planted: a loop built from Tok objects must be caught through as_lists
T = g.Tok.from_dict
loop = [T([1, 2, "nsubj", "X", "a", "a", 0, 1]), T([2, 1, "x", "X", "b", "b", 2, 3]), T([3, 0, "root", "X", "c", "c", 4, 5])]
assert "cycle" in check_sentence(as_lists(loop))
assert check_sentence(as_lists([T([1, 0, "root", "X", "a", "a", 0, 1])])) == set()

ORDER = [("INV", pr._repair_inverted_speech), ("WLD", pr._repair_desiderative_would), ("CMP", pr._repair_orphaned_complement),
         ("NEEDS", pr._repair_must_needs), ("CROSS", pr._repair_crossing_clause), ("CROSS-N", pr._repair_crossing_conjunct),
         ("VOC", pr._repair_vocative_object), ("CC", pr._repair_fronted_coordinated_phrase), ("THERE", pr._repair_there_being),
         ("REL", pr._repair_light_relative)]
assert os.environ.get("BOFM_R_ASIDE", "") in ("", "0")

for label, cdir in (("WORK", REPO / "data/parses/v0-cache"), ("BASE", BASEDIR)):
    g.CACHE_DIR = cdir
    tags = Counter(); where = []
    culprit = Counter()
    for b in BOOKS:
        with contextlib.redirect_stdout(io.StringIO()):
            parsed = g.parse_book(b)
        for (c, v), sents in parsed.items():
            for si, s in enumerate(sents):
                tg = check_sentence(as_lists(s))
                if "cycle" in tg or "head_out_of_range" in tg or "dup_ids" in tg:
                    where.append((b, f"{c}:{v}", si, sorted(tg)))
                for t in tg:
                    tags[t] += 1
        # attribution on the raw cache, repair by repair
        raw = json.loads((cdir / f"{b}.json").read_text(encoding="utf-8"))
        for cv, sents in raw.items():
            for s in sents:
                toks = [T(x) for x in s]
                if "cycle" in check_sentence(as_lists(toks)):
                    culprit["raw"] += 1; continue
                for name, fn in ORDER:
                    fn(toks)
                    if "cycle" in check_sentence(as_lists(toks)):
                        culprit[name] += 1
                        print(f"   {label} {b} {cv}: loop made by {name}")
                        break
    print(f"[{label} loaded] tag counts {dict(tags)}")
    print(f"   loops/oor/dup sentences: {where}")
    print(f"   loop culprit by repair: {dict(culprit)}")
