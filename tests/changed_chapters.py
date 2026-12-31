# The chapters the short run's chapter-address checks: those whose built text differs between the live site and the new
# one, with the chapter before and after each in the reading order (book boundaries included) (CodBM, 2026-12-28).
#   py -3 -X utf8 tests/changed_chapters.py <live site folder> <new site folder>
# Prints the chosen chapters as book-chapter, comma-separated (nothing if none changed: run.sh then checks that text/ is
# the same in both sites and runs its fixed set, F213).
# When more than 40 change, it takes the 10 that grew most and the 10 that shrank most, every changed chapter that ends a
# book, and every 8th changed chapter in the reading order, each with its neighbours. The counts go to stderr.
import json, re, sys
from pathlib import Path

old, new = Path(sys.argv[1]), Path(sys.argv[2])
index = json.loads((new / "data/search_index.json").read_bytes())
order = list(dict.fromkeys((index["bookIds"][v["b"]], int(v["c"])) for v in index["verses"]))


def chunks(site, book):
    f = site / "text" / f"{book}.html"
    if not f.is_file():
        return {}
    s = f.read_text(encoding="utf-8")
    marks = [(m.start(), int(m.group(1))) for m in re.finditer(rf'<div id="ch-{re.escape(book)}-(\d+)" class="chapter-content">', s)]
    return {n: s[at:(marks[i + 1][0] if i + 1 < len(marks) else len(s))] for i, (at, n) in enumerate(marks)}


delta, changed = {}, []
for book in dict.fromkeys(b for b, _ in order):
    a, b = chunks(old, book), chunks(new, book)
    for n in sorted(set(a) | set(b)):
        if a.get(n) != b.get(n):
            changed.append((book, n))
            delta[(book, n)] = len(b.get(n, "")) - len(a.get(n, ""))
changed.sort(key=order.index)
if len(changed) <= 40:
    picked = set(changed)
else:
    by = sorted(changed, key=lambda k: delta[k])
    ends = {order[i] for i in range(len(order)) if i + 1 == len(order) or order[i + 1][0] != order[i][0]}
    picked = set(by[:10]) | set(by[-10:]) | (set(changed) & ends) | set(changed[::8])
chosen = set()
for k in picked:
    i = order.index(k)
    chosen |= {order[j] for j in (i - 1, i, i + 1) if 0 <= j < len(order)}
chosen = sorted(chosen, key=order.index)
print(f"{len(changed)} chapters changed, {len(picked)} picked, {len(chosen)} with their neighbours", file=sys.stderr)
print(",".join(f"{b}-{n}" for b, n in chosen))
