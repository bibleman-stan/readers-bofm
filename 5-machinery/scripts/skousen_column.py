"""Skousen beside every simulation change (atu-nlp-wiki w73, Stan 2026-12-03: "a validation of skousen as
an external check and a failure to have done so"). Skousen is EVIDENCE: it can refute a MUST and never
establishes a rule; agreeing with him is not a pass (Stan's marks govern, m92).

For every verse whose lines differ between <before_dir> and <after_dir>, each break the change adds or
removes is marked TOWARD Skousen (he breaks where we add, or doesn't where we remove) or AWAY. Verses
whose words differ from Skousen's (restorations, spelling) are skipped and counted.

Third-party arrangement: Skousen's break positions never enter git. The full report, with his lines
beside ours, goes to <local_report> (put it in the scratchpad or another ignored place); stdout carries
counts only, which may be committed.

    python 5-machinery/scripts/skousen_column.py <before_dir> <after_dir> <local_report.md> [--skousen DIR] [--exclude-overridden]
"""
import sys, re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKOUSEN = REPO / "data/text-files/v1-skousen-breaks"
al = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def verses(path):
    out, ref = {}, None
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            ref = s; out[ref] = []
        elif ref and s:
            out[ref].append(s)
    return out


def breaks(lines):
    b, acc = set(), 0
    for ln in lines[:-1]:
        acc += len(al(ln)); b.add(acc)
    return b


def skousen_file(ours, sk_dir):
    num = ours.name.split("-")[0]
    hits = sorted(sk_dir.glob(f"{num}-*.txt"))
    return hits[0] if hits else None


def compare(before_dir, after_dir, sk_dir):
    rows, skipped = [], []
    for fb in sorted(Path(before_dir).glob("*.txt")):
        fa, fs = Path(after_dir) / fb.name, skousen_file(fb, sk_dir)
        if not fa.exists() or fs is None:
            continue
        vb, va, vs = verses(fb), verses(fa), verses(fs)
        book = re.sub(r"^\d+-|-2020.*$", "", fb.stem).replace("_", " ")
        for ref, lb in vb.items():
            la = va.get(ref, [])
            if la == lb:
                continue
            ls = vs.get(ref)
            if ls is None or al(" ".join(ls)) != al(" ".join(lb)):
                skipped.append(f"{book} {ref}"); continue
            bb, ba, bs = breaks(lb), breaks(la), breaks(ls)
            added, removed = ba - bb, bb - ba
            toward = sum(p in bs for p in added) + sum(p not in bs for p in removed)
            away = len(added) + len(removed) - toward
            rows.append({"ref": f"{book} {ref}", "before": lb, "after": la, "skousen": ls,
                         "added": len(added), "removed": len(removed), "toward": toward, "away": away})
    return rows, skipped


def calibrate():
    """m23: an added break where Skousen breaks is toward; one where he doesn't is away; a removed break
    he lacks is toward."""
    sk = ["a b c", "d e"]
    b0 = breaks(["a b c d e"])
    assert (breaks(["a b c", "d e"]) - b0) <= breaks(sk), "calibration: an added break Skousen shares is toward"
    assert not ((breaks(["a b", "c d e"]) - b0) <= breaks(sk)), "calibration: an added break Skousen lacks is away"
    assert not ((breaks(["a b", "c d e"]) - breaks(["a b c d e"])) & breaks(sk)), "calibration: removal check"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    calibrate()
    before, after, report = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    sk_dir = Path(sys.argv[sys.argv.index("--skousen") + 1]) if "--skousen" in sys.argv else SKOUSEN
    rows, skipped = compare(before, after, sk_dir)
    if "--exclude-overridden" in sys.argv:       # atu-method: overridden / pinned verses never count toward agreement
        import json
        ov = set(json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8")))
        ov |= set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
        nk = lambda ref: re.sub(r"[^a-z0-9]", "", ref.rsplit(" ", 1)[0].lower()) + " " + ref.rsplit(" ", 1)[1]
        ovn = {nk(k) for k in ov}
        kept = [r for r in rows if nk(r["ref"]) not in ovn]
        print(f"overridden or pinned verses in the diff, left out: {len(rows) - len(kept)}")
        rows = kept
    t = sum(r["toward"] for r in rows); w = sum(r["away"] for r in rows)
    net_t = sum(r["toward"] > r["away"] for r in rows); net_w = sum(r["away"] > r["toward"] for r in rows)
    print(f"changed verses compared with Skousen: {len(rows)} (skipped, words differ: {len(skipped)})")
    print(f"breaks changed: {t + w} - toward Skousen {t}, away {w}")
    print(f"verses net toward {net_t}, net away {net_w}, even {len(rows) - net_t - net_w}")
    with open(report, "w", encoding="utf-8") as f:
        f.write("# LOCAL ONLY - Skousen's lineation (third-party arrangement); never commit this file\n\n")
        for r in rows:
            f.write(f"## {r['ref']} - toward {r['toward']}, away {r['away']}\n\nbefore:\n" +
                    "".join(f"    {x}\n" for x in r["before"]) + "\nafter:\n" +
                    "".join(f"    {x}\n" for x in r["after"]) + "\nSkousen:\n" +
                    "".join(f"    {x}\n" for x in r["skousen"]) + "\n")
        if skipped:
            f.write("## skipped (words differ from Skousen's)\n\n" + ", ".join(skipped) + "\n")
    print(f"local report -> {report}")


if __name__ == "__main__":
    main()
