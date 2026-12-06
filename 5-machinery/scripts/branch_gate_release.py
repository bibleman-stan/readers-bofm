"""Release a merged fix branch's gated verses (atu-method's chained release, 2026-12-06): with the branch's code on main, a verse
takes its new lines only if it is in that branch's `release` list AND its lines at HEAD equal the branch's gated build; every
other verse whose lines changed (HEAD build vs the pre-merge build) is UNIONED into switch-gate-held.txt (never an overwrite).

    python 5-machinery/scripts/branch_gate_release.py <pre-merge build> <HEAD build> <release_branches.json> <branch>=<gated build> [...]

Prints the released list (for publish verification) and any mismatch (held). Calibration (m23): a planted change to a
released verse's HEAD lines moves it to held; the held list never loses an earlier entry.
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
    pre, head = verses(sys.argv[1]), verses(sys.argv[2])
    rel = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
    gated = {}
    for arg in sys.argv[4:]:
        br, d = arg.split("=", 1)
        gated[br] = verses(d)

    def decide(h):
        changed = {v for v in h if h[v] != pre.get(v)}
        released, mism = [], []
        for br, g in gated.items():
            for v in rel[br]["release"]:
                if v in changed:
                    (released if h[v] == g.get(v) else mism).append(v)
        return changed, sorted(set(released)), sorted(set(mism))
    changed, released, mism = decide(head)
    if released:
        probe = dict(head); probe[released[0]] = list(head[released[0]]) + ["planted"]
        if released[0] in decide(probe)[1]:
            print("CALIBRATION FAILED - a planted mismatch stays released"); sys.exit(2)
    prev = {l.strip() for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")} if OUT.exists() else set()
    held = sorted((prev - set(released)) | (changed - set(released)))
    if (prev - set(released)) - set(held):
        print("CALIBRATION FAILED - earlier holds lost"); sys.exit(2)
    OUT.write_text("# switch gate: changed by the shipped switches, not released - held at published lines\n"
                   + "\n".join(held) + "\n", encoding="utf-8")
    print(f"changed {len(changed)} | released {len(released)} | mismatched (held) {mism} | held list {len(prev)} -> {len(held)}")
    print("released:", " | ".join(released))


if __name__ == "__main__":
    main()
