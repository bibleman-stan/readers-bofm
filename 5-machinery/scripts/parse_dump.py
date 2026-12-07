"""Print the live parse (data/parses/v0-cache/<book>.json) of one verse, one token per line: id, head, deprel, upos, form.
    py -3 5-machinery/scripts/parse_dump.py <book> <c:v> [--grep word]   (--grep: only sentences containing the word)"""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[2]
book, cv = sys.argv[1], sys.argv[2]
g = sys.argv[sys.argv.index("--grep") + 1].lower() if "--grep" in sys.argv else None
sents = json.loads((R / "data/parses/v0-cache" / f"{book}.json").read_text(encoding="utf-8"))[cv]
for i, s in enumerate(sents):
    if g and not any(x[5].lower() == g for x in s):
        continue
    print(f"-- sentence {i}")
    for x in s:
        print(f"{x[0]:>3} {x[1]:>3} {x[2]:<12} {x[3]:<6} {x[5]}")
