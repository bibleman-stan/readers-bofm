"""Verse-level layout diff between two edition folders (same file names): every verse whose lines differ,
before / after.   python 5-machinery/scripts/layout_diff.py <before_dir> <after_dir> [title]"""
import sys, re
from pathlib import Path


def verses(f):
    out, cur, book = {}, None, f.stem
    for ln in f.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            cur = s; out[cur] = []
        elif cur and s:
            out[cur].append(s)
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    n = 0
    body = []
    for fa in sorted(a.glob("*.txt")):
        va, vb = verses(fa), verses(b / fa.name)
        for k in va:
            if va[k] != vb.get(k):
                n += 1
                book = re.sub(r"^\d+-|-2020.*$", "", fa.stem).replace("_", " ")
                body.append(f"### {book} {k}\n\nbefore:\n" + "\n".join(f"    {x}" for x in va[k]) +
                            "\n\nafter:\n" + "\n".join(f"    {x}" for x in vb.get(k, [])) + "\n")
    print(f"{n} verses change.\n")
    print("\n".join(body))


if __name__ == "__main__":
    main()
