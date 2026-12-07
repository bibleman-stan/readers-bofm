"""Bucket-aware diff for validate_rule_28_ud.py (violation_diff keys a record by its text only, and this validator prints PASS
and violation records in the same format under different section headers - so a PASS -> violation move is invisible to it).

    py -3 5-machinery/scripts/bucket_diff_rule28.py <deployed v5 dir> <candidate v5 dir>

Runs the validator with BOFM_FULL_REPORT=1 on each text (via BOFM_PUBLISHED_DIR flat copies, as violation_diff does) and
prints every sentence whose bucket differs. Calibration: a record moved between sections in a planted report must show.
"""
import os, re, subprocess, sys, tempfile, shutil
from pathlib import Path
R = Path(__file__).resolve().parents[2]
VAL = R / "5-machinery/validators/colometry/validate_rule_28_ud.py"


sys.path.insert(0, str(R / "5-machinery/scripts"))
import violation_diff as vd                           # noqa: E402  (its flat_copy: <book>.txt copies)


def buckets(report):
    out, sec = {}, None
    for l in report.splitlines():
        m = re.match(r"(STRONG-SPLIT-CANDIDATE|REVIEW-REQUIRED|PASS) instances", l)
        if m:
            sec = m.group(1); continue
        m = re.match(r"\s+\[(\w+)\] sent=(\S+)", l)
        if m and sec:
            out[(m.group(1), m.group(2))] = sec
    return out


def run(text_dir):
    flat = Path(tempfile.mkdtemp(prefix="r28flat-"))
    vd.flat_copy(Path(text_dir), flat)
    env = dict(os.environ, BOFM_FULL_REPORT="1", BOFM_PUBLISHED_DIR=str(flat), PYTHONIOENCODING="utf-8",
               BOFM_CONLLU_DIR=str(R / "data/parses/v0-cache-conllu"))
    r = subprocess.run([sys.executable, str(VAL)], cwd=R, env=env, capture_output=True, text=True, encoding="utf-8")
    shutil.rmtree(flat, ignore_errors=True)
    return r.stdout


def main():
    planted = "PASS instances (first 5):\n  [x] sent=1\nSTRONG-SPLIT-CANDIDATE instances (first 5):\n  [x] sent=2\n"
    assert buckets(planted) == {("x", "1"): "PASS", ("x", "2"): "STRONG-SPLIT-CANDIDATE"}, "calibration"
    a, b = (buckets(run(Path(p))) for p in sys.argv[1:3])
    moved = sorted((k, a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k))
    print(f"deployed {len(a)} records, candidate {len(b)}; bucket changes {len(moved)}:")
    for (bk, sid), x, y in moved:
        print(f"  {bk} sent={sid}: {x} -> {y}")


if __name__ == "__main__":
    main()
