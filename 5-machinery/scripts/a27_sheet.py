"""Every verse whose simulated lines change when a27's fronted-if join-default is lifted (SEAM_A27=0).
Our own simulated lines only - no third-party positions.  usage: a27_sheet.py <base_dir> <noa27_dir> <out.md>"""
import sys, re
from pathlib import Path


def verses(path):
    out, ref, lines = {}, None, []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if re.fullmatch(r"\d+:\d+", ln.strip()):
            if ref:
                out[ref] = lines
            ref, lines = ln.strip(), []
        elif ln.strip():
            lines.append(ln.strip())
    if ref:
        out[ref] = lines
    return out


base, no, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
rows, n = [], 0
for f in sorted((base / "oral").glob("*.txt")):
    book = re.sub(r"^\d+-|-2020-sb-v5\.txt$", "", f.name).replace("_", " ").title()
    B, N = verses(f), verses(no / "oral" / f.name)
    for ref, bl in B.items():
        nl = N.get(ref)
        if nl and nl != bl:
            n += 1
            rows += [f"### {book} {ref}", "", "| a27 kept (today) | a27 lifted |", "|---|---|",
                     f"| {'<br>'.join(x for x in bl if x not in nl)} | "
                     f"{'<br>'.join(x for x in nl if x not in bl)} |", ""]
out.write_text("\n".join(rows) + "\n", encoding="utf-8")
print(n, "verses")
