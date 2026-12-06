"""The frame batch's reach (SEAM_FRAME_JOIN, SEAM_SYLLABLE_BOUND; atu-method ledger W98_FRAME_JOIN_NOT_BUILT +
W101_FRONTED_FRAMES_JOIN): two seam_sim builds (off = the default build, on = the switches on) diffed per band with
switch_reach.compare, and every REMOVED break typed - is it a frame seam (seam_sim.frame_join_site on the off layout), and
of which frame type; every other changed break is a side effect, counted apart. Per verse: what publish would do with it
(pinned, UD-fold held, switch-gate held, an edition-flags hold, or engine review on the on build).

Third-party rule: Skousen's per-break marks go only to <local.md> (bom-reader-private); the committed --md carries counts.

    python 5-machinery/scripts/frame_batch_reach.py <off_dir> <on_dir> <local.md> --md <committed.md> [--title T]

Calibration (m23): the typing is checked on 1 Ne 7:15's two conditionals (a frame seam) and on 1 Ne 7:12's trailing
"if it so be" (no frame seam: a trailing clause is unchanged, w57)."""
import sys, io, re, json, contextlib
from pathlib import Path
from collections import Counter, defaultdict
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding="utf-8")
import switch_reach as sr
import seam_sim as ss, seam_probe as sp, bofm_generate as g

REPO = HERE.parents[1]
ss.FRAME_JOIN = True
_cache = {}


def parse(bk):
    if bk not in _cache:
        with contextlib.redirect_stderr(io.StringIO()):
            p = g.parse_book(bk)
        ss.apply_a61(bk, p)
        _cache[bk] = p
    return _cache[bk]


def frame_at(bk, ref, lines, pos):
    """The frame type at the break at alnum offset pos of the layout `lines`, or None (not a frame seam)."""
    cv = tuple(int(x) for x in ref.split(":"))
    sents = parse(bk).get(cv, [])
    ss.CURRENT_VERSE = f"{bk} {ref}"
    v = ss.Verse([" ".join(lines)], sents)
    for s in sents:
        tok = next((x for x in s if id(x) in v.off and v.off[id(x)] == pos and x.upos != "PUNCT"), None)
        if tok is not None and any(id(x) in v.off and v.off[id(x)] < pos for x in s):
            by, kids, span = sp._tree(s)
            hit = ss.frame_join_site(int(tok.id), by, kids, span)
            return hit[1] if hit else None
    return None


def base_kind(k):
    k = re.sub(r" \(inside the frame\)$", "", k)
    return k


