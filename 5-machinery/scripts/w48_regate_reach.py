"""SEAM_W48_CLAUSE re-gate reach (atu-method's two-lens gate on W48_CLAUSE_REACH, 2026-12-05): off run vs on run, one band
or both, every changed verse with the published (v5) lines, the off and on lines, and per added / removed break whether
the published edition and Skousen break there, and whether the verse is held by the UD fold (ud-fold-held.txt).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/w48_regate_reach.py <off_dir> <on_dir> \
        <lines_out.txt> [--skousen DIR] [--private <skousen_beside.md>]

    ... w48_regate_reach.py --named <off_dir> <before_dir> <after_dir> "book c:v;book c:v"
        (the gate's named verses: published / default / before / after, both bands)

<off_dir> / <on_dir> are seam_sim.py output folders (oral/ and silent/). <lines_out.txt> carries OUR lines only (it may be
committed); Skousen's lines go only to --private (Stan's private folder, never git). stdout carries counts only.
Calibration (m23): a verse identical in both runs yields no row; a break the on run adds where v5 has one is 'published'.
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import skousen_column as sc

REPO = HERE.parents[1]
V5 = REPO / "data/text-files/v5-published"
HELD = {ln.strip() for ln in (HERE / "ud-fold-held.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")}


def book_key(stem):
    return re.sub(r"^\d+-|-2020.*$", "", stem).replace("_", "").replace("wordsofmormon", "words-of-mormon")


def words_at(lines, pos):
    """'last word / next word' around the break at letter offset pos."""
    j = " ".join(lines)
    acc, out = 0, []
    for w in j.split():
        out.append((acc, w)); acc += len(sc.al(w))
    for n, (a, w) in enumerate(out):
        if a == pos and n:
            return f"{out[n - 1][1]} / {w}"
    return f"@{pos}"


def compare(off, on, band, sk_dir):
    rows = []
    for f in sorted((off / band).glob("*.txt")):
        A, B = sc.verses(f), sc.verses(on / band / f.name)
        P = sc.verses(V5 / f.name) if (V5 / f.name).exists() else {}
        fs = sc.skousen_file(f, sk_dir) if sk_dir and sk_dir.exists() else None
        S = sc.verses(fs) if fs else {}
        bk = book_key(f.stem)
        for cv, la in A.items():
            lb = B.get(cv, [])
            if la == lb:
                continue
            ls = S.get(cv)
            sk_ok = ls is not None and sc.al(" ".join(ls)) == sc.al(" ".join(la))
            bp, bs = sc.breaks(P.get(cv, [])), (sc.breaks(ls) if sk_ok else None)
            ba, bb = sc.breaks(la), sc.breaks(lb)
            brk = [("+", p) for p in sorted(bb - ba)] + [("-", p) for p in sorted(ba - bb)]
            rows.append({"ref": f"{bk} {cv}", "pub": P.get(cv, []), "off": la, "on": lb, "sk": ls if sk_ok else None,
                         "held": f"{bk} {cv}" in HELD,
                         "breaks": [(sg, words_at(lb if sg == "+" else la, p), p in bp, (p in bs) if bs is not None else None)
                                    for sg, p in brk]})
    return rows


def calibrate():
    a = ["a b c d e"]
    assert sc.breaks(["a b c", "d e"]) - sc.breaks(a) == {3}, "calibration: an added break is found"
    assert not (sc.breaks(a) ^ sc.breaks(list(a))), "calibration: identical lines give no break"
    assert words_at(["a b c", "d e"], 3) == "c / d", "calibration: the break's words"


FILE_OF = {}


def lines_of(run_dir, band, ref):
    """A verse's lines in a run folder (band subfolder) or, with band None, in the published edition."""
    bk, cv = ref.rsplit(" ", 1)
    d = V5 if band is None else Path(run_dir) / band
    key = (str(d), bk)
    if key not in FILE_OF:
        FILE_OF[key] = next((f for f in sorted(d.glob("*.txt")) if book_key(f.stem) == bk), None)
    f = FILE_OF[key]
    return sc.verses(f).get(cv, []) if f else []


def named(off, before, on, refs):
    """--named: each verse the gate named, published / default / before (the switch alone) / after (the set), both bands."""
    for ref in refs:
        held = " [ud-fold-held]" if ref in HELD else ""
        print(f"== {ref}{held}")
        print(f"  published      : {' / '.join(lines_of(None, None, ref))}")
        for band in ("oral", "silent"):
            o, b, n = lines_of(off, band, ref), lines_of(before, band, ref), lines_of(on, band, ref)
            print(f"  {band:<6} default: {' / '.join(o)}")
            print(f"  {band:<6} before : {' / '.join(b)}" + ("   (= default)" if b == o else ""))
            print(f"  {band:<6} after  : {' / '.join(n)}" + ("   (= default)" if n == o else "") + ("   (= before)" if n == b else ""))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    calibrate()
    a = sys.argv[1:]
    if a and a[0] == "--named":
        # w48_regate_reach.py --named <off_dir> <before_dir> <after_dir> "book c:v;book c:v"
        named(Path(a[1]), Path(a[2]), Path(a[3]), [r.strip() for r in a[4].split(";") if r.strip()])
        return
    off, on, out = Path(a[0]), Path(a[1]), Path(a[2])
    sk = Path(a[a.index("--skousen") + 1]) if "--skousen" in a else sc.SKOUSEN
    priv = Path(a[a.index("--private") + 1]) if "--private" in a else None
    yn = lambda x: "-" if x is None else ("yes" if x else "no")
    txt, ptxt = ["# SEAM_W48_CLAUSE re-gate reach lines (our lines only; Skousen's are in Stan's private folder)", ""], []
    for band in ("oral", "silent"):
        rows = compare(off, on, band, sk)
        add = sum(1 for r in rows for b in r["breaks"] if b[0] == "+")
        rem = sum(1 for r in rows for b in r["breaks"] if b[0] == "-")
        tow = sum(1 for r in rows for b in r["breaks"] if b[3] is not None and ((b[0] == "+") == b[3]))
        awy = sum(1 for r in rows for b in r["breaks"] if b[3] is not None and ((b[0] == "+") != b[3]))
        pub_tow = sum(1 for r in rows for b in r["breaks"] if (b[0] == "+") == b[2])
        print(f"{band}: {len(rows)} verses, +{add} / -{rem} breaks; Skousen toward {tow} / away {awy}; "
              f"published toward {pub_tow} / away {add + rem - pub_tow}; UD-fold-held {sum(r['held'] for r in rows)}")
        txt += [f"## {band}", ""]
        ptxt += [f"## {band}", ""]
        for r in rows:
            head = f"== {r['ref']}" + ("  [ud-fold-held]" if r["held"] else "")
            body = [f"  published: {' / '.join(r['pub'])}", f"  off      : {' / '.join(r['off'])}", f"  on       : {' / '.join(r['on'])}"]
            bl = [f"    {sg} {w}  (published {yn(p)})" for sg, w, p, s in r["breaks"]]
            txt += [head] + body + bl
            ptxt += [head] + body + [f"  skousen  : {' / '.join(r['sk']) if r['sk'] else '(words differ)'}"] + \
                [f"    {sg} {w}  (published {yn(p)}, Skousen {yn(s)})" for sg, w, p, s in r["breaks"]]
        txt.append(""); ptxt.append("")
    out.write_text("\n".join(txt) + "\n", encoding="utf-8")
    if priv:
        priv.write_text("# SEAM_W48_CLAUSE re-gate reach with Skousen's lines (PRIVATE: third-party arrangement)\n\n"
                        + "\n".join(ptxt) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
