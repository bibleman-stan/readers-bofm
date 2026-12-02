"""Show PDS proposal rows + rationale for spot-checking. args: file ref [ref...]"""
import json, sys
from h_common import *
AUD = REPO / "data/parses/audit"
d = json.loads((AUD / sys.argv[1]).read_text(encoding="utf-8"))
sv = d.get("survivors") or d["result"]["survivors"]
for s in sv:
    if s["ref"] not in sys.argv[2:]:
        continue
    g = s["edit_groups"][0]
    out = [f"== {s['ref']}"]
    for ed in g["edits"]:
        out.append(f"   {ed['sent_id']} tok {ed['token']} {ed['column']} {ed['baseline']} -> {ed['new']}")
    out.append("   RATIONALE: " + (g.get("rationale") or "")[:1500])
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
