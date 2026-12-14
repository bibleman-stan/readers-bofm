"""Freeze published lines for calibrations that test a detector AT a published break which the detector's own ship removes
(a check that fails because its fix went live is no check): SEAM_LINEEND_LONE's 14 must-finds read their pre-ship v5 lines
from calibration-published-lines.json, frozen from a named commit.

    python 5-machinery/scripts/calib_freeze_published.py <commit> "1nephi 15:14" ["2nephi 7:4" ...]

Never overwrites a frozen verse. Calibration (m23): every frozen verse must have >= 2 lines and its words must equal the
current v5 verse's words (the text is fixed; only the breaks may differ); else nothing is written, exit 2.
"""
import re, sys, json, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "calibration-published-lines.json"
V5 = REPO / "data/text-files/v5-pregold"   # never gold (publication (b))
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def verses(text):
    out, cur = {}, None
    for x in text.splitlines():
        s = x.strip()
        if re.fullmatch(r"\d+:\d+", s):
            cur = s; out[cur] = []
        elif cur and s:
            out[cur].append(s)
    return out


def main():
    commit, keys = sys.argv[1], sys.argv[2:]
    import bofm_generate as g
    doc = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {
        "about": "published (v5) lines frozen before a detector's own ship removed the break it is calibrated on; written by "
                 "calib_freeze_published.py, read by seam_sim.calibrate_new", "verses": {}}
    new = {}
    for k in keys:
        if k in doc["verses"]:
            print("kept (already frozen):", k); continue
        bk, cv = k.split()
        name = g._published_target(bk).name
        from edition_paths import pregold_at   # pre-gold at the commit (before it existed, v5 had no gold)
        old = subprocess.run(["git", "show", f"{commit}:{pregold_at(commit)}/{name}"], cwd=REPO, capture_output=True,
                             text=True, encoding="utf-8", check=True).stdout
        lines = verses(old).get(cv)
        now = verses((V5 / name).read_text(encoding="utf-8")).get(cv)
        if not lines or len(lines) < 2 or not now or al(" ".join(lines)) != al(" ".join(now)):
            print(f"CALIBRATION FAILED - {k}: frozen lines missing or words differ from v5"); sys.exit(2)
        new[k] = {"commit": commit, "lines": lines}
    doc["verses"].update(new)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"froze {len(new)} from {commit} -> {OUT.name}")


if __name__ == "__main__":
    main()
