"""Preview for atu-nlp-wiki w243 (NOT a ruling): what if length could release any seam the engine already licenses?
Read-only: it writes a laid-out copy in a temp folder, counts it, and puts a sample in the given private folder.

    python 5-machinery/scripts/w243_preview.py <private folder>

On a published line of more than T words (T = 10, 14), among the engine's own candidate seams that score() does not bar,
with both pieces 4+ words (w227), outside set expressions, and never between a head and its following object or
complement: take the one with the largest weight = words in the piece completed + words in the constituent about to start
(in the manner of Watson and Gibson's left-right boundary hypothesis, counted in words, not phonological phrases); a tie
goes to the more even split. Repeat on any piece still over T. Pinned verses are not touched.
Second version (atu-method, 2026-12-10): also the layout loop's own filters (never cut the "it came to pass" frame from
what it frames; no seam inside a joined frame), only seams scoring above 0, the object test on the whole phrase that
starts there, and the engine's post-steps (a break they or the w240 join would close is dropped)."""
import io, os, re, sys, json, shutil, tempfile, contextlib, collections
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
from w214 import al, _tree, _sub, split_at  # noqa: E402
from w218 import _verses  # noqa: E402
from set_expressions import inside  # noqa: E402
import skousen_column  # noqa: E402
import w240_reach as w240  # noqa: E402

FLOOR = 4
ARGUMENT = {"obj", "iobj", "ccomp", "xcomp"}


def options(S, V, a, b, line):
    """[(weight, -unevenness, offset, types)] and {offset: why not}"""
    out, why = [], {}
    seen = set()
    for o, tys, sent, i in V.cands:
        if not a < o < b or o in seen:
            continue
        seen.add(o)
        head, tail = split_at(line, o - a)
        if len(head.split()) < FLOOR or len(tail.split()) < FLOOR:
            why[o] = "a piece under 4 words"
            continue
        if inside(head, tail):
            why[o] = "inside a set expression"
            continue
        by, kids = _tree(sent)
        left_w = [x.form.lower() for x in V.toks(a, o) if x.upos != "PUNCT"]
        if left_w and left_w[-1] == "that":
            left_w = left_w[:-1]
        if S.AICTP_JOIN and S.frame_tail(left_w):
            why[o] = "a73: the frame is never cut from what it frames"
            continue
        if S.FRAME_JOIN and S._fj_inside(V, o, S._fj_span(V, a, b)):
            why[o] = "inside a joined frame"
            continue
        starts_here = []
        for k in by:
            offs = [V.off.get(id(by[j])) for j in _sub(k, kids) if j in by and by[j].upos != "PUNCT"]
            offs = [z for z in offs if z is not None]
            if offs and min(offs) == o:
                starts_here.append((len(offs), k))
        top = by[max(starts_here)[1]] if starts_here else None
        if top is not None and (top.deprel or "").split(":")[0] in ARGUMENT and V.off.get(id(by.get(int(top.head or 0), top)), o) < o:
            why[o] = "between a head and its object or complement"
            continue
        S.R7_NO.clear(); S.FORBID.clear()
        res = S.score(V, a, o, b, tys, sent, i)
        if res[0] is None or res[0] <= 0:
            why[o] = (res[2] or ["barred"])[0] if res[0] is None else "scores 0 or less"
            continue
        ends = [V.off.get(id(by[j])) for j in _sub(i, kids) if j in by and by[j].upos != "PUNCT"]
        ends = [e for e in ends if e is not None and o <= e < b]
        upcoming, x = 0, o
        for w in tail.split():
            if ends and x <= max(ends):
                upcoming += 1
            x += len(al(w))
        n, m = len(head.split()), len(tail.split())
        out.append((n + max(upcoming, 1), -abs(n - m), o, tys))
    return out, why


