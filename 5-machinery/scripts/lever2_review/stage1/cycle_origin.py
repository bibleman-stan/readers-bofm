"""Q3 part 3: which load-time repair makes the 4 cycles, and does it also make them on the
pre-lever-2 parse (45278ed)? Runs each repair function in parse_repair.repair order on a copy."""
import sys, io, contextlib, copy
sys.path.insert(0, r"C:\Users\bibleman\repos\readers-bofm\5-machinery\scripts")
from common import load_book, ID, HEAD, DEPREL
from treecheck import check_sentence, self_test
self_test()
import bofm_generate as g
import parse_repair as pr
import inspect

CASES = [("2nephi", "1:12"), ("mosiah", "4:11"), ("mosiah", "4:24"), ("mosiah", "4:26")]
fns = [(n, f) for n, f in inspect.getmembers(pr, inspect.isfunction) if n.startswith("_repair_") and n != "_repair_gold_pos"]
print("repair functions:", [n for n, _ in fns])


def as_list(sent):
    return [[int(t.id), int(t.head), t.deprel, t.upos, t.lemma, t.form, t.start, t.end] for t in sent]


for commit in ("WORK", "45278ed"):
    for book, verse in CASES:
        raw = load_book(commit, book)[verse]
        sents = [[g.Tok.from_dict(d) for d in s] for s in raw]
        print(f"\n[{commit}] {book} {verse}: {len(sents)} sentence(s); raw flags {[check_sentence(s) for s in raw]}")
        # whole repair
        parsed = {tuple(int(x) for x in verse.split(":")): copy.deepcopy(sents)}
        with contextlib.redirect_stdout(io.StringIO()):
            pr.repair(parsed)
        after = [check_sentence(as_list(s)) for s in list(parsed.values())[0]]
        print("   after repair():", after)
        # each function alone
        for n, f in fns:
            for si, s in enumerate(sents):
                s2 = copy.deepcopy(s)
                try:
                    k = f(s2)
                except Exception as ex:
                    k = f"ERR {ex}"
                fl = check_sentence(as_list(s2))
                if k or fl != check_sentence(raw[si]):
                    changed = [(a.form, int(a.id), int(a.head), a.deprel, "->", int(b.head), b.deprel) for a, b in zip(s, s2) if (int(a.head), a.deprel) != (int(b.head), b.deprel)]
                    print(f"   {n} s{si}: fired={k} flags={fl} changed={changed}")
