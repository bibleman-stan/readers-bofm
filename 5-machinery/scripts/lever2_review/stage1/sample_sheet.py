"""Q2 hand-review sheet: a seeded sample of lever-2 verse records per class, weighted toward
verses whose generated lines differ between the pre-lever-2 parse and the live parse.
Prints everything a reader needs to judge each record. Usage: sample_sheet.py [class ...]"""
import json, random, sys, re
from collections import defaultdict
from common import load_book, SCR, REPO, ID, HEAD, DEPREL, UPOS, FORM, START, END

AUD = REPO / "data/parses/audit"
TARGET = {"PTA": 12, "PDS": 16, "LDA": 12, "BDD": 10, "CSA": 10, "WH": 10, "AND-THAT": 10, "PURE-THAT": 12}
RAT_FILES = {
    "PTA": ["ud-fullclass-gated-survivors.json"],
    "PDS": ["merged-survivors-PDS.json", "pds-wave2a-survivors.json", "pds-wave2b-survivors.json", "pds-wave2c-survivors.json"],
    "LDA": ["merged-survivors-LDA.json", "wave2-survivors-combined.json", "lever2-wave-alma37_4-survivors.json"],
    "BDD": ["merged-survivors-BDD.json", "wave2-survivors-combined.json", "bdd-wave3-survivors.json", "lever2-wave-alma37_4-survivors.json"],
    "CSA": ["lever2-wave-alma37_4-survivors.json", "lever2-wave5-survivors.json"],
    "WH": [], "AND-THAT": ["lever2-andthat-proposals.json"], "PURE-THAT": ["lever2-purethat-proposals.json"],
}


def rationale(cls, ref):
    out = []
    for f in RAT_FILES.get(cls, []):
        d = json.loads((AUD / f).read_text(encoding="utf-8"))
        if isinstance(d, dict):
            d = d.get("result", d)
            d = d.get("survivors", d.get("proposals", []))
        for x in d:
            if isinstance(x, dict) and x.get("ref") == ref:
                txt = x.get("reasoning") or ""
                for g in x.get("edit_groups", []):
                    txt += " | " + (g.get("rationale") or "")
                for e in x.get("edits", []):
                    if e.get("rationale"):
                        txt += " | " + e["rationale"]
                out.append(re.sub(r"\s+", " ", txt)[:700])
    return out


def main():
    rows = [r for r in json.loads((SCR / "eval_rows.json").read_text(encoding="utf-8"))
            if r["fate"] == "present" and r["class"] in TARGET]
    want = set(sys.argv[1:]) or set(TARGET)
    lines_base = json.loads((SCR / "lines_base.json").read_text(encoding="utf-8"))
    lines_live = json.loads((SCR / "lines_live.json").read_text(encoding="utf-8"))
    sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["class"]][r["ref"]].append(r)
    rng = random.Random(20261202)
    picked = {}
    for cls in TARGET:
        refs = sorted(by[cls])
        ld = [x for x in refs if by[cls][x][0]["lines_differ"]]
        rest = [x for x in refs if x not in set(ld)]
        rng.shuffle(ld); rng.shuffle(rest)
        n = TARGET[cls]
        k = min(len(ld), (2 * n + 2) // 3)
        sel = ld[:k] + rest[:n - k]
        if len(sel) < n:
            sel += ld[k:k + n - len(sel)]
        picked[cls] = sel
    (SCR / "sample_refs.json").write_text(json.dumps(picked), encoding="utf-8")
    for cls in TARGET:
        if cls not in want:
            continue
        print(f"\n################ {cls}: {len(picked[cls])} sampled of {len(by[cls])} verses "
              f"({sum(1 for x in by[cls] if by[cls][x][0]['lines_differ'])} line-deciding) ################")
        for n, ref in enumerate(picked[cls], 1):
            book, verse = ref.rsplit(" ", 1)
            W = load_book("WORK", book)[verse]
            toks = sorted((t for s in W for t in s), key=lambda t: t[START])
            bystart = {t[START]: t for t in toks}
            text = " ".join(t[FORM] for t in toks)
            text = re.sub(r" ([,.;:?!])", r"\1", text)
            rs = sorted(by[cls][ref], key=lambda r: r["start"])
            print(f"\n[{cls} {n}] {ref}  commits={sorted({r['commit'] for r in rs})}  line-deciding={rs[0]['lines_differ']}  sentences-now={len(W)}")
            print("  TEXT:", text)

            def show(v):
                if v is None: return "unaligned"
                h, d = v
                if h == -1: return f"{d} (ROOT)"
                if h in bystart: return f"{d} <- \"{bystart[h][FORM]}\"@{h}"
                return f"{d} <- {h}"
            for r in rs:
                t = bystart[r["start"]]
                i = toks.index(t)
                ctx = " ".join(x[FORM] for x in toks[max(0, i - 4):i]) + " [" + t[FORM] + "] " + " ".join(x[FORM] for x in toks[i + 1:i + 5])
                print(f"   word \"{t[FORM]}\"@{r['start']}  ctx: {ctx}")
                print(f"      was : {show(tuple(r['old']))}")
                print(f"      now : {show(tuple(r['new']))}")
                print(f"      stripped-A: {r['sA']:24} gave {show(tuple(r['sA_val']) if r['sA_val'] else None)}")
                print(f"      stripped-B: {r['sB']:24} gave {show(tuple(r['sB_val']) if r['sB_val'] else None)}")
                print(f"      llm-direct: {r['llm']:24} gave {show(tuple(r['llm_val']) if r['llm_val'] else None)}")
            if rs[0]["lines_differ"]:
                print("   LINES with pre-lever-2 parse:")
                for l in lines_base[book].get(verse, []): print("      |", l)
                print("   LINES with live parse (published):")
                for l in lines_live[book].get(verse, []): print("      |", l)
            for x in rationale(cls, ref)[:2]:
                print("   PROPOSAL:", x)


if __name__ == "__main__":
    main()
