"""Word integrity: every verse of a layout folder has exactly the source words (data/text-files/v0-bofm-original,
read by the generator's own read_v0, so the four Skousen 1830 restorations in v0-skousen-restorations.json are part
of the source), in order, line breaks and punctuation ignored. A cross-verse merge (v4-editorial/cross-verse-merges.json)
moves words between two verses, so the pair is compared as one (atu-method, 2026-12-03, after the generator was found writing
"But, But, wo, wo," for Jacob 3:3 without its override). A layout may move breaks; it may never add, drop or
change a word. Calibrated before it reports (m23): an injected duplicate word must be caught, and the source
compared with itself must pass.

    python 5-machinery/validators/colometry/validate_text_integrity.py [layout_dir]   (default: v5-published)
Exit 1 on any mismatch; prints "RESULT: violations=N" for run_all.py's gate (baseline 0, so any differing verse
blocks a commit). The calibration runs on every call.
"""
import sys, re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO.parent / "atu-method"))   # bofm_generate imports atu_method; the hook runs bare py -3
V0 = REPO / "data/text-files/v0-bofm-original"
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def source():
    sys.path.insert(0, str(REPO / "5-machinery/scripts"))
    import bofm_generate as g
    out = {}
    for book in g.BOOKFILE:
        for (c, v), text in g.read_v0(book).items():
            out[(norm(book), f"{c}:{v}")] = text
    return out


def merges():
    import json
    m = json.loads((REPO / "data/text-files/v4-editorial/cross-verse-merges.json").read_text(encoding="utf-8"))["merges"]
    return [(norm(x["first_ref"].rsplit(" ", 1)[0]), x["first_ref"].rsplit(" ", 1)[1], x["second_ref"].rsplit(" ", 1)[1]) for x in m]


def layout(path):
    out, ref = {}, None
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            ref = s; out[ref] = []
        elif ref and s:
            out[ref].append(s)
    return out


def check(folder, src):
    bad, n = [], 0
    pairs = {(b, v1): v2 for b, v1, v2 in merges()}
    seconds = {(b, v2) for b, v1, v2 in merges()}
    for f in sorted(Path(folder).glob("*.txt")):
        book = norm(re.sub(r"^\d+-|-2020.*$", "", f.stem))
        L = layout(f)
        for ref, lines in L.items():
            n += 1
            if (book, ref) in seconds:
                continue                            # compared with its pair's first verse
            s = src.get((book, ref))
            if s is None:
                bad.append((f"{book} {ref}", "not in the source")); continue
            a = al(" ".join(lines))
            if (book, ref) in pairs:
                v2 = pairs[(book, ref)]
                a += al(" ".join(L.get(v2, []))); s = s + " " + src.get((book, v2), "")
            b = al(s)
            if a != b:
                k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
                bad.append((f"{book} {ref}", f"layout '…{a[max(0, k - 15):k + 15]}…' vs source '…{b[max(0, k - 15):k + 15]}…'"))
    return n, bad


def calibrate(src):
    import tempfile
    key = next(k for k in src if k[0] == "jacob" and k[1] == "3:3")
    words = src[key].split()
    with tempfile.TemporaryDirectory() as d:
        good = Path(d) / "good"; good.mkdir(); bad = Path(d) / "bad"; bad.mkdir()
        (good / "03-jacob-2020-sb-v5.txt").write_text("3:3\n" + src[key].strip() + "\n", encoding="utf-8")
        (bad / "03-jacob-2020-sb-v5.txt").write_text("3:3\n" + " ".join(words[:1] + words) + "\n", encoding="utf-8")
        assert not check(good, src)[1], "calibration: the source must pass against itself"
        assert check(bad, src)[1], "calibration: an injected duplicate word ('But, But,') must be caught"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    src = source()
    calibrate(src)
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "data/text-files/v5-published"
    n, bad = check(folder, src)
    print(f"{folder}: {n} verses checked, {len(bad)} differ from the source")
    print(f"RESULT: violations={len(bad)}")
    for r, why in bad:
        print(f"  {r}: {why}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
