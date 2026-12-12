"""a61 aimed parse check (decided under Stan's delegation; bofm-decision-log a61): merge two line-blind
readers' UD corrections into the overlay the w37 simulation reads.

A change is kept only where BOTH readers propose the identical (sentence, token, head, deprel). A case's
kept changes are applied together and must leave a valid tree (one root per sentence, no cycles,
every head inside the sentence) - the tree-validity gate; a case that fails it keeps none.

    python 5-machinery/scripts/a61_merge.py <cases.json> <reader-A.json> <reader-B.json> [--append]

--append (round 2 on, 2026-12-03): keep the overlay's existing corrections and case records and add this
round's; a new correction for a token the overlay already corrects is refused, never overwritten.

Writes data/text-files/v3-adjudication/a61-parse-overlay.json (corrections + per-case record). The
live parse (data/parses/v0-cache-conllu) is not touched: that waits for the shipping gates."""
import json, sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "data/text-files/v3-adjudication/a61-parse-overlay.json"


def valid(tokens_by_sent):
    for sid, toks in tokens_by_sent.items():
        heads = {t["id"]: t["head"] for t in toks}
        if sum(1 for h in heads.values() if h == 0) != 1:
            return False, f"sent {sid}: {sum(1 for h in heads.values() if h == 0)} roots"
        for i in heads:
            seen, j = set(), i
            while j != 0:
                if j in seen or j not in heads:
                    return False, f"sent {sid}: cycle or missing head at {i}"
                seen.add(j); j = heads[j]
    return True, ""


def main():
    cases = {c["case"]: c for c in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))}
    A = {r["case"]: r for r in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))}
    B = {r["case"]: r for r in json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))}
    # calibration (m23): the validity gate must reject a cycle and accept the parse as it stands
    c0 = next(iter(cases.values()))
    by0 = {}
    for t in c0["tokens"]:
        by0.setdefault(t["sent"], []).append(dict(t))
    assert valid(by0)[0], "calibration: the unchanged parse must be a valid tree"
    bad = {k: [dict(t) for t in v] for k, v in by0.items()}
    first = next(iter(bad.values()))
    root = next(t for t in first if t["head"] == 0); kid = next(t for t in first if t["head"] == root["id"])
    root["head"] = kid["id"]
    assert not valid(bad)[0], "calibration: a cycle must be rejected"

    corrections, record = [], []
    for name, c in cases.items():
        a, b = A.get(name, {}), B.get(name, {})
        ka = {(x["sent"], x["id"], x["head"], x["deprel"]) for x in a.get("changes", [])} if a.get("verdict") == "wrong" else set()
        kb = {(x["sent"], x["id"], x["head"], x["deprel"]) for x in b.get("changes", [])} if b.get("verdict") == "wrong" else set()
        agreed = ka & kb
        by = {}
        for t in c["tokens"]:
            by.setdefault(t["sent"], []).append(dict(t))
        for (sid, tid, h, d) in agreed:
            for t in by[sid]:
                if t["id"] == tid:
                    t["head"], t["deprel"] = h, d
        ok, why = valid(by)
        kept = sorted(agreed) if ok else []
        form = {(t["sent"], t["id"]): t["form"] for t in c["tokens"]}
        for (sid, tid, h, d) in kept:
            corrections.append({"case": name, "sent": sid, "id": tid, "form": form[(sid, tid)], "head": h, "deprel": d})
        record.append({"case": name, "A": a.get("verdict"), "B": b.get("verdict"), "agreed_changes": len(agreed),
                       "kept": len(kept), "tree_gate": "pass" if ok else why,
                       "disagreed": sorted((ka | kb) - agreed), "A_reason": a.get("reason", ""), "B_reason": b.get("reason", "")})
    if "--append" in sys.argv and OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8"))
        have = {(c["case"], c["sent"], c["id"]) for c in old["corrections"]}
        clash = [c for c in corrections if (c["case"], c["sent"], c["id"]) in have]
        assert not clash, f"--append: these tokens are already corrected in the overlay: {clash}"
        n_old = len(old["corrections"])
        corrections = old["corrections"] + corrections
        record = old.get("cases", []) + record
        print(f"appended to the {n_old} existing corrections")
    OUT.write_text(json.dumps({"about": "a61 aimed parse check - corrections both line-blind UD readers agreed on; "
                                        "read by seam_sim.py only (live v0-cache waits for the shipping gates)",
                               "corrections": corrections, "cases": record}, indent=1, ensure_ascii=False), encoding="utf-8")
    for r in record:
        print(f"{r['case']:14} A={r['A']:9} B={r['B']:9} agreed {r['agreed_changes']} kept {r['kept']} gate {r['tree_gate']}"
              + (f"  disagreed {r['disagreed']}" if r["disagreed"] else ""))
    print(len(corrections), "corrections ->", OUT)


if __name__ == "__main__":
    main()
