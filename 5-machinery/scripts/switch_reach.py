"""A switch's reach, verse by verse: two seam_sim builds (switch off / on) diffed per band, every changed verse with its
published lines, the off and on lines, and per added / removed break whether the published text and Skousen break
there, plus whether the verse is held by the UD fold (ud-fold-held.txt: publish keeps its published lines).

Third-party arrangement: Skousen's break positions never enter git. The committed output (--md) carries Skousen as
COUNTS ONLY; the per-break Skousen marks go to <local_report> (put it in the scratchpad or another ignored place).

    python 5-machinery/scripts/switch_reach.py <off_dir> <on_dir> <local_report.md> [--md committed.md] [--skousen DIR]

<off_dir> / <on_dir> are seam_sim output folders (each with oral/ and silent/).
"""
import sys, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PUB = REPO / "data/text-files/v5-published"
HELD = HERE / "ud-fold-held.txt"
KEYS = {"01": "1nephi", "02": "2nephi", "03": "jacob", "04": "enos", "05": "jarom", "06": "omni", "07": "words-of-mormon",
        "08": "mosiah", "09": "alma", "10": "helaman", "11": "3nephi", "12": "4nephi", "13": "mormon", "14": "ether",
        "15": "moroni"}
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


def at(lines, pos):
    """the break at character offset pos (alnum) shown as '... w1 w2 / w3 w4 ...'"""
    words = " ".join(lines).replace("--", "-- ").split()      # a dash joins two words with no space ("us--and")
    acc = 0
    for k, w in enumerate(words):
        if acc == pos:
            return " ".join(words[max(0, k - 3):k]) + " / " + " ".join(words[k:k + 3])
        acc += len(al(w))
    return f"@{pos}"


def compare(off_dir, on_dir, sk_dir):
    held = {ln.strip() for ln in HELD.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}
    rows = []
    for band in ("oral", "silent"):
        for fo in sorted((Path(off_dir) / band).glob("*.txt")):
            num = fo.name.split("-")[0]
            fn, fp = Path(on_dir) / band / fo.name, PUB / fo.name
            sk = sorted(sk_dir.glob(f"{num}-*.txt")) if sk_dir else []
            vo, vn, vp = verses(fo), verses(fn), verses(fp)
            vs = verses(sk[0]) if sk else {}
            key = KEYS[num]
            for ref, lo in vo.items():
                ln_ = vn.get(ref, [])
                if ln_ == lo:
                    continue
                lp = vp.get(ref, [])
                assert al(" ".join(lo)) == al(" ".join(ln_)) == al(" ".join(lp)), f"words differ at {key} {ref}"
                ls = vs.get(ref)
                sk_ok = ls is not None and al(" ".join(ls)) == al(" ".join(lo))
                bo, bn, bp = breaks(lo), breaks(ln_), breaks(lp)
                bs = breaks(ls) if sk_ok else set()
                marks = []
                for kind, ps in (("added", sorted(bn - bo)), ("removed", sorted(bo - bn))):
                    for p in ps:
                        marks.append({"kind": kind, "at": at(lo, p), "pub": p in bp, "sk": (p in bs) if sk_ok else None})
                rows.append({"band": band, "ref": f"{key} {ref}", "held": f"{key} {ref}" in held, "pub": lp, "off": lo,
                             "on": ln_, "marks": marks, "sk_ok": sk_ok})
    return rows


def counts(rows, band):
    r = [x for x in rows if x["band"] == band]
    m = [k for x in r for k in x["marks"]]
    add, rem = [k for k in m if k["kind"] == "added"], [k for k in m if k["kind"] == "removed"]
    c = {"verses": len(r), "held": sum(x["held"] for x in r), "added": len(add), "removed": len(rem),
         "added_in_pub": sum(k["pub"] for k in add), "removed_in_pub": sum(k["pub"] for k in rem),
         "sk_skipped_verses": sum(not x["sk_ok"] for x in r),
         # toward Skousen: an added break he has, a removed break he lacks
         "sk_toward": sum(k["sk"] is True for k in add) + sum(k["sk"] is False for k in rem),
         "sk_away": sum(k["sk"] is False for k in add) + sum(k["sk"] is True for k in rem)}
    # toward the published text: an added break it has, a removed break it lacks
    c["pub_toward"] = c["added_in_pub"] + (c["removed"] - c["removed_in_pub"])
    c["pub_away"] = (c["added"] - c["added_in_pub"]) + c["removed_in_pub"]
    return c


