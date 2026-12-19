#!/usr/bin/env python3
"""
Detect broken file-path / cross-reference pointers in canon, CLAUDE.md,
and handoffs.

Triggered by 2026-04-27 detritus audit finding ~12 references to
`10-colometry.md` (a file that no longer exists; methodology was migrated
to `1-method/colometry-canon.md`).

Approach:
  1. For each .md file in scope, find file-path references using regex.
  2. Resolve each reference relative to the repo root, the source file's
     directory, AND a list of likely subdirs (5-machinery/validators/colometry/, data/,
     5-machinery/scripts/, 5-machinery/colab/, etc.) -- since canon and handoffs frequently cite
     bare filenames whose home is a subdir.
  3. Flag references to files that don't exist anywhere checked.

Scope:
  - Canon (1-method/*.md)
  - CLAUDE.md
  - docs/*.md

Exit code: 0 if no broken pointers, 1 if any found.

Usage:
    python3 validate_doc_pointers.py
    python3 validate_doc_pointers.py --verbose
"""

import argparse
import re
import sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


REPO_ROOT = Path(__file__).resolve().parents[3]

SCAN_PATHS = [
    REPO_ROOT / "1-method" / "colometry-canon.md",
    REPO_ROOT / "1-method" / "pericope-canon.md",
    REPO_ROOT / "CLAUDE.md",
] + sorted((REPO_ROOT / "3-project").glob("*.md")) \
  + sorted((REPO_ROOT / "4-process").glob("*.md")) \
  + sorted((REPO_ROOT / "2-evidence").glob("*.md"))
# NB: every numbered prose directory must be listed here. A directory left out
# is not a smaller scan that reports honestly — it is a gate that passes because
# it looked at nothing. Check "Files scanned: N" after any reorganisation.


# Subdirs to try when resolving bare filenames (canon §6 validator-table
# rows say `validate_rule_15_vocative.py`, not the full path).
SEARCH_SUBDIRS = [
    "",
    # numbered prose directories (2026-08-07 reorg) — canon and docs cite each
    # other by bare filename, so these must be resolvable roots
    "1-method",
    "2-evidence",
    "3-project",
    "4-process",
    # the machinery moved under 5-machinery/ on 2026-08-08; canon and docs cite
    # these by bare filename ("validate_rule_15_vocative.py"), so each directory
    # that holds a citable script must be a resolvable root
    "5-machinery",
    "5-machinery/validators",
    "5-machinery/validators/colometry",
    "5-machinery/validators/syntax",
    "5-machinery/validators/canon",
    "5-machinery/scripts",
    "5-machinery/colab",
    "legacy-data",
    "legacy-data/text-files",
    "legacy-data/text-files/v5-published",
    "legacy-data/syntax-reference",
    "books",
    "directives/pending",
    "directives/processed",
    "directives/replies",
]


# Regex patterns for file-path references in markdown:
#   - `path/to/file.ext` (backtick-wrapped)
#   - [text](path/to/file.ext) (markdown links)
#   - bare `file.md` mentions in narrative prose
PATH_RE = re.compile(
    r"`((?:[\w./\\-]+/)*[\w.-]+\.(?:md|py|html|js|json|txt|sh|ipynb))`"
    r"|"
    r"\]\(((?:[\w./\\-]+/)*[\w.-]+\.(?:md|py|html|js|json|txt|sh|ipynb))(?:#[\w-]+)?\)"
    r"|"
    r"\b((?:[\w-]+/)+[\w.-]+\.(?:md|py|html|js|json|txt|sh|ipynb))\b"
)


