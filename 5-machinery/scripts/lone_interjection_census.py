"""Census of published lines that are ONLY an interjection (atu-method 2026-12-06, Stan's 1 Ne 9:6 flag "And thus it is. +
Amen."): each v5 line whose words are all INTJ in the live parse (Amen, O, behold, wo, yea, …), with the line before it and
whether that line ends its sentence. Measurement only.
Since w174 (a) (Stan 2026-12-07; FW-RBAR-LONE, atu-method 1010f17, m151) a closing Amen joins the sentence before it
(SEAM_W174_AMEN_JOIN), so a published edition with the switch on has no lone closing Amen and 1 Ne 9:6 no longer shows here.
Calibration (m23), on 1 Ne 9:6's live parse with planted layouts, so it holds whatever the edition: the lone "Amen." of the
old layout must be found; "And thus it is." (a line with a verb) must not be; the w174 layout "And thus it is. Amen." must
not be (Amen shares its line).

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/lone_interjection_census.py
"""
import re, sys, io, contextlib
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "5-machinery/scripts"))
sys.stdout.reconfigure(encoding="utf-8")
import bofm_generate as g  # noqa: E402

WORD = re.compile(r"[A-Za-z']+")


def _parse(bid):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return g.parse_book(bid)


def lone_rows(tag, ls, item):
    """the rows (verse, line, …line before, ends) for the lines of one verse whose words are all INTJ in its parse"""
    if not item:
        return []
    sents = item.get("sentences") if isinstance(item, dict) else item
    toks = [t for s in sents for t in (s.get("tokens", s) if isinstance(s, dict) else s) if t.upos != "PUNCT"]
    rows, pos = [], 0
    for i, l in enumerate(ls):
        n = len(WORD.findall(l))
        seg = toks[pos:pos + n]
        pos += n
        if seg and all(t.upos == "INTJ" for t in seg):
            prev = ls[i - 1] if i else "(verse start)"
            ends = prev.rstrip().endswith((".", "?", "!", ";", ":")) if i else None
            rows.append((tag, l.strip(), prev.strip()[-60:], ends, " ".join(t.form for t in seg).lower()))
    return rows


def calibrate():
    p = _parse("1nephi")
    item = p.get((9, 6))
    old = ["for behold, he hath all power unto the fulfilling of all his words.", "And thus it is.", "Amen."]
    new = old[:-2] + ["And thus it is. Amen."]
    head = [x for x in (R / "data/text-files/v5-pregold/01-1_nephi-2020-sb-v5.txt").read_text(encoding="utf-8")
            .split("\n9:6\n", 1)[1].split("\n\n")[0].splitlines() if x.strip()]
    head = head[:-3] if head[-1] == "Amen." else head[:-2]          # the verse's lines before the tail, either layout
    found = lone_rows("1nephi 9:6", head + old, item)
    if not any(r[1] == "Amen." for r in found):
        raise SystemExit("CALIBRATION FAILED - 1 Ne 9:6's lone 'Amen.' (planted old layout) not found")
    if any(r[1] == "And thus it is." for r in found):
        raise SystemExit("CALIBRATION FAILED - 1 Ne 9:6's 'And thus it is.' (a line with a verb) was found")
    if lone_rows("1nephi 9:6", head + new, item):
        raise SystemExit("CALIBRATION FAILED - 1 Ne 9:6's w174 layout 'And thus it is. Amen.' was found as a lone interjection")


def main():
    calibrate()
    rows, kinds = [], Counter()
    for line in (R / "booklist.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        bid, path = line.split()[:2]
        from edition_paths import pregold_of
        path = pregold_of(path)   # booklist names the reader's edition; measure pre-gold
        p = _parse(bid)
        cur, lines = None, {}
        for l in (R / path).read_text(encoding="utf-8").splitlines():
            m = re.fullmatch(r"(\d+):(\d+)", l.strip())
            if m:
                cur = (int(m.group(1)), int(m.group(2))); lines[cur] = []; continue
            if cur and l.strip():
                lines[cur].append(l)
        for cv, ls in lines.items():
            for r in lone_rows(f"{bid} {cv[0]}:{cv[1]}", ls, p.get(cv)):
                kinds[r[4]] += 1
                rows.append(r[:4])
    print(f"lines that are only an interjection: {len(rows)}")
    for k, n in kinds.most_common():
        print(f"  {n:3}  {k}")
    print("\n(the previous line's last punctuation is reported for reading only; no rule keys on it)")
    for r in rows:
        print(f"  {r[0]:16} {r[1]:12} <- …{r[2]}")


if __name__ == "__main__":
    main()
