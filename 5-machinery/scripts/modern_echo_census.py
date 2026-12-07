"""Census for Stan's 2026-12-06 flag ('I saw / and saw' in Modern view): verses whose MODERN rendering repeats a word the
original did not repeat - a swap turned two different archaic words into the same modern one (beheld -> saw beside an
original saw). Reads the built books/*.html (Lines view spans: data-orig / data-mod).
For each verse: build the original word stream and the modern word stream; report a modern word W that occurs twice within
WINDOW words where at least one occurrence came from a swap and the original words at those spots differ.
    py -3 5-machinery/scripts/modern_echo_census.py [--out file.tsv] [--window N]
Calibration (m23): a planted 'I beheld / and saw' verse must be found; 'I saw / and saw' (same word in the original) must not."""
import argparse, html, re, sys
from collections import Counter
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[2]
SPAN = re.compile(r'<span class="swap[^"]*" data-orig="([^"]*)" data-mod="([^"]*)">[^<]*</span>')
STOP = {"and", "the", "of", "to", "that", "a", "in", "he", "they", "i", "it", "you", "unto", "his", "him", "be", "is",
        "was", "for", "which", "not", "with", "my", "your", "all", "them", "their", "we", "shall", "will", "have", "had",
        "has", "are", "were", "as", "this", "by", "yes", "so", "now", "then", "upon", "on", "from", "who", "me", "us"}


def streams(verse_html):
    """[(orig_word, mod_word, swapped)] for the verse's line view."""
    out, pos = [], 0
    text = verse_html
    for m in list(SPAN.finditer(text)) + [None]:
        seg = text[pos:m.start()] if m else text[pos:]
        for w in re.findall(r"[A-Za-z]+", html.unescape(re.sub(r"<[^>]+>", " ", seg))):
            out.append((w.lower(), w.lower(), False))
        if m is None:
            break
        o = re.findall(r"[A-Za-z]+", html.unescape(m.group(1)).lower())
        d = re.findall(r"[A-Za-z]+", html.unescape(m.group(2)).lower())
        out += [(o[i] if i < len(o) else "", w, True) for i, w in enumerate(d)]
        pos = m.end()
    return out


def echoes(st, window):
    hits = []
    for i, (o1, m1, s1) in enumerate(st):
        if m1 in STOP or len(m1) < 3:
            continue
        for j in range(i + 1, min(len(st), i + 1 + window)):
            o2, m2, s2 = st[j]
            if m2 == m1 and (s1 or s2) and o1 != o2:
                hits.append((m1, o1, o2, j - i))
    return hits


def lines_view(verse_block):
    """Only the Lines layer (span.line, from the verse's first data-line-index on; the verse-view line-para comes before
    it), so the verse-view duplicate isn't counted twice. A KJV-diff annotation line is dropped."""
    i = verse_block.find('data-line-index=')
    block = verse_block[verse_block.rfind("<", 0, i):] if i >= 0 else ""
    return re.sub(r'<span class="line verse-diff".*?</span>', " ", block, flags=re.S)


def _calibrate():
    good = 'I <span class="swap" data-orig="beheld" data-mod="saw">beheld</span> and saw'
    bad = 'I saw and saw'
    assert echoes(streams(good), 8) == [("saw", "beheld", "saw", 2)], echoes(streams(good), 8)
    assert echoes(streams(bad), 8) == []


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); ap.add_argument("--window", type=int, default=8)
    a = ap.parse_args()
    _calibrate()
    rows = []
    for f in sorted((R / "books").glob("*.html")):
        t = f.read_text(encoding="utf-8")
        starts = [(m.start(), m.group(1)) for m in re.finditer(r'<span class="verse-num">(\d+:\d+)</span>', t)]
        for k, (s, ref) in enumerate(starts):
            e = starts[k + 1][0] if k + 1 < len(starts) else len(t)
            for w, o1, o2, d in echoes(streams(lines_view(t[s:e])), a.window):
                rows.append((f.stem, ref, w, o1, o2, d))
    if not rows:
        sys.exit("found nothing - refusing to report an unearned zero")
    pairs = Counter((r[2], tuple(sorted((r[3], r[4])))) for r in rows)
    print(f"{len(rows)} echoes in {len({(r[0], r[1]) for r in rows})} verses (window {a.window})")
    for (w, (x, y)), n in pairs.most_common(25):
        print(f"  {n:>4}  {w}  <- {x} / {y}")
    if a.out:
        Path(a.out).write_text("book\tref\tmodern\torig1\torig2\tdistance\n" + "\n".join("\t".join(map(str, r)) for r in rows) + "\n",
                               encoding="utf-8")


if __name__ == "__main__":
    main()
