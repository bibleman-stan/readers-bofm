"""The hold list for a shipped switch set (atu-method's release rule, 2026-12-06): with the switches on, a verse takes its new
lines only if it is in the gate's release list AND its lines at HEAD equal the lines the gate judged; every other verse the
switches change is held at its published lines (publish_edition reads 5-machinery/scripts/switch-gate-held.txt).

    python 5-machinery/scripts/switch_gate_hold.py <default build> <switches-on build> <gated build> <release.json>

Reads the oral band of each build (seam_sim output dirs). Writes switch-gate-held.txt (changed by the switches, not released)
and prints the released list (changed, in `release`, HEAD-on lines == gated lines). Calibration (m23): a build against itself
changes nothing; a verse in `release` whose on-lines differ from the gated lines is held, not released (checked on the data
when one exists, else reported).
"""
import re, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc

OUT = Path(__file__).resolve().parent / "switch-gate-held.txt"


def verses(d):
    out = {}
    for f in sorted((Path(d) / "oral").glob("*.txt")):
        bk = re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "").replace("wordsofmormon", "words-of-mormon")
        for cv, ls in sc.verses(f).items():
            out[f"{bk} {cv}"] = ls
    return out


def main():
    dflt, on, gated = (verses(x) for x in sys.argv[1:4])
    rel = set(json.loads(Path(sys.argv[4]).read_text(encoding="utf-8"))["release"])
    def split(on_):
        ch = {v for v in on_ if on_[v] != dflt.get(v)}
        return ch, sorted(v for v in ch if v in rel and on_[v] == gated.get(v))
    changed, released = split(on)
    # calibration: a planted change to a released verse's lines moves it from released to held
    if released:
        probe = dict(on); probe[released[0]] = list(on[released[0]]) + ["planted"]
        if released[0] in split(probe)[1]:
            print("CALIBRATION FAILED - a released verse whose lines differ from the gate stays released"); sys.exit(2)
    mism = sorted(v for v in changed if v in rel and on[v] != gated.get(v))
    held = sorted(changed - set(released))
    OUT.write_text("# switch gate: changed by the shipped switches, not released - held at published lines\n"
                   + "\n".join(held) + "\n", encoding="utf-8")
    print(f"changed {len(changed)} | released {len(released)} | held {len(held)} | in release but lines differ from the gate: {mism}")
    print("released:", " | ".join(released))


if __name__ == "__main__":
    main()
