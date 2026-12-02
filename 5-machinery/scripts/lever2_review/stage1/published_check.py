"""Known-good check for lines_live.json: does the in-memory generate() output equal the published v5 files?"""
import json, re
from pathlib import Path
SCR = Path(__file__).resolve().parent
REPO = Path(r"C:\Users\bibleman\repos\readers-bofm")
import sys
sys.path.insert(0, str(SCR))
from lines_effect_util import per_verse
live = json.loads((SCR / "lines_live.json").read_text(encoding="utf-8"))
tot = same = 0
nlines = 0
for f in sorted((REPO / "data/text-files/v5-published").glob("*-2020-sb-v5.txt")):
    book = f.name.split("-2020")[0]
    book = re.sub(r"^\d+-", "", book)
    pub = per_verse(f.read_text(encoding="utf-8").splitlines())
    key = next((b for b in live if b.replace("-", "") == book.replace("-", "").replace("_", "")), None)
    if key is None:
        print("no match for", f.name); continue
    nlines += sum(len(v) for v in pub.values())
    for v, ls in pub.items():
        tot += 1
        same += [x.strip() for x in ls] == [x.strip() for x in live[key].get(v, [])]
print(f"published verses {tot}; identical to in-memory generate(): {same}; published lines {nlines}")
