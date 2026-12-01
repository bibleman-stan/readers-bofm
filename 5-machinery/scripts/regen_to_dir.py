"""Regenerate every BoFM book into an OUTSIDE directory, never touching v2/.

Calls bofm_generate.generate() (the same function --write / --all use) and
writes each book under the deployed file's basename, so decision_log.py
--against <outdir> compares like with like. Hashes the deployed v2/ before and
after and prints whether it was untouched — the guarantee is checked, not assumed.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/regen_to_dir.py . <outdir>

Needs the stanza 'en' models (tokenize,pos,lemma,depparse) for the installed
stanza version: Skousen-affected verses are re-parsed live, not read from the
v0-cache. Written 2026-11-30 for atu-method's decision_log.py, whose in-place
--regenerate overwrote v2/ and then compared it with itself.
"""
import sys
import hashlib
from pathlib import Path

root = Path(sys.argv[1]).resolve()
outdir = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(root / "5-machinery" / "scripts"))

import bofm_generate as g  # noqa: E402

v2 = root / "data" / "text-files" / "v5-published"
before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in v2.glob("*.txt")}

outdir.mkdir(parents=True, exist_ok=True)
for b in g.BOOKFILE:
    target = g._published_target(b)
    lines = g.generate(b, stage="v2")
    (outdir / target.name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"regenerated {b} -> {target.name}", flush=True)

after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in v2.glob("*.txt")}
print("deployed v2 untouched:", before == after)