def holds():
    pins = json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"]
    rd = lambda f: {x.strip() for x in (HERE / f).read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")}
    ef = json.loads((HERE / "edition-flags.json").read_text(encoding="utf-8")).get("holds", {})
    return set(pins), rd("ud-fold-held.txt"), rd("switch-gate-held.txt"), set(ef)


def calibrate():
    bk = "1nephi"
    L15 = ["Now behold, I say unto you that if ye will return unto Jerusalem", "ye shall also perish with them.",
           "And now, if ye have choice, go up to the land,", "and remember the words which I speak unto you, that if ye go",
           "ye will also perish;", "for thus the Spirit of the Lord constraineth me that I should speak."]
    pos = lambda L, k: sum(len(ss.al(x)) for x in L[:k])
    assert frame_at(bk, "7:15", L15, pos(L15, 1)) == "conditional", "calibration: 1 Ne 7:15 'Jerusalem / ye shall' is a frame seam"
    assert frame_at(bk, "7:15", L15, pos(L15, 4)) == "conditional", "calibration: 1 Ne 7:15 'go / ye will' is a frame seam"
    L12 = ["Yea, and how is it that ye have forgotten that the Lord is able to do all things according to his will,",
           "for the children of men,", "if it so be that they exercise faith in him?", "Wherefore, let us be faithful to him."]
    assert frame_at(bk, "7:12", L12, pos(L12, 2)) is None, "calibration: 1 Ne 7:12's trailing 'if it so be' is no frame seam"


def main():
    a = sys.argv[1:]
    off_dir, on_dir, local = a[:3]
    title = a[a.index("--title") + 1] if "--title" in a else "frame batch"
    calibrate()
    sk_dir = REPO / "data/text-files/v1-skousen-breaks"
    rows = sr.compare(off_dir, on_dir, sk_dir if sk_dir.exists() else None)
    pins, ud, sg, ef = holds()
    rv = Path(on_dir) / "review-held.txt"
    review_on = {x.strip() for x in rv.read_text(encoding="utf-8").splitlines() if x.strip()} if rv.exists() else set()
    rv0 = Path(off_dir) / "review-held.txt"
    review_off = {x.strip() for x in rv0.read_text(encoding="utf-8").splitlines() if x.strip()} if rv0.exists() else set()
    yn = lambda b: "-" if b is None else ("yes" if b else "no")
    L, M = [], [f"# Reach: {title}", ""]
    for band in ("oral", "silent"):
        rs = [x for x in rows if x["band"] == band]
        by_kind = defaultdict(Counter)
        side = Counter()
        for x in rs:
            bk, ref = x["ref"].split(" ")
            x["kinds"] = []
            bo = sr.breaks(x["off"])
            for m in x["marks"]:
                m["frame"] = None
                if m["kind"] == "removed":
                    p_ = next(p for p in sorted(bo) if sr.at(x["off"], p) == m["at"])
                    m["frame"] = frame_at(bk, ref, x["off"], p_)
            st = []
            if x["ref"] in pins: st.append("pinned")
            if x["ref"] in ud: st.append("UD-fold held")
            if x["ref"] in sg: st.append("switch-gate held")
            if x["ref"] in ef: st.append("edition-flags hold")
            if band == "oral" and x["ref"] in review_on:
                st.append("engine review (on)" + (", also off" if x["ref"] in review_off else ", new"))
            x["status"] = st
            ks = sorted({base_kind(m["frame"]) for m in x["marks"] if m.get("frame")})
            x["kinds"] = ks
            for m in x["marks"]:
                if m.get("frame"):
                    c = by_kind[base_kind(m["frame"])]
                    c["removed"] += 1; c["removed_pub"] += m["pub"]
                    c["sk_break"] += m["sk"] is True; c["sk_joined"] += m["sk"] is False
                    c["inside"] += m["frame"].endswith("(inside the frame)")
                else:
                    side[m["kind"]] += 1; side[m["kind"] + "_pub"] += m["pub"]
            for k in ks:
                by_kind[k]["verses"] += 1
                by_kind[k]["publish_keeps_v5"] += bool(st)
        c = sr.counts(rows, band)
        M += [f"## {band}: {c['verses']} verses change", "",
              f"Breaks removed {c['removed']} ({c['removed_in_pub']} published), added {c['added']} ({c['added_in_pub']} published). "
              f"Skousen (counts only): toward {c['sk_toward']}, away {c['sk_away']}.", "",
              "| frame type | verses | frame breaks removed | of them published | inside the frame | Skousen breaks there | Skousen joins there | verses publish keeps at v5 (pin / hold / review) |",
              "|---|---|---|---|---|---|---|---|"]
        for k in sorted(by_kind, key=lambda k: -by_kind[k]["removed"]):
            d = by_kind[k]
            M.append(f"| {k} | {d['verses']} | {d['removed']} | {d['removed_pub']} | {d['inside']} | {d['sk_break']} | {d['sk_joined']} | {d['publish_keeps_v5']} |")
        M += ["", f"Side effects (breaks that are not frame seams): removed {side['removed']} ({side['removed_pub']} published), "
                  f"added {side['added']} ({side['added_pub']} published).", ""]
        M += ["| verse | frame types | publish | published (v5) | on |", "|---|---|---|---|---|"]
        for x in rs:
            cell = lambda ls: " / ".join(ls).replace("|", "\\|")
            M.append(f"| {x['ref']} | {', '.join(x['kinds']) or 'side effect only'} | {'; '.join(x['status']) or 'new lines'} | "
                     f"{cell(x['pub'])} | {cell(x['on'])} |")
            L += [f"### {band} {x['ref']} [{', '.join(x['kinds'])}] {'; '.join(x['status'])}", "published:"]
            L += [f"    {s}" for s in x["pub"]] + ["off:"] + [f"    {s}" for s in x["off"]] + ["on:"] + [f"    {s}" for s in x["on"]]
            L += [f"- {m['kind']} `{m['at']}` - frame {m.get('frame') or '-'}; published {yn(m['pub'])}; Skousen {yn(m['sk'])}"
                  for m in x["marks"]] + [""]
        M.append("")
        print(band, c, {k: dict(v) for k, v in by_kind.items()}, dict(side))
    Path(local).write_text("\n".join(L) + "\n", encoding="utf-8")
    if "--md" in a:
        Path(a[a.index("--md") + 1]).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("local (Skousen per break, never commit):", local)


if __name__ == "__main__":
    main()
