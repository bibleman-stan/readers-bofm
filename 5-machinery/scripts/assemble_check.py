"""Does the generator reproduce the committed assembled lines (data/text-files/v4-assembled/)? Regenerates every book
into a scratch folder (nothing in the repo is written) and compares byte for byte, then by verse.

    python 5-machinery/scripts/assemble_check.py <scratch folder> [book ...]"""
import os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1]).resolve()
assert REPO not in out.parents, "the scratch folder must be outside the repo"
os.environ["BOFM_ASSEMBLED_DIR"] = str(out)
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
os.chdir(REPO)
import bofm_generate as g  # noqa: E402

REF = re.compile(r"^\d+:\d+$")


def by_verse(path):
    got, cur = {}, None
    for ln in path.read_text(encoding="utf-8").splitlines():
        if REF.match(ln.strip()):
            cur = ln.strip()
            got[cur] = []
        elif ln.strip() and cur:
            got[cur].append(ln.strip())
    return got


total, words = 0, 0
for book in (sys.argv[2:] or list(g.BOOKFILE)):
    new = g.write_book(book)
    old = REPO / "data/text-files/v4-assembled" / new.name
    a, b = by_verse(old), by_verse(new)
    differ = [k for k in a if a[k] != b.get(k)]
    wd = [k for k in differ if " ".join(a[k]).split() != " ".join(b.get(k, [])).split()]
    total += len(differ)
    words += len(wd)
    same = old.read_bytes().replace(b"\r\n", b"\n") == new.read_bytes().replace(b"\r\n", b"\n")
    print(f"{book}: {'identical' if same else f'{len(differ)} verses differ ({len(wd)} in their words)'}", flush=True)
print(f"TOTAL verses differing: {total} ({words} in words)")
