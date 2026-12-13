"""Class brief data for C6a complement-wh (m171 (a)): parse-label features and the readers' label for every asked item of the cell.

    python lever2_bofm_c56_brief.py cwh <run-dir>

Reads the run folder (private) and the sentence parse; writes <design-folder>/brief/cwh-items.json (per item: q-id, parse deprel of the clause head, marker word and
its UD deprel / upos, governor upos, outcome, readers' value, judged flag and Stan's side) and cwh-tables.txt (counts only). No sentence text, no verse key.
Never writes to the parse, the cache, overrides or the baseline.
"""
import sys, os, re, json, collections, csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "parse"))
import bofm_c56_guard as g                      # noqa: E402
import lever2_bofm_c56_pilot as P               # noqa: E402


def build(run):
    P.preflight(run)
    L = P.libs(); lt = L["lt"]
    out = run.parent / "brief"
    out.mkdir(exist_ok=True)
    qs = [q for s in ("pilot", "full") for q in json.loads((run / f"{s}-questions.json").read_text(encoding="utf-8"))
          if q["set"] != "cal" and q["class"] == "C6a" and q.get("cell") == "complement-wh" and q["lane"] == "main"]
    assert len(qs) == 211, len(qs)
    ans = P.answers_of(run, tuple(f"C6a-{s}" for s in ("p", "f")))
    idmap = json.loads((run / "idmap.json").read_text(encoding="utf-8"))
    bd = {q["id"]: q for q in json.loads((run / "audit-questions.json").read_text(encoding="utf-8"))}
    key = json.loads((run.parent / "slice" / "key-C6a.json").read_text(encoding="utf-8"))["items"]
    stan = {r["q_id"]: r["choice"] for r in csv.DictReader(open(run.parent / "slice" / "stan-export-C6a-final.csv", encoding="utf-8", newline=""))}
    need = {"|".join(idmap[q["id"]].split("|")[:4]) for q in qs}
    toks = {}
    for book, ch, v, si, t in lt.iter_bofm_sentences():
        k = f"{book}|{ch}|{v}|{si}"
        if k in need:
            toks[k] = t
    rows = []
    for q in qs:
        S = L["d"].view(toks["|".join(idmap[q["id"]].split("|")[:4])])
        h = S[q["head"] - 1]; m = S[q["mark"][0] - 1]
        gov = S[h["head"] - 1] if h["head"] else None
        got = [L["c567"].resolve(q, ans[r].get(q["id"])) if q["id"] in ans[r] else None for r in ("R1", "R2")]
        if None in got or "N" in got:
            oc = "unsure"
        elif got[0] != got[1]:
            oc = "split"
        elif got[0] == q["stanza"]:
            oc = "agree_both"
        else:
            oc = "differ_both"
        nonp = [x for x in S if x["upos"] != "PUNCT"]
        before = [x for x in S if x["id"] < q["lo"] and x["upos"] != "PUNCT"]
        prev = before[-1] if before else None
        side = None
        k = key.get(q["id"])
        if k and k["kind"] == "judged":
            side = "reader" if stan.get(q["id"]) == k["reader_side"] else "parse"
        rows.append({"id": q["id"], "head_deprel": h["deprel"], "head_upos": h["upos"], "marker": m["norm"].lower().strip(".,;:!?"), "marker_deprel": m["deprel"], "marker_upos": m["upos"],
                     "marker_is_head_dep": m["head"] == q["head"], "gov_upos": gov["upos"] if gov else "", "gov_deprel": gov["deprel"] if gov else "",
                     "len": q["hi"] - q["lo"] + 1, "prev_upos": prev["upos"] if prev else "", "prev_is_that": bool(prev and prev["norm"].lower() == "that"), "sent_initial": prev is None, "sent_has_punct_before": any(x["upos"] == "PUNCT" and x["id"] < q["lo"] for x in S), "outcome": oc, "reader": bd[q["id"]]["reader_value"] if q["id"] in bd else None,
                     "judged": bool(k and k["kind"] == "judged"), "stan_side": side})
    (out / "cwh-items.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "cwh":
        run = Path(sys.argv[2])
        sys.exit(g.run_guarded(lambda: build(run), run / "log" / "brief-cwh", lambda: P._cur[0]))
    raise SystemExit(__doc__)
