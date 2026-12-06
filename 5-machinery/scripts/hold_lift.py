"""HOLD_LIFT_QUEUE (atu-method, m147 train): after a fix ships, re-judge the held verses whose cause it fixed, against main.
For each named verse on switch-gate-held.txt: compare the current default build's read-aloud lines with v5.
  - equal -> the hold can lift with no line change (listed; --apply removes them from switch-gate-held.txt)
  - differ -> a gate packet entry (v5 vs build, whole verse, syllables) for atu-method's two lenses
Never lifts a differing verse. ud-fold-held / review / pins are reported, not touched.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/hold_lift.py <build dir> <packet.md> "<verse>" ... [--apply]

Calibration (m23): a planted one-word difference in a build line must land the verse in the packet, not the lift list.
"""
import re, sys, json
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "5-machinery/scripts"))
sys.stdout.reconfigure(encoding="utf-8")
HELD = R / "5-machinery/scripts/switch-gate-held.txt"


def verses_dir(d, keyer):
    out = {}
    for f in sorted(Path(d).glob("*-v5.txt")):
        bk = keyer(f)
        cur = None
        for l in f.read_text(encoding="utf-8").splitlines():
            m = re.fullmatch(r"(\d+):(\d+)", l.strip())
            if m:
                cur = f"{bk} {m.group(1)}:{m.group(2)}"; out[cur] = []; continue
            if cur and l.strip():
                out[cur].append(l)
    return out


def key_of(f):
    return re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "").replace("wordsofmormon", "words-of-mormon")


def classify(build, v5, names):
    lift, gate = [], []
    for v in names:
        b, p = build.get(v), v5.get(v)
        (lift if b is not None and b == p else gate).append(v)
    return lift, gate


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    bdir, packet, names = Path(args[0]), Path(args[1]), args[2:]
    build = verses_dir(bdir / "oral", key_of)
    v5 = verses_dir(R / "data/text-files/v5-published", key_of)
    # calibration
    if names:
        probe = dict(build); probe[names[0]] = (build.get(names[0]) or []) + ["planted"]
        assert names[0] in classify(probe, v5, names[:1])[1]
    import seam_sim as ss  # noqa: E402  (syllable counter)
    syl = lambda l: ss.line_syllables(l.split())   # it takes the line's WORDS; a bare string counted letters (2026-12-06)
    assert syl("He is despised and rejected of men;") == 10, "calibration: hold_lift's syllable count (Mosiah 14:3, 10)"
    lift, gate = classify(build, v5, names)
    held = {l.strip() for l in HELD.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    fold = R / "5-machinery/scripts/ud-fold-held.txt"
    fold_set = {l.strip() for l in fold.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    pins = set(json.loads((R / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    out = ["# Hold-lift packet (PRIVATE)", ""]
    for v in gate:
        note = [n for n, s in (("ud-fold-held", fold_set), ("pinned", pins)) if v in s]
        out += [f"### oral {v}" + (f"  [{', '.join(note)}]" if note else ""), "", "v5 (published):"]
        out += [f"    {l}" for l in v5.get(v, [])]
        out += ["on-build:"] + [f"    {l}" for l in build.get(v, [])]          # packet_release_check's format: bare lines
        out += ["syllables (v5 | build): " + " ".join(str(syl(l)) for l in v5.get(v, [])) + " | "
                + " ".join(str(syl(l)) for l in build.get(v, [])), ""]
    packet.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"lift (build == v5): {lift}")
    print(f"to gate (build differs): {gate}  -> {packet}")
    print(f"not on switch-gate-held: {sorted(set(names) - held)}")
    if "--apply" in sys.argv and lift:
        lines = HELD.read_text(encoding="utf-8").splitlines()
        HELD.write_text("\n".join(l for l in lines if l.strip() not in set(lift)) + "\n", encoding="utf-8")
        print(f"removed from switch-gate-held: {lift}")


if __name__ == "__main__":
    main()
