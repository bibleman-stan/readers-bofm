"""Census: 'like unto' that completes a comparison verb (compare / liken + up to 6 words + 'like unto'), across line breaks.
The modern view swaps 'like unto' -> 'like', which reads 'compared like an olive tree'; Stan 2026-12-06 wants 'compared to'.
Prints every site with the words between, so the rule's reach is known before build_book changes."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8")
PAT = re.compile(r"\b(compar\w*|liken\w*)\b((?:\s+[A-Za-z,']+){0,6}?)\s+(like unto)\b", re.I)
n = 0
for f in sorted((R / "data/text-files/v5-published").glob("*-v5.txt")):
    cur, buf = None, []

    def flush():
        global n
        if cur and buf:
            t = " ".join(buf)
            for m in PAT.finditer(t):
                if re.search(r"[.;:!?]", m.group(2)):
                    continue
                n += 1
                print(f"{f.stem.split('-2020')[0]} {cur}: …{t[max(0, m.start() - 20):m.end() + 25]}…")
    for l in f.read_text(encoding="utf-8").splitlines():
        if re.fullmatch(r"\d+:\d+", l.strip()):
            flush(); cur, buf = l.strip(), []
        elif l.strip():
            buf.append(l.strip())
    flush()
print("sites:", n)
