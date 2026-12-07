"""Print the Modern swap spans (original -> modern) of one verse as built in books/<book>.html (line view and verse view).
    py -3 5-machinery/scripts/verse_swaps.py <book> <c:v> [<c:v> ...] [--books DIR]"""
import html, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
d = Path(args[args.index("--books") + 1]) if "--books" in args else R / "books"
if "--books" in args:
    i = args.index("--books"); args = args[:i] + args[i + 2:]
book, refs = args[0], args[1:]
t = (d / f"{book}.html").read_text(encoding="utf-8")
starts = [(m.start(), m.group(1)) for m in re.finditer(r'<span class="verse-num">(\d+:\d+)</span>', t)]
for ref in refs:
    for k, (s, r) in enumerate(starts):
        if r != ref:
            continue
        e = starts[k + 1][0] if k + 1 < len(starts) else len(t)
        spans = re.findall(r'data-orig="([^"]*)" data-mod="([^"]*)"', t[s:e])
        print(f"{book} {ref}: " + "; ".join(f"{html.unescape(a)}->{html.unescape(b)}" for a, b in spans))
