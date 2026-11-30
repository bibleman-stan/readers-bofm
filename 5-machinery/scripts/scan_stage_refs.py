"""Inventory every reference to the stage folders before a rename (m34 b; repoint-paths-safely).

Scans code/config in readers-bofm and code+docs in the sibling repos for the old forms,
each searched separately (one regex misses some - the skill's lesson). Prints file:line and
the match, grouped by form, with a count per form and repo; zero-hit forms are listed too.
Calibrated: it must find bofm_generate.py's own reference to the v2 folder.

    py -3 5-machinery/scripts/scan_stage_refs.py [--siblings]
"""
import argparse, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
SIBLINGS = [Path(p) for p in (r"C:\Users\bibleman\repos\atu-method", r"C:\Users\bibleman\work\atu-nlp-wiki",
                              r"C:\Users\bibleman\work\meta-wiki", r"C:\Users\bibleman\repos\readers-tanakh",
                              r"C:\Users\bibleman\repos\readers-gnt", r"C:\Users\bibleman\repos\readers-gnt-morph",
                              r"C:\Users\bibleman\repos\rev-reader", r"C:\Users\bibleman\repos\biblical-corpora")]
FORMS = {
    "text-files/v2 (folder)": re.compile(r"text-files[/\\]v2(?![-\w])"),
    "join .. 'v2' (bare)": re.compile(r"""["']text-files["']\s*\)?\s*[/,]\s*\(?["']v2["']|/\s*["']v2["']"""),
    "v2-adjudicated": re.compile(r"v2-adjudicated"),
    "v1-clause": re.compile(r"v1-clause"),
    "-v2.txt filename": re.compile(r"sb-v2(?:\\)?\.txt|-v2\\?\.txt|v2\.txt"),
    "v2 env/flag/fn": re.compile(r"BOFM_V2_DIR|--v2-dir|_v2_target|v2_dir|V2_DIR"),
    "--stage v1/v2": re.compile(r"""--stage[ =]v[12]|stage\s*==\s*["']v[12]["']|_stage_target"""),
}
CODE_EXT = {".py", ".js", ".json", ".yml", ".yaml", ".sh", ".ps1", ".cfg", ".toml", ".txt", ".html"}
SKIP_PARTS = {"_archive", ".git", "books", "audio", "node_modules", ".obsidian", "__pycache__", "parses"}


def files(root, exts):
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        rel = p.relative_to(root).parts
        if any(x in SKIP_PARTS for x in rel) or (len(rel) > 2 and rel[0] == "data" and rel[1] == "text-files"):
            continue
        if p.stat().st_size > 3_000_000:
            continue
        yield p


def scan(root, exts, label):
    hits = {f: [] for f in FORMS}
    for p in files(root, exts):
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for n, ln in enumerate(lines, 1):
            for f, rx in FORMS.items():
                if rx.search(ln):
                    hits[f].append(f"{p.relative_to(root)}:{n}: {ln.strip()[:150]}")
    print(f"\n######## {label}  ({root})")
    for f, hs in hits.items():
        print(f"== {f}: {len(hs)}")
        for h in hs:
            print("   " + h)
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--siblings", action="store_true")
    a = ap.parse_args()
    own = scan(REPO, CODE_EXT | {".githooks"}, "readers-bofm code/config")
    hook_dir = REPO / ".githooks"
    if hook_dir.exists():
        scan(hook_dir, {""}, "readers-bofm .githooks (no extension)")
    assert any("bofm_generate.py" in h for f in ("text-files/v2 (folder)", "join .. 'v2' (bare)", "v2 env/flag/fn")
               for h in own[f]), "calibration: must find bofm_generate.py's v2 folder reference"
    if a.siblings:
        for s in SIBLINGS:
            if s.exists():
                scan(s, CODE_EXT | {".md"}, s.name)
            else:
                print(f"\n######## {s.name}: not present")


if __name__ == "__main__":
    main()
