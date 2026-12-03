"""m109: tables from ppche_eval.py's scores.json (counts and rates only - no gold text, no break positions).

    py -3 5-machinery/scripts/ppche/ppche_report.py
"""
import json, sys
from pathlib import Path

S = json.loads((Path.home() / "Dropbox/bom-reader-private/substrate/ppche-work/eval/scores.json").read_text(encoding="utf-8"))
COLS = ["head", "conj (head)", "conj (head + label)", "clause-conj, shared subject", "clause-conj, own subject",
        "series (all members)", "fronted frame", "speech (said-clause)", "ccomp", "acl:relcl", "advcl", "parataxis"]


def cell(d, k):
    if k not in d or d[k][1] == 0:
        return "-"
    ok, n = d[k]
    return f"{100 * ok / n:.0f}% ({n:,})" if k != "head" else f"{100 * ok / n:.1f}% ({n:,})"


def table(keys, title):
    print(f"\n### {title}\n")
    print("| | " + " | ".join(COLS) + " |")
    print("|---|" + "---|" * len(COLS))
    for k in keys:
        if k in S:
            print(f"| {k} | " + " | ".join(cell(S[k], c) for c in COLS) + " |")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    table(["ALL", "PPCME2", "PPCEME", "PPCMBE", "AV 1611", "Tyndale"], "Overall, by release, and the Bible texts")
    table(sorted(k for k in S if k.count(" ") == 1 and k.startswith("PPC")), "By period")
    gen = sorted(k for k in S if " | " in k)
    table(gen, "By period and genre")


if __name__ == "__main__":
    main()
