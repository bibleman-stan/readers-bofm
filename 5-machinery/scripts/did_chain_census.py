"""Census of 'did V1 and V2' chains the archaic swap can miss (Stan 2026-12-06, 1 Ne 8:11 'did go forth and partake' rendered
'went forth and partake'). From the live parse: every VERB that is a conj of a verb carrying the auxiliary 'did', with no
auxiliary of its own and a bare (base) form, i.e. the second verb shares the 'did'. build_book conjugates such a V2 only if
its lemma is a key of IRREGULAR_PAST (a deliberate safety limit), so every V2 lemma missing from that table is a miss.
Prints the missing lemmas with their sites; calibration: 1 Ne 8:11 'partake' must be found as a chain member.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/did_chain_census.py
"""
import sys, io, contextlib
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "5-machinery/scripts"))
sys.stdout.reconfigure(encoding="utf-8")
import bofm_generate as g  # noqa: E402
import build_book as bb  # noqa: E402

BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah", "alma", "helaman",
         "3nephi", "4nephi", "mormon", "ether", "moroni"]


def main():
    missing, found_cal = defaultdict(list), False
    total = 0
    for bk in BOOKS:
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            p = g.parse_book(bk)
        for (c, v), item in p.items():
            sents = item.get("sentences") if isinstance(item, dict) else item
            for s in sents:
                toks = s.get("tokens", s) if isinstance(s, dict) else s
                kids = defaultdict(list)
                for t in toks:
                    kids[t.head].append(t)
                for v1 in toks:
                    if not any(k.deprel == "aux" and (k.form or "").lower() == "did" for k in kids[v1.id]):
                        continue
                    stack = [v1]
                    while stack:
                        cur = stack.pop()
                        for v2 in kids[cur.id]:
                            if v2.deprel != "conj" or v2.upos != "VERB" or v2.id < v1.id:
                                continue
                            if any(k.deprel in ("aux", "aux:pass", "nsubj", "nsubj:pass") for k in kids[v2.id]):
                                continue
                            form = (v2.form or "").lower()
                            if form != (v2.lemma or "").lower() or form in ("slew", "do"):
                                continue  # not a bare form
                            total += 1
                            if bk == "1nephi" and (c, v) == (8, 11) and form == "partake":
                                found_cal = True
                            if form not in bb.IRREGULAR_PAST and form not in bb_did_skip():
                                missing[form].append(f"{bk} {c}:{v}")
                            stack.append(v2)
    if not found_cal:
        raise SystemExit("CALIBRATION FAILED - 1 Ne 8:11 'partake' not found as a did-chain member")
    print(f"did-chain second verbs (bare, sharing 'did'): {total}; lemmas missing from IRREGULAR_PAST: {len(missing)}")
    for form, sites in sorted(missing.items(), key=lambda kv: -len(kv[1])):
        print(f"  {form:14} {len(sites):3}  {', '.join(sites[:6])}{' …' if len(sites) > 6 else ''}")


def bb_did_skip():
    return {"skip-none"}


if __name__ == "__main__":
    main()
