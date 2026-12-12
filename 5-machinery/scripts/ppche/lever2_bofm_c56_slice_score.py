"""Scorer for the blind judging slice (atu-method protocol note, point 4). Counts only.

    python lever2_bofm_c56_slice_score.py <key-file> <export.csv> <out-counts-file>
    python lever2_bofm_c56_slice_score.py --calibrate <key-file>

Reads the page's export (q_id,choice,timestamp; choice A, B, T = tie, U = unsure) and the key (id -> side of the readers, set, cell). Per class:
  judged items: reader-side wins; parse-side picks; ties and unsure (these count AGAINST the reader side); missing.
  reader-side share = wins / judged items answered (ties and unsure stay in the denominator); Wilson 95% lower bound; "evidence" only when the
  lower bound is above 0.5 on at least 100 answered judged items, otherwise "not powered" (descriptive only). Per cell the same counts.
  control items: the share of non-tie, non-unsure answers that took the readers' (decoy) side, with its Wilson interval; the result is VOID when the
  lower bound is above 0.5 (the judge favours that side by habit).
The scorer refuses to report until it passes the planted answer files (all reader-side, all parse-side, coin flip, all tie) on the real key.
"""
import sys, csv, json, math, random, collections
from pathlib import Path


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n
    c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def score(key, answers):
    """answers: {q_id: choice}. Returns the counts dict (keys: class_part_name)."""
    out = {}
    byc = collections.defaultdict(list)
    for qid, k in key["items"].items():
        byc[k["class"]].append((qid, k))
    for cls, lst in byc.items():
        for kind in ("judged", "control"):
            groups = collections.defaultdict(list)
            for qid, k in lst:
                if k["kind"] == kind:
                    groups[k["cell"]].append((qid, k)); groups["ALL"].append((qid, k))
            for grp, rows in groups.items():
                c = collections.Counter()
                for qid, k in rows:
                    a = answers.get(qid)
                    if a is None:
                        c["missing"] += 1
                    elif a == "T":
                        c["tie"] += 1
                    elif a == "U":
                        c["unsure"] += 1
                    elif a == k["reader_side"]:
                        c["reader_side"] += 1
                    else:
                        c["parse_side"] += 1
                suf = "" if grp == "ALL" else f"_{grp}"
                for name in ("reader_side", "parse_side", "tie", "unsure", "missing"):
                    out[f"{cls}_{kind}_{name}{suf}"] = c[name]
                out[f"{cls}_{kind}_asked{suf}"] = len(rows)
                ans_n = len(rows) - c["missing"]
                if kind == "judged":
                    lo, hi = wilson(c["reader_side"], ans_n)
                    out[f"{cls}_judged_share_pct{suf}"] = round(100 * c["reader_side"] / ans_n, 1) if ans_n else 0.0
                    out[f"{cls}_judged_wilson_lower_pct{suf}"] = round(100 * lo, 1)
                    if grp == "ALL":
                        out[f"{cls}_judged_verdict"] = ("evidence" if (lo > 0.5 and ans_n >= 100) else ("not powered" if ans_n < 100 else "no evidence"))
                else:
                    pick = c["reader_side"] + c["parse_side"]
                    lo, hi = wilson(c["reader_side"], pick)
                    out[f"{cls}_control_share_pct{suf}"] = round(100 * c["reader_side"] / pick, 1) if pick else 0.0
                    out[f"{cls}_control_wilson_lower_pct{suf}"] = round(100 * lo, 1)
                    out[f"{cls}_control_wilson_upper_pct{suf}"] = round(100 * hi, 1)
                    if grp == "ALL":
                        out[f"{cls}_control_verdict"] = "VOID: the judge favours the readers' side by habit" if lo > 0.5 else "ok"
    return out


def planted(key, kind):
    rnd = random.Random("calibrate")
    ans = {}
    for qid, k in key["items"].items():
        other = "B" if k["reader_side"] == "A" else "A"
        ans[qid] = {"reader": k["reader_side"], "parse": other, "coin": rnd.choice("AB"), "tie": "T"}[kind]
    return ans


def calibrate(key):
    """Planted answer files must give the planted result, or the scorer refuses to report."""
    cls = key["class"]
    r = score(key, planted(key, "reader"))
    assert r[f"{cls}_judged_share_pct"] == 100.0 and r[f"{cls}_control_share_pct"] == 100.0 and r[f"{cls}_control_verdict"].startswith("VOID"), "calibration: all reader-side"
    if r[f"{cls}_judged_asked"] >= 100:
        assert r[f"{cls}_judged_verdict"] == "evidence", "calibration: all reader-side must be evidence at 100 judged items"
    else:
        assert r[f"{cls}_judged_verdict"] == "not powered", "calibration: below 100 judged items must read not powered"
    r = score(key, planted(key, "parse"))
    assert r[f"{cls}_judged_share_pct"] == 0.0 and r[f"{cls}_control_share_pct"] == 0.0 and r[f"{cls}_control_verdict"] == "ok" and r[f"{cls}_judged_verdict"] != "evidence", "calibration: all parse-side"
    r = score(key, planted(key, "coin"))
    assert r[f"{cls}_judged_verdict"] != "evidence" and r[f"{cls}_control_verdict"] == "ok", "calibration: coin flip"
    assert r[f"{cls}_judged_wilson_lower_pct"] < 50.0, "calibration: coin flip lower bound"
    r = score(key, planted(key, "tie"))
    assert r[f"{cls}_judged_reader_side"] == 0 and r[f"{cls}_judged_tie"] == r[f"{cls}_judged_asked"] and r[f"{cls}_judged_verdict"] != "evidence", "calibration: all tie"
    assert r[f"{cls}_control_share_pct"] == 0.0 and r[f"{cls}_control_tie"] == r[f"{cls}_control_asked"], "calibration: all tie control"
    # a coin flip with ties and unsure mixed in, and a missing answer, keep the denominators straight
    a = planted(key, "reader"); first = next(iter(a)); a[first] = "U"; del a[sorted(a)[1]]
    r = score(key, a)
    assert r[f"{cls}_judged_unsure"] + r[f"{cls}_control_unsure"] == 1 and r[f"{cls}_judged_missing"] + r[f"{cls}_control_missing"] == 1, "calibration: unsure and missing"


def read_export(path):
    ans = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["choice"] not in ("A", "B", "T", "U"):
                raise ValueError("export: a choice outside A, B, T, U")
            ans[row["q_id"]] = row["choice"]
    return ans


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--calibrate":
        calibrate(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
        print("calibration passed")
    elif len(sys.argv) == 4:
        key = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        calibrate(key)
        ans = read_export(sys.argv[2])
        unknown = [q for q in ans if q not in key["items"]]
        assert not unknown, "export holds ids that are not in the key"
        res = score(key, ans)
        Path(sys.argv[3]).write_text("\n".join(f"{k}\t{v}" for k, v in res.items()) + "\n", encoding="utf-8")
    else:
        raise SystemExit(__doc__)
