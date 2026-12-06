"""Diff the built pages' archaic swaps against a git revision (default HEAD): for every verse whose page lines changed,
check the original-text view is identical (swap spans read as their archaic text, tags stripped) and show the modern
view before and after, with each changed swap (orig -> mod). Exits 1 if any original-text view differs or the line
count of a page changed.

    py -3 5-machinery/scripts/swap_page_diff.py [rev] [--paras]   (--paras: also list the paragraph view's lines)
"""
import sys, re, html, subprocess
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8")

SPAN = re.compile(r'<span class="swap[^"]*" data-orig="([^"]*)" data-mod="([^"]*)">([^<]*)</span>')
VERSE = re.compile(r'<span class="verse-num">(\d+:\d+)</span>')


def view(line, modern):
    s = SPAN.sub(lambda m: m.group(2) if modern else m.group(3), line)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def swaps(line):
    return Counter((html.unescape(m.group(1)), html.unescape(m.group(2))) for m in SPAN.finditer(line))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rev = args[0] if args else "HEAD"
    paras = "--paras" in sys.argv
    bad, n_lines, verses = [], 0, {}
    for f in sorted((R / "books").glob("*.html")):
        old = subprocess.run(["git", "show", f"{rev}:books/{f.name}"], cwd=R, capture_output=True).stdout.decode("utf-8")
        a, b = old.splitlines(), f.read_text(encoding="utf-8").splitlines()
        if a == b:
            continue
        if len(a) != len(b):
            bad.append(f"{f.name}: line count {len(a)} -> {len(b)}"); continue
        ref = None
        for x, y in zip(a, b):
            m = VERSE.search(y)
            if m:
                ref = m.group(1)
            if x == y:
                continue
            n_lines += 1
            if view(x, False) != view(y, False):
                bad.append(f"{f.stem} {ref}: ORIGINAL VIEW DIFFERS\n    {view(x, False)}\n    {view(y, False)}")
            kind = "para" if 'class="line-para"' in y else "line"
            if kind == "para" and not paras:
                continue
            sa, sb = swaps(x), swaps(y)
            verses.setdefault(f"{f.stem} {ref}", []).append(
                (view(x, True), view(y, True), sorted((sb - sa).elements()), sorted((sa - sb).elements())))
    print(f"changed page lines: {n_lines} (line + paragraph views); verses: {len(verses)}")
    allnew = Counter()
    for key, rows in verses.items():
        print(f"\n{key}")
        for old, new, add, rem in rows:
            print(f"  - {old}\n  + {new}")
            for o, m in add:
                print(f"      new swap  {o!r} -> {m!r}")
                allnew[(o.strip().lower(), m.lower())] += 1
            for o, m in rem:
                print(f"      gone swap {o!r} -> {m!r}")
    print("\n== new swaps (line view), by count")
    for (o, m), c in allnew.most_common():
        print(f"  {c:3}  {o} -> {m!r}")
    if bad:
        print("\n== PROBLEMS")
        for s in bad:
            print("  ", s)
        sys.exit(1)
    print("\noriginal-text view identical on every changed line")


if __name__ == "__main__":
    main()
