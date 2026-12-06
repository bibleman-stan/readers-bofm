"""Tables for the validator parse-repoint evidence doc (VALIDATOR_READS_STALE_PARSE, 2026-12-05).

    py -3 5-machinery/scripts/validator_repoint_report.py <dir>

<dir> holds the raw outputs this reads (all from the repo root, PYTHONIOENCODING=utf-8, on the same published text):
  run_all_before.txt               run_all.py with main's own code (default parse llm-direct; Mormon read against
                                     Words of Mormon's text)
  run_all_mormonfix_llmdirect.txt  BOFM_CONLLU_DIR=data/parses/llm-direct run_all.py on the new code
  run_all_after_lemma.txt          run_all.py on the new code: default parse = the export with own-word lemmas
  setdiff_parse_lemma.json         violation_diff.py --candidate data/text-files/v5-published
                                     --conllu-dir data/parses/llm-direct --candidate-conllu-dir data/parses/v0-cache-conllu
Prints markdown to stdout. Cross-check: for every parse-reading validator the violation_diff count on each side
equals the matching run_all count (same code, same parse, same text), so the set-diff and the gate measure the
same thing.
"""
import json, re, sys
from pathlib import Path

D = Path(sys.argv[1])
REPO = Path(__file__).resolve().parent.parent.parent
ROW = re.compile(r"^\s+(syntax|colometry)\s+(\S+\.py)\s+(.+?)\s+\[(?:OK|FAIL)\]\s*$", re.M)


def dash(path):
    out = {}
    for layer, name, status in ROW.findall(path.read_text(encoding="utf-8")):
        m = re.match(r"(\d+) violation", status)
        out[name] = (layer, 0 if status == "CLEAN" else int(m.group(1)) if m else status)
    return out


before, mid, after = (dash(D / f) for f in ("run_all_before.txt", "run_all_mormonfix_llmdirect.txt",
                                            "run_all_after_lemma.txt"))
base = json.loads((REPO / "5-machinery/validators/.baseline.json").read_text(encoding="utf-8"))
P = json.loads((D / "setdiff_parse_lemma.json").read_text(encoding="utf-8"))
prow = {r[0]: r for r in P["rows"]}
reads_parse = {n for n, r in prow.items() if r[1] == "env"}
bad = [(n, prow[n][2], mid[n][1], prow[n][3], after[n][1]) for n in sorted(reads_parse)
       if (prow[n][2], prow[n][3]) != (mid[n][1], after[n][1])]

print("## Counts per validator\n")
print("*before* = main's own code (llm-direct; Mormon read against Words of Mormon's text). "
      "*new code, llm-direct* = this branch's code on the old parse: Mormon fixed, BOFM-EP-1 / BOFM-R27 / BOFM-R07 "
      "reading word forms (the derived finiteness never runs here: llm-direct carries XPOS). "
      "*after* = this branch's code on the export with own-word lemmas and derived finiteness: what main will show. "
      "*baseline* = .baseline.json, which the hook compares *after* to.\n")
print("| validator | reads parse | before | new code, llm-direct | after | baseline | after − baseline |")
print("|---|:-:|---:|---:|---:|---:|---:|")
tot = [0] * 4
for name in sorted(after, key=lambda n: (after[n][0], n)):
    b, m, a = before.get(name, (0, "—"))[1], mid[name][1], after[name][1]
    bl = base.get(name, 0)
    d = a - bl
    print(f"| {name} | {'yes' if name in reads_parse else ''} | {b} | {m} | {a} | {bl} | {d:+}{' **▲**' if d > 0 else ''} |")
    for i, v in enumerate((b, m, a, bl)):
        tot[i] += v if isinstance(v, int) else 0
print(f"| **total** | | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} | {tot[2]-tot[3]:+} |")
print()
print("Cross-check violation_diff vs run_all (same code, parse and text): "
      + ("all equal." if not bad else "MISMATCH " + "; ".join(f"{n}: vd {a}/{c} vs run_all {b}/{d}" for n, a, b, c, d in bad)))
print()

print("## Books scanned and books skipped (llm-direct -> export)\n")
print("| validator | scanned llm-direct | scanned export | skips llm-direct | skips export |")
print("|---|---:|---:|---:|---:|")
for n in sorted(reads_parse):
    (nd, kd), (nc, kc) = P["detail"][n]["scanned"]["deployed"], P["detail"][n]["scanned"]["candidate"]
    print(f"| {n} | {nd} | {nc} | {kd} | {kc} |")
print()

print("## Per-violation set-diff, llm-direct -> export (same code, same published text)\n")
print("*new* = only on the export, *cleared* = only on llm-direct; identity = the validator's record with line "
      "numbers and parse sentence numbers replaced by verse references.\n")
print("| validator | count llm-direct | count export | records llm-direct | records export | new | cleared |")
print("|---|---:|---:|---:|---:|---:|---:|")
for n in sorted(reads_parse):
    r = prow[n]
    print(f"| {n} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} | {r[7]} |")
ctrl = [n for n, r in prow.items() if r[1] not in ("env", "docs") and (r[6] or r[7])]
print()
print("Control: validators that read no parse show 0 new / 0 cleared: "
      + ("yes, all." if not ctrl else "NO — " + ", ".join(ctrl)))
errs = {k: v["errors"] for k, v in P["detail"].items() if v["errors"]}
print("Runs that errored: " + (", ".join(errs) if errs else "none."))
print()

print("## Examples per validator (first 4 new, first 4 cleared)\n")
for n in sorted(reads_parse):
    d = P["detail"][n]
    if not (d["new"] or d["cleared"]):
        continue
    print(f"**{n}** — {len(d['new'])} new, {len(d['cleared'])} cleared\n")
    for x in d["new"][:4]:
        print(f"- \\+ `{x[:200]}`")
    for x in d["cleared"][:4]:
        print(f"- − `{x[:200]}`")
    print()