# Exact-match skip set
SKIP_PATHS = {
    # External sibling-project references
    "readers-gnt/handoffs/04-editorial-workflow.md",
    # Relative-form cross-repo reference (SKIP_PREFIXES "atu-method/" doesn't
    # match the "../../" relative form used in colometry-canon prose)
    "../../atu-method/docs/rule-template.md",
    # Historical archived-directive reference named in canon prose (directives
    # queue archived in the master-blaster unification, 2026-05-19)
    "2026-05-16-2100-r19-output-restructure.md",
    # External user-home orchestration path (~/.claude/...) named in CLAUDE.md
    "claude/projects/C--Users-bibleman/memory/_named_arcs.md",
    # Archive references
    "archive/colometry-canon-v1-retired-2026-04-19.md",
    "archive/colometry-canon-v1-archive.md",
    # Stan's vault paths
    "C:/vaults-nano/my_brain/00_Inbox/claude-brainstorming.md",
    # Synthetic / example paths in canon prose
    "example.md",
    "tmp/file.py",
    # Historical handoff references (described as deleted/superseded in docs/00)
    "10-colometry.md",
    "COWORK-HANDOFF.md",
    "COWORK-HANDOFF-KJV.md",
    "HANDOFF.md",
    # Historical directives file, deleted in the 2026-05-19 archive sweep;
    # named in 2-evidence/retraction-log.md as a record of what was retracted.
    "2026-05-17-1500-ground-up-rebuild-architecture.md",
    # Gitignored Obsidian artifacts
    "Welcome.md",
    # Historical voice/audio pipeline references (decommissioned per docs/03)
    "readalong.html",
    "sister_m_pipeline.ipynb",
    "2nephi_sister_m.ipynb",
    "bom_reader_voices_v1.ipynb",
    "gen_2nephi.py",
    "5-machinery/colab/sister_m_pipeline.ipynb",
    "5-machinery/colab/bom_reader_voices_v1.ipynb",
    "5-machinery/colab/gen_2nephi.py",
    # Historical UI artifacts (described in docs/04 as pre-Mar 16 redesign)
    "old-toolbar.html",
    "old-toolbar-js.js",
    "text-mode-system.md",
    # Pre-publication / removed assets
    "data/book-introductions.html",
    # Historical-deletion references (file is described as deleted/superseded
    # in the same prose that names it)
    "data/syntax-reference/english-break-rules.md",  # canon §8 2026-04-19 PM "Layer 1 prose draft deleted"
    "assemble_all.py",  # docs/12 "originally developed during ... the earlier assemble_all.py build system"
    # Session-folder convention filenames (described in CLAUDE.md as a
    # pattern, not actual paths -- they live in gitignored session folders)
    "transcript.md",
    "session-notes.md",
    "session-notes-continuation.md",
    "decisions.md",
    "decisions-continuation.md",
    "pending.md",
}


# Prefix-match skips
SKIP_PREFIXES = (
    "C:/", "c:/", "/",
    "readers-",      # sibling projects
    "atu-method/",   # sibling repo: shared framework, scholarship, memories
    "archive/",
    "private/",      # gitignored session folders, sub-method docs
    # `~/.claude/...` paths — the skills portfolio and the session transcripts.
    # PATH_RE drops the leading `~/.`, so the capture arrives as `claude/...`
    # and the "~" prefix above never matches it. Generalises the one-off
    # SKIP_PATHS entry for claude/projects/.../_named_arcs.md.
    "claude/",
)


# Memory files live external to the repo at
# C:\Users\bibleman\.claude\projects\...\memory\. Bare `feedback_*.md`
# references in canon/handoffs are correct as memory pointers.
MEMORY_FILE_RE = re.compile(r"^feedback_[\w-]+\.md$")

# atu-method m42 (Stan, 2026-11-30): stage folders renamed; a retired name is NEVER reused,
# so a dated record that names the old path can only mean the old folder. Such a reference
# is HISTORICAL - not broken - but only when the same path exists under the new name (a
# truly missing file still fails). Historical references are listed separately, not hidden.
RETIRED_NAMES = {
    "data/text-files/v1-clause/": "legacy-data/text-files/v1-clauses/",
    "data/text-files/v2-adjudicated/": "legacy-data/text-files/v4-editorial/",
    "data/text-files/v2/": "legacy-data/text-files/v5-published/",
    "data/": "legacy-data/",    # the whole folder, 2026-12-19 (Stan); the narrower names above are tried first
}


