"""Show the published lines behind a validator's violations that a set-diff marked NEW (or CLEARED).

    py -3 5-machinery/scripts/published_defect_lines.py <setdiff.json> <validator file name> [--side new|cleared]
        [--sample N] [--conllu-dir DIR]

violation_diff.py identifies a violation by its bucket (section header) + its record with line numbers removed
(they shift between texts).
This re-runs the validator on the published text with the given parse (default: the validators' default),
maps every printed record to that same identity (violation_diff.records, same anchors), and for the ones in
the set-diff's list prints verse and the published line(s) the record names. --sample N takes every k-th
record (an even spread, not the first N). Calibration: each requested record must be found in the re-run
(reported as found / requested); a record whose line numbers cannot be read is printed with its verse only.
"""
import argparse, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import violation_diff as vd  # noqa: E402

NUM_RE = re.compile(r"(?:\blines?\s*[=:]?\s*|\bL|\.txt:|->\s*)(\d+)(?:\s*[-–]\s*(\d+))?")
FILE_RE = re.compile(r"\b([\w.-]+?)\.txt:\d+")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("setdiff")
    ap.add_argument("validator")
    ap.add_argument("--side", default="new")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--conllu-dir", default=str(vd.REPO / "data" / "parses" / "v0-cache-conllu"))
    a = ap.parse_args()
    want = json.loads(Path(a.setdiff).read_text(encoding="utf-8"))["detail"][a.validator][a.side]
    if a.sample and len(want) > a.sample:
        step = len(want) / a.sample
        want = [want[int(i * step)] for i in range(a.sample)]
    need = Counter(want)
    path = next(p for sub in ("syntax", "colometry") for p in (vd.VAL / sub).glob(a.validator))
    src = path.read_text(encoding="utf-8", errors="replace")
    jsonl = "--jsonl" in src and "--verbose" not in src
    extra = ["--verbose"] if "--verbose" in src else (["--jsonl"] if jsonl else [])
    env = dict(os.environ, PYTHONIOENCODING="utf-8", BOFM_FULL_REPORT="1", BOFM_CONLLU_DIR=a.conllu_dir)
    out = subprocess.run([sys.executable, str(path)] + extra, cwd=vd.REPO, env=env, capture_output=True,
                         text=True, encoding="utf-8", errors="replace").stdout
    anc = vd.Anchor(vd.DEPLOYED)
    sanc = vd.SentAnchor(vd.DEPLOYED, a.conllu_dir, anc)
    found = 0
    # the whole output at once: a record's identity carries the section header it prints under (its bucket)
    for ident, _t, _b, ln in vd.record_lines(out, jsonl, anc, sanc):
        ids = [ident]
        if need[ids[0]] <= 0:
            continue
        need[ids[0]] -= 1
        found += 1
        tag = vd.BOOK_TAG_RE.match(ln.strip())
        fm = FILE_RE.search(ln)
        book = tag.group(1) if tag else (vd.book_id(fm.group(1) + ".txt") if fm else None)
        nums = []
        if jsonl and ln.strip().startswith("{"):
            d = json.loads(ln)
            nums = [int(v) for k, v in d.items() if "line" in k.lower() and str(v).isdigit()]
            book = book or d.get("book")
        else:
            for m in NUM_RE.finditer(ln):
                lo = int(m.group(1)); hi = int(m.group(2)) if m.group(2) else lo
                nums += [lo] if hi - lo > 3 else list(range(lo, hi + 1))
        print(f"- {ids[0][:160]}")
        L = anc.lines.get(book, [])
        for n in sorted(set(nums)):
            if 1 <= n <= len(L):
                print(f"    {anc.at(book, n)} | L{n}: {L[n - 1].strip()[:150]}")
    print(f"\n(found {found} of {len(want)} requested records in the re-run)")


if __name__ == "__main__":
    main()