def closed_by_post_steps(S, V, lines, out):
    """drop the added breaks the engine's post-steps (or the w240 join) would close; published breaks are kept"""
    starts = lambda ls: [sum(len(al(x)) for x in ls[:n]) for n in range(len(ls))]
    post = S.w84_alike(V, S.pair_join(V, list(out)))
    if S.REMNANT_SIM:
        post = S.remnant_floor(V, post)
    keep = set(starts(lines)) | (set(starts(out)) & set(starts(post)))
    one_not = {starts(out)[n] for n, *_x, bare in w240.sites(S, V, out) if bare}
    keep -= one_not - set(starts(lines))
    res = []
    for o, ln in zip(starts(out), out):
        if o in keep:
            res.append(ln)
        else:
            res[-1] += " " + ln
    return res


def split_line(S, V, a, line, T, used):
    if len(line.split()) <= T:
        return [line]
    out, _why = options(S, V, a, a + len(al(line)), line)
    if not out:
        return [line]
    _w, _e, o, tys = max(out, key=lambda r: r[:3])
    used["+".join(sorted(map(str, tys)))] += 1
    head, tail = split_at(line, o - a)
    return split_line(S, V, a, head, T, used) + split_line(S, V, o, tail, T, used)


def main(private):
    os.chdir(REPO)
    import bofm_generate as g
    import seam_sim as S
    pins = set(json.loads((REPO / "data/text-files/v4-editorial/final-pins.json").read_text(encoding="utf-8"))["pins"])
    pub = REPO / "data/text-files/v5-published"
    Ts = (10, 14)
    dirs = {T: Path(tempfile.mkdtemp()) for T in Ts}
    used = {T: collections.Counter() for T in Ts}
    # (counts by seam type are of breaks chosen, before the post-steps drop any)
    long_before, left, changed, errors, anchor = collections.Counter(), {T: collections.Counter() for T in Ts}, {T: [] for T in Ts}, [], []
    for f in sorted(pub.glob("*.txt")):
        book = f.stem.split("-2020")[0].split("-", 1)[1].replace("_", "")
        book = "words-of-mormon" if book == "wordsofmormon" else book
        with contextlib.redirect_stderr(io.StringIO()):
            P = g.parse_book(book)
        S.apply_a61(book, P)
        L, nl, spans = _verses(f)
        new_L = {T: list(L) for T in Ts}
        for cv, i, e in reversed(spans):
            key = f"{book} {cv}"
            lines = [x.strip() for x in L[i:e]]
            for n in (10, 14, 20):
                long_before[n] += sum(len(x.split()) > n for x in lines)
            todo = key not in pins and any(len(x.split()) > min(Ts) for x in lines)
            V = None
            if todo or key == "1nephi 15:4":
                S.CURRENT_VERSE = S.sp.VERSE_TAG = key
                S.CURRENT_BAND = "oral"
                try:
                    V = S.Verse(list(lines), P.get(tuple(int(x) for x in cv.split(":")), []))
                except Exception as ex:
                    errors.append((key, repr(ex)[:150]))
            if key == "1nephi 15:4" and V is not None:
                x = 0
                for ln in lines:
                    anchor.append(f"line ({len(ln.split())} words): {ln}")
                    if "because of" in ln:
                        o = next(x + len(al(ln[:m.start()])) for m in re.finditer("because of", ln))
                        opts, why = options(S, V, x, x + len(al(ln)), ln)
                        c = [t for t in V.cands if t[0] == o]
                        anchor.append("before 'because of': " + ("the engine has no candidate seam there" if not c else
                                      why.get(o) or f"licensed ({'+'.join(sorted(map(str, c[0][1])))}), weight "
                                      f"{next(r[0] for r in opts if r[2] == o)}"))
                        anchor.append("other open seams on this line: " + (", ".join(
                            f"before '{split_at(ln, r[2] - x)[1][:30]}…' weight {r[0]}" for r in sorted(opts, reverse=True, key=lambda r: r[:3])) or "none"))
                    x += len(al(ln))
            for T in Ts:
                out, x = [], 0
                for ln in lines:
                    got = [ln]
                    if V is not None and key not in pins:
                        got = split_line(S, V, x, ln, T, used[T])
                    out += got
                    x += len(al(ln))
                if out != lines:
                    out = closed_by_post_steps(S, V, lines, out)
                assert al(" ".join(out)) == al(" ".join(lines)), key
                for n in (14, 20):
                    left[T][n] += sum(len(z.split()) > n for z in out)
                if out != lines:
                    changed[T].append((key, lines, out))
                    new_L[T][i:e] = out
        for T in Ts:
            (dirs[T] / f.name).write_bytes(nl.join(new_L[T]).encode("utf-8"))
    priv = Path(private); priv.mkdir(parents=True, exist_ok=True)
    M = ["# w243 preview: length releasing any licensed seam (not a ruling; nothing built or published)", "",
         "Weight: words in the piece completed + words in the constituent about to start; tie to the more even split.",
         f"Lines now: over 10 words {long_before[10]:,}; over 14 {long_before[14]:,}; over 20 {long_before[20]:,}.", ""]
    for T in Ts:
        rows, skipped = skousen_column.compare(pub, dirs[T], skousen_column.SKOUSEN)
        rows = [r for r in rows if r]
        tw, aw = sum(r["toward"] for r in rows), sum(r["away"] for r in rows)
        # agreement over the whole corpus, before and after (totals only; positions stay local)
        agree = {}
        for label, d in (("before", pub), ("after", dirs[T])):
            hit = ours_n = theirs = 0
            for f in sorted(pub.glob("*.txt")):
                sk = skousen_column.skousen_file(f, skousen_column.SKOUSEN)
                vo, vs = skousen_column.verses(d / f.name), skousen_column.verses(sk)
                for ref, lo in vo.items():
                    ls = vs.get(ref)
                    if ls is None or al(" ".join(ls)) != al(" ".join(lo)):
                        continue
                    bo, bs = skousen_column.breaks(lo), skousen_column.breaks(ls)
                    hit += len(bo & bs); ours_n += len(bo); theirs += len(bs)
            agree[label] = f"{100 * hit / ours_n:.1f}% of our breaks are Skousen's; {100 * hit / theirs:.1f}% of Skousen's are ours"
        M += [f"## Threshold {T} words", "",
              f"- Verses changed {len(changed[T]):,}; breaks added {sum(len(n) - len(o) for _k, o, n in changed[T]):,}; still over 14: {left[T][14]:,}; over 20: {left[T][20]:,}.",
              f"- Added breaks toward Skousen {tw:,}, away {aw:,} (verses whose words differ skipped: {len(skipped)}).",
              f"- Skousen before: {agree['before']}.", f"- Skousen after: {agree['after']}.",
              "- By seam type: " + "; ".join(f"{k} {v:,}" for k, v in used[T].most_common(14)) + ".", ""]
    M += ["## 1 Nephi 15:4", ""] + anchor + [""]
    for T in Ts:
        step = max(1, len(changed[T]) // 25)
        rows = sorted(changed[T])[::step][:25] + [r for r in changed[T] if r[0].startswith("mosiah 18:")]
        M += [f"## Sample at threshold {T} (25 spread through the book, then Mosiah 18)", ""]
        for k, old, new in rows:
            M += [f"**{k}**", "", "now:"] + [f"> {x}  " for x in old] + ["", "preview:"] + [f"> {x}  " for x in new] + [""]
        shutil.rmtree(dirs[T])
    assert anchor, "calibration: 1 Nephi 15:4 must be examined"
    for T in Ts:
        got = {k: n for k, _o, n in changed[T]}
        assert not any(x.rstrip(",;:").endswith("came to pass") for k in ("3nephi 17:18", "3nephi 8:19") for x in got.get(k, [])), "calibration: a73"
        assert not any(x.startswith("the condition of repentance") for x in got.get("helaman 14:18", [])), "calibration: the object"
        assert not any(x.startswith("and to the bats") for x in got.get("2nephi 12:20", [])), "calibration: the pair" 
    (priv / "w243-preview-2.md").write_text("\n".join(M) + "\n", encoding="utf-8")
    print("\n".join(M[:M.index("## Sample at threshold 10 (25 spread through the book, then Mosiah 18)")]))
    print("errors", len(errors), errors[:4])


if __name__ == "__main__":
    main(sys.argv[1])
