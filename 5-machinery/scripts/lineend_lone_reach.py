"""SEAM_LINEEND_LONE reach: every verse whose built lines differ between a default build and one with the switch on, in
both bands, with the published (v5) lines beside them and, per break added or removed, whether Stan's published text
breaks there.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/lineend_lone_reach.py <off_dir> <on_dir> <out.md>
        [--skousen DIR --private <skousen_report.md>]

<off_dir> / <on_dir> are seam_sim.py output folders (oral/ and silent/ inside). <out.md> carries no Skousen positions
(third-party arrangement): with --skousen, his break marks per verse go to the --private report only, and <out.md> gets
his COUNTS. "held" = the verse is on 5-machinery/scripts/ud-fold-held.txt (published lines kept until the fold's gate) or
on edition-flags.json's holds.

Calibration (m23): a break both builds share is never reported; a moved word (2 Ne 28:21's yea) is one break removed and
one added.
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"
al = sc.al


def book_of(name):
    return re.sub(r"^\d+-|-2020.*$", "", name).replace("_", "").replace("wordsofmormon", "words-of-mormon")


def where(lines, b):
    """the words either side of the break at alnum offset b"""
    words, acc, out = " ".join(lines).split(), 0, None
    for n, w in enumerate(words):
        if acc == b and al(w):
            return " ".join(words[max(0, n - 3):n]) + " / " + " ".join(words[n:n + 3])
        acc += len(al(w))
    return f"@{b}"


def main():
    a = sys.argv[1:]
    off, on, out = Path(a[0]), Path(a[1]), Path(a[2])
    sk_dir = Path(a[a.index("--skousen") + 1]) if "--skousen" in a else None
    priv = Path(a[a.index("--private") + 1]) if "--private" in a else None
    held = {k.strip() for k in (REPO / "5-machinery/scripts/ud-fold-held.txt").read_text(encoding="utf-8").splitlines()
            if k.strip() and not k.startswith("#")}
    flag_holds = set(json.loads((REPO / "5-machinery/scripts/edition-flags.json").read_text(encoding="utf-8")).get("holds", {}))
    assert sc.breaks(["a b", "c"]) == sc.breaks(["a b", "c"]) and not (sc.breaks(["a b", "c"]) - sc.breaks(["a b", "c"])), \
        "calibration: a shared break is not reported"
    assert (len(sc.breaks(["x y", "z w"]) - sc.breaks(["x", "y z w"])), len(sc.breaks(["x", "y z w"]) - sc.breaks(["x y", "z w"]))) == (1, 1), \
        "calibration: a moved word is one break removed and one added"
    pub_L, prv_L, tot = [], [], {}
    for band in ("oral", "silent"):
        t = tot[band] = {"verses": 0, "held": 0, "removed": 0, "added": 0, "rem_pub": 0, "add_pub": 0,
                         "rem_sk": 0, "add_sk": 0, "sk_n": 0}
        for fo in sorted((off / band).glob("*.txt")):
            fn = on / band / fo.name
            bk = book_of(fo.stem)
            vo, vn = sc.verses(fo), sc.verses(fn)
            fp = next((f for f in V5.glob("*-v5.txt") if f.name == fo.name), None)
            vp = sc.verses(fp) if fp else {}
            fs = sc.skousen_file(fo, sk_dir) if sk_dir else None
            vs = sc.verses(fs) if fs else {}
            for ref, lo in vo.items():
                ln = vn.get(ref, [])
                if ln == lo:
                    continue
                key = f"{bk} {ref}"
                lp = vp.get(ref, [])
                ls = vs.get(ref)
                if ls is not None and al(" ".join(ls)) != al(" ".join(lo)):
                    ls = None
                bo, bn, bp = sc.breaks(lo), sc.breaks(ln), sc.breaks(lp)
                bs = sc.breaks(ls) if ls else None
                rem, add = sorted(bo - bn), sorted(bn - bo)
                h = [x for x, c in (("UD fold", key in held), ("edition-flags", key in flag_holds)) if c]
                t["verses"] += 1; t["held"] += bool(h)
                t["removed"] += len(rem); t["added"] += len(add)
                t["rem_pub"] += sum(b in bp for b in rem); t["add_pub"] += sum(b in bp for b in add)
                if bs is not None:
                    t["sk_n"] += len(rem) + len(add)
                    t["rem_sk"] += sum(b in bs for b in rem); t["add_sk"] += sum(b in bs for b in add)
                head = f"### {band}: {key}" + (f" (held: {', '.join(h)})" if h else "")
                body = [head, "", "- published: " + " / ".join(lp), "- off: " + " / ".join(lo), "- on: " + " / ".join(ln)]
                pbody = list(body)
                for kind, bb, lines in (("removed", rem, lo), ("added", add, ln)):
                    for b in bb:
                        s = f"- break {kind} at '{where(lines, b)}': in the published text {'yes' if b in bp else 'no'}"
                        body.append(s)
                        pbody.append(s + (f", Skousen {'yes' if b in bs else 'no'}" if bs is not None else ", Skousen n/a (words differ)"))
                pub_L += body + [""]; prv_L += pbody + [""]
    summ = []
    for band, t in tot.items():
        summ.append(f"- {band}: {t['verses']} verses changed ({t['held']} held); breaks removed {t['removed']} "
                    f"(in the published text {t['rem_pub']}), added {t['added']} (in the published text {t['add_pub']})"
                    + (f"; Skousen breaks at {t['rem_sk']} of the removed and {t['add_sk']} of the added "
                       f"({t['sk_n']} breaks with his lines)" if sk_dir else ""))
    out.write_text("\n".join(summ) + "\n\n" + "\n".join(pub_L), encoding="utf-8")
    if priv:
        priv.write_text("# SEAM_LINEEND_LONE reach with Skousen's marks (third-party arrangement: never committed)\n\n"
                        + "\n".join(summ) + "\n\n" + "\n".join(prv_L), encoding="utf-8")
    print("\n".join(summ))


if __name__ == "__main__":
    main()
