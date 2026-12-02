"""Which verses' generated lines depend on the lever-2 edits, under today's engine?

Usage: lines_effect.py dump <label>     (cache chosen by env BOFM_V0_CACHE_DIR; writes lines_<label>.json)
       lines_effect.py prep-base        (writes scratch basecache/ from git 45278ed; scratch only)
       lines_effect.py compare          (lines_base.json vs lines_live.json)
generate() is called in memory only - nothing is written to the repo.
"""
import sys, io, json, os, contextlib, subprocess
from pathlib import Path
SCR = Path(__file__).resolve().parent
REPO = Path(r"C:\Users\bibleman\repos\readers-bofm")
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon",
         "mosiah", "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]


def per_verse(lines):
    out, cur = {}, None
    import re
    for ln in lines:
        if re.fullmatch(r"\d+:\d+", ln):
            cur = ln
            out[cur] = []
        elif ln and cur:
            out[cur].append(ln)
    return out


cmd = sys.argv[1]
if cmd == "prep-base":
    d = SCR / "basecache"
    d.mkdir(exist_ok=True)
    for b in BOOKS:
        raw = subprocess.run(["git", "-C", str(REPO), "show", f"45278ed:data/parses/v0-cache/{b}.json"], capture_output=True).stdout
        (d / f"{b}.json").write_bytes(raw)
    print("base cache written to", d)
elif cmd == "dump":
    label = sys.argv[2]
    sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
    import bofm_generate as g
    print("CACHE_DIR =", g.CACHE_DIR)
    if label == "base":
        assert str(g.CACHE_DIR).startswith(str(SCR)), "base dump must read the scratch cache"
    out = {}
    for b in BOOKS:
        with contextlib.redirect_stdout(io.StringIO()):
            lines = g.generate(b)
        out[b] = per_verse(lines)
        print(b, len(out[b]), "verses", sum(len(v) for v in out[b].values()), "lines", flush=True)
    (SCR / f"lines_{label}.json").write_text(json.dumps(out), encoding="utf-8")
elif cmd == "compare":
    A = json.loads((SCR / "lines_base.json").read_text(encoding="utf-8"))
    B = json.loads((SCR / "lines_live.json").read_text(encoding="utf-8"))
    # known-good / known-bad for the comparison itself
    assert per_verse(["1:1", "a b", "c", "", "1:2", "d"]) == {"1:1": ["a b", "c"], "1:2": ["d"]}
    assert {"x": ["a b", "c"]} != {"x": ["a b c"]}
    diff = {}
    na = nb = 0
    for b in BOOKS:
        na += sum(len(v) for v in A[b].values())
        nb += sum(len(v) for v in B[b].values())
        for v in B[b]:
            if A[b].get(v) != B[b][v]:
                diff[f"{b} {v}"] = (len(A[b].get(v, [])), len(B[b][v]))
    more = sum(1 for a, b in diff.values() if b > a)
    fewer = sum(1 for a, b in diff.values() if b < a)
    print(f"lines with base parse: {na}; with live parse: {nb}; verses whose lines differ: {len(diff)} "
          f"(live has more lines: {more}; fewer: {fewer}; same count, different cut: {len(diff) - more - fewer})")
    (SCR / "lines_diff.json").write_text(json.dumps(diff), encoding="utf-8")
