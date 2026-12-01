"""m42 level 5: rename the published-text CODE IDENTIFIERS to role names, keeping the old
names as aliases so nothing that still uses them breaks.

  --v2-dir        -> --published-dir   (argparse: "--published-dir", "--v2-dir", dest="v2_dir")
  BOFM_V2_DIR     -> BOFM_PUBLISHED_DIR (readers accept either; writers set the new one)
  _v2_target()    -> _published_target() (old name kept as an alias in bofm_generate.py)

    py -3 5-machinery/scripts/rename_published_identifiers.py [--write]
"""
import re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
VAL = REPO / "5-machinery" / "validators"
SCR = REPO / "5-machinery" / "scripts"
edits = []   # (path, old_regex, replacement, expected_count)

# 1. the 14 validators' flag definitions
for p in sorted(list((VAL / "colometry").glob("validate_*.py")) + list((VAL / "syntax").glob("validate_*.py"))):
    t = p.read_text(encoding="utf-8")
    if re.search(r'^\s*"--v2-dir",\s*$', t, re.M):
        assert "dest=" not in t.split('"--v2-dir"', 1)[1].split(")", 1)[0], p
        edits.append((p, r'^(\s*)"--v2-dir",\s*$', r'\1"--published-dir", "--v2-dir", dest="v2_dir",', 1))
# 2. line_mapping env readers
lm = VAL / "parsing" / "line_mapping.py"
edits += [
    (lm, r'ov_v2, ov_cu = os\.environ\.get\("BOFM_V2_DIR"\), os\.environ\.get\("BOFM_CONLLU_DIR"\)',
     'ov_v2 = os.environ.get("BOFM_PUBLISHED_DIR") or os.environ.get("BOFM_V2_DIR")  # m42; old name kept\n'
     '    ov_cu = os.environ.get("BOFM_CONLLU_DIR")', 1),
    (lm, r'ov_v2 = os\.environ\.get\("BOFM_V2_DIR"\)\n',
     'ov_v2 = os.environ.get("BOFM_PUBLISHED_DIR") or os.environ.get("BOFM_V2_DIR")  # m42; old name kept\n', 1),
    (lm, r'set env vars BOFM_V2_DIR \(flat', 'set env vars BOFM_PUBLISHED_DIR (formerly BOFM_V2_DIR; flat', 1),
    (lm, r'HONORING the BOFM_V2_DIR\n', 'HONORING the BOFM_PUBLISHED_DIR\n', 1),
]
# 3. violation_diff: pass the new flag / env name (validators accept both)
vd = SCR / "violation_diff.py"
edits += [
    (vd, r'if "--v2-dir" in src_text:', 'if "--published-dir" in src_text or "--v2-dir" in src_text:', 1),
    (vd, r'\[sys\.executable, str\(path\), "--v2-dir", str\(text_dir\)\]', '[sys.executable, str(path), "--published-dir", str(text_dir)]', 1),
    (vd, r'env\["BOFM_V2_DIR"\], env\["BOFM_CONLLU_DIR"\]', 'env["BOFM_PUBLISHED_DIR"], env["BOFM_CONLLU_DIR"]', 1),
    (vd, r'-> BOFM_V2_DIR \(flat', '-> BOFM_PUBLISHED_DIR (flat', 1),
    (vd, r'takes --v2-dir', 'takes --published-dir', None),
]
# 4. generator function + callers
gen = SCR / "bofm_generate.py"
edits += [
    (gen, r'^def _v2_target\(book\):', 'def _published_target(book):', 1),
    (gen, r'    v2 = _v2_target\(book\)', '    v2 = _published_target(book)', 1),
    (gen, r'(\n\ndef _stage_target\(book, stage\):)', r'\n\n_v2_target = _published_target   # m42: old name kept as an alias\1', 1),
]
for name in ("build_tf.py", "validate_tf.py", "regen_to_dir.py"):
    edits.append((SCR / name, r'\._v2_target\(', '._published_target(', 1))

ok = True
staged = {}
for p, rx, rep, n in edits:
    text = staged.get(p, p.read_text(encoding="utf-8"))
    new, k = re.subn(rx, rep, text, flags=re.M)
    if n is not None and k != n:
        print(f"MISMATCH {p.relative_to(REPO)}: {rx!r} matched {k}, expected {n}")
        ok = False
    staged[p] = new
for p, new in staged.items():
    print(f"{p.relative_to(REPO)}: {'changed' if new != p.read_text(encoding='utf-8') else 'unchanged'}")
if not ok:
    sys.exit("refusing to write: a pattern did not match as expected")
if "--write" in sys.argv:
    for p, new in staged.items():
        p.write_text(new, encoding="utf-8")
    print(f"written: {len(staged)} files")
