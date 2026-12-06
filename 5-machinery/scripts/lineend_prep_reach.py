"""SEAM_LINEEND_PREP reach: every verse whose built lines differ between a default build and one with the switch on, in
both bands, with the published (v5) lines beside them, each line's syllables (seam_sim.line_syllables), and per break
added or removed whether Stan's published text breaks there. Held = on 5-machinery/scripts/ud-fold-held.txt (publish
keeps its published lines until the fold's gate) or switch-gate-held.txt.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/lineend_prep_reach.py <off_dir> <on_dir> <out.md>
        [--skousen DIR --private <skousen_report.md>]

Third-party arrangement: <out.md> carries Skousen as COUNTS only; his per-break marks go to the --private report.
Calibration (m23): a break both builds share is never reported; a moved word is one break removed and one added.
"""
import re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
import skousen_column as sc  # noqa: E402
import seam_sim as ss  # noqa: E402

REPO = HERE.parents[1]
V5 = REPO / "data/text-files/v5-published"
al = sc.al


def book_of(name):
    return re.sub(r"^\d+-|-2020.*$", "", name).replace("_", "").replace("wordsofmormon", "words-of-mormon")


def where(lines, b):
    words, acc = " ".join(lines).split(), 0
    for n, w in enumerate(words):
        if acc == b and al(w):
            return " ".join(words[max(0, n - 3):n]) + " / " + " ".join(words[n:n + 3])
        acc += len(al(w))
    return f"@{b}"


def show(tag, lines):
    return [f"- {tag}:"] + [f"    - ({ss.line_syllables(x.split())} syl) {x}" for x in lines]


def main():
    a = sys.argv[1:]
    off, on, out = Path(a[0]), Path(a[1]), Path(a[2])
    sk_dir = Path(a[a.index("--skousen") + 1]) if "--skousen" in a else None
    priv = Path(a[a.index("--private") + 1]) if "--private" in a else None
    held = set()
    for f in ("ud-fold-held.txt", "switch-gate-held.txt"):
        held |= {k.strip() for k in (HERE / f).read_text(encoding="utf-8").splitlines() if k.strip() and not k.startswith("#")}
    assert not (sc.breaks(["a b", "c"]) - sc.breaks(["a b", "c"])), "calibration: a shared break is not reported"
    assert (len(sc.breaks(["x y", "z w"]) - sc.breaks(["x", "y z w"])), len(sc.breaks(["x", "y z w"]) - sc.breaks(["x y", "z w"]))) == (1, 1), \
        "calibration: a moved word is one break removed and one added"
    pub_L, prv_L, summ = [], [], []
    for band in ("oral", "silent"):
        t = dict(verses=0, held=0, removed=0, added=0, rem_pub=0, add_pub=0, rem_sk=0, add_sk=0, sk_n=0)
        for fo in sorted((off / band).glob("*.txt")):
            bk = book_of(fo.stem)
            vo, vn = sc.verses(fo), sc.verses(on / band / fo.name)
            fp = V5 / fo.name
            vp = sc.verses(fp) if fp.exists() else {}
            fs = sc.skousen_file(fo, sk_dir) if sk_dir else None
            vs = sc.verses(fs) if fs else {}
            for ref, lo in vo.items():
                ln = vn.get(ref, [])
                if ln == lo:
                    continue
                assert al(" ".join(lo)) == al(" ".join(ln)), f"words differ at {bk} {ref}"
                key = f"{bk} {ref}"
                lp, ls = vp.get(ref, []), vs.get(ref)
                if ls is not None and al(" ".join(ls)) != al(" ".join(lo)):
                    ls = None
                bo, bn, bp = sc.breaks(lo), sc.breaks(ln), sc.breaks(lp)
                bs = sc.breaks(ls) if ls else None
                rem, add = sorted(bo - bn), sorted(bn - bo)
                t["verses"] += 1; t["held"] += key in held
                t["removed"] += len(rem); t["added"] += len(add)
                t["rem_pub"] += sum(b in bp for b in rem); t["add_pub"] += sum(b in bp for b in add)
                if bs is not None:
                    t["sk_n"] += len(rem) + len(add)
                    t["rem_sk"] += sum(b in bs for b in rem); t["add_sk"] += sum(b in bs for b in add)
                body = [f"### {band}: {key}" + (" (held)" if key in held else ""), ""] \
                    + show("published (v5)", lp) + show("off (default build)", lo) + show("on (SEAM_LINEEND_PREP=1)", ln)
                pbody = list(body)
                for kind, bb, lines in (("removed", rem, lo), ("added", add, ln)):
                    for b in bb:
                        s = f"- break {kind} at '{where(lines, b)}': in the published text {'yes' if b in bp else 'no'}"
                        body.append(s)
                        pbody.append(s + (f", Skousen {'yes' if b in bs else 'no'}" if bs is not None else ", Skousen n/a"))
                pub_L += body + [""]; prv_L += pbody + [""]
        summ.append(f"- {band}: {t['verses']} verses changed ({t['held']} held); breaks removed {t['removed']} "
                    f"(in the published text {t['rem_pub']}), added {t['added']} (in the published text {t['add_pub']})"
                    + (f"; Skousen breaks at {t['rem_sk']} of the removed and {t['add_sk']} of the added "
                       f"({t['sk_n']} breaks with his lines)" if sk_dir else ""))
    out.write_text("\n".join(summ) + "\n\n" + "\n".join(pub_L), encoding="utf-8")
    if priv:
        priv.parent.mkdir(parents=True, exist_ok=True)
        priv.write_text("# SEAM_LINEEND_PREP reach with Skousen's marks (third-party arrangement: never committed)\n\n"
                        + "\n".join(summ) + "\n\n" + "\n".join(prv_L), encoding="utf-8")
    print("\n".join(summ))
    print("\n".join(pub_L))


if __name__ == "__main__":
    main()