def calibrate():
    """m23: breaks and at() agree on a toy verse; an added break the published text shares counts toward it."""
    lo, ln_ = ["a bb c", "d"], ["a bb", "c", "d"]
    assert breaks(ln_) - breaks(lo) == {3} and at(lo, 3) == "a bb / c d", "calibration: break offsets"
    rows = [{"band": "oral", "held": False, "sk_ok": True, "marks": [{"kind": "added", "pub": True, "sk": False}]}]
    c = counts(rows, "oral")
    assert (c["pub_toward"], c["pub_away"], c["sk_toward"], c["sk_away"]) == (1, 0, 0, 1), f"calibration: counts {c}"


def main():
    calibrate()
    a = sys.argv[1:]
    if len(a) < 3:
        print(__doc__); sys.exit(2)
    off_dir, on_dir, local = a[:3]
    sk_dir = Path(a[a.index("--skousen") + 1]) if "--skousen" in a else REPO / "data/text-files/v1-skousen-breaks"
    sk_dir = sk_dir if sk_dir.exists() else None
    rows = compare(off_dir, on_dir, sk_dir)
    yn = lambda b: "-" if b is None else ("yes" if b else "no")
    # local report: Skousen marks per break (never committed)
    L = []
    for x in rows:
        L += [f"### {x['band']} {x['ref']}" + (" (UD-fold held)" if x["held"] else ""), "", "published:"]
        L += [f"    {s}" for s in x["pub"]] + ["off:"] + [f"    {s}" for s in x["off"]] + ["on:"] + [f"    {s}" for s in x["on"]]
        L += [f"- {k['kind']} `{k['at']}` - published {yn(k['pub'])}, Skousen {yn(k['sk'])}" for k in x["marks"]] + [""]
    Path(local).write_text("\n".join(L) + "\n", encoding="utf-8")
    # committed: no Skousen per break
    M = []
    for band in ("oral", "silent"):
        c = counts(rows, band)
        print(band, c)
        M += [f"## {band}: {c['verses']} verses changed ({c['held']} of them UD-fold held)", "",
              f"Breaks added {c['added']} ({c['added_in_pub']} where the published text breaks), removed {c['removed']} "
              f"({c['removed_in_pub']} where the published text breaks): toward the published text {c['pub_toward']}, "
              f"away {c['pub_away']}. Skousen (counts only): toward {c['sk_toward']}, away {c['sk_away']}"
              f"{', ' + str(c['sk_skipped_verses']) + ' verses not compared (words differ)' if c['sk_skipped_verses'] else ''}.", ""]
        for x in [r for r in rows if r["band"] == band]:
            M += [f"### {x['ref']}" + (" - UD-fold held (publish keeps its published lines)" if x["held"] else ""), ""]
            M += ["| published | switch off | switch on |", "|---|---|---|"]
            n = max(len(x["pub"]), len(x["off"]), len(x["on"]))
            cell = lambda l, k: l[k].replace("|", "\\|") if k < len(l) else ""
            M += [f"| {cell(x['pub'], k)} | {cell(x['off'], k)} | {cell(x['on'], k)} |" for k in range(n)]
            M += [""] + [f"- {k['kind']}: `{k['at']}` - in the published text: {yn(k['pub'])}" for k in x["marks"]] + [""]
    if "--md" in a:
        Path(a[a.index("--md") + 1]).write_text("\n".join(M) + "\n", encoding="utf-8")
    print(f"local report (Skousen per break, never commit): {local}")


if __name__ == "__main__":
    main()