HISTORICAL: list = []


def historical(ref: str) -> bool:
    rel = ref.replace("\\", "/")
    for old, new in RETIRED_NAMES.items():
        if rel.startswith(old):
            succ = new + rel[len(old):]
            # m42 level 4b: the published book files were renamed *-sb-v2.txt -> *-sb-v5.txt
            if new == "legacy-data/text-files/v5-published/":
                succ = re.sub(r"-sb-v2\.txt$", "-sb-v5.txt", succ)
            return (REPO_ROOT / succ).exists()
    return False


def is_allowed_skip(path_str: str) -> bool:
    if path_str in SKIP_PATHS:
        return True
    if path_str.startswith(SKIP_PREFIXES):
        return True
    if MEMORY_FILE_RE.match(path_str):
        return True
    return False


def resolve(ref: str, source_file: Path) -> Path | None:
    """Try repo-root, source-dir, and SEARCH_SUBDIRS. Return existing path or None."""
    rel = ref.replace("\\", "/")
    # Source-file directory first (relative imports within a doc tree)
    candidate = source_file.parent / rel
    if candidate.exists():
        return candidate
    # Repo root + each candidate subdir
    for sub in SEARCH_SUBDIRS:
        candidate = REPO_ROOT / sub / rel if sub else REPO_ROOT / rel
        if candidate.exists():
            return candidate
    return None


def scan_file(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()

    broken = []
    for i, line in enumerate(lines, start=1):
        for m in PATH_RE.finditer(line):
            ref = m.group(1) or m.group(2) or m.group(3)
            if not ref:
                continue
            if is_allowed_skip(ref):
                continue
            if resolve(ref, path) is not None:
                continue
            if historical(ref):
                HISTORICAL.append(f"{path.relative_to(REPO_ROOT)}:{i}: {ref}")
                continue
            broken.append({
                "file": path.relative_to(REPO_ROOT),
                "line": i,
                "ref": ref,
                "context": line.strip()[:120],
            })
    return broken


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    print("=" * 72)
    print("Doc-pointer integrity validator")
    print("=" * 72)
    print()
    print(f"Scanning {len(SCAN_PATHS)} files for file-path references...")
    print()

    # calibration (m23): a retired name with a live successor is historical; a made-up path
    # under a retired name is not
    assert historical("data/text-files/v2-adjudicated/overrides.json"), "retired-name map broken"
    assert not historical("data/text-files/v2-adjudicated/no-such-file.json"), "retired-name map too loose"

    all_broken = []
    for path in SCAN_PATHS:
        all_broken.extend(scan_file(path))
    if HISTORICAL:
        print(f"Historical references to retired folder names (m42; not broken): {len(HISTORICAL)}")
        for h in HISTORICAL:
            print("    " + h)
        print()

    if not all_broken:
        print(f"Files scanned: {len(SCAN_PATHS)}")
        print("Violations found: 0")
        print()
        print("All file-path references resolve to existing files.")
        return 0

    print(f"Files scanned: {len(SCAN_PATHS)}")
    print(f"Violations found: {len(all_broken)}")
    print()

    by_ref = {}
    for b in all_broken:
        by_ref.setdefault(b["ref"], []).append(b)

    if args.verbose:
        for b in all_broken:
            print(f"[DEVIATION]  {b['file']}:{b['line']} -> {b['ref']}")
            print(f"    {b['context']}")
            print()
    else:
        for ref, bs in by_ref.items():
            print(f"  {ref}: {len(bs)} reference{'s' if len(bs) != 1 else ''}")
            for b in bs[:3]:
                print(f"    {b['file']}:{b['line']}")
            if len(bs) > 3:
                print(f"    ... +{len(bs) - 3} more")
            print()

    print("Each violation is a file-path reference that doesn't resolve.")
    print("Either (a) update to the correct path, OR (b) add to SKIP_PATHS")
    print("if the reference is intentional (external / archive / example).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
