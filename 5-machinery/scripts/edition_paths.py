"""Where the two editions live (publication (b), gold study; design r4, atu-method's lenses 2026-12-14).

  PREGOLD    legacy-data/text-files/v5-pregold: today's pipeline - engine, pins, holds and ruled steps on every verse. Everything
             that measures, gates, calibrates or feeds the engine reads this (gold_wall.py enforces it).
  PUBLISHED  legacy-data/text-files/v5-published: the reader's edition - pre-gold with Stan's frozen gold lines laid over it last
             (gold_layer.py). Read only by publish_edition (which writes it), build_book.py, live_check.py and sync_v6.py.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PREGOLD = REPO / "legacy-data/text-files/v5-pregold"
PUBLISHED = REPO / "legacy-data/text-files/v5-published"
GOLD_JSON = REPO / "6-stan-edits/gold/gold.json"


def pregold_dir():
    return PREGOLD


def published_dir():
    return PUBLISHED


def pregold_of(path):
    """booklist.txt names each book's file in the reader's edition (build_book reads it); the same file in pre-gold."""
    return str(path).replace("v5-" + "published", "v5-pregold")


def pregold_at(rev):
    """The pre-gold folder (repo-relative) to read at a git revision: v5-pregold where the revision has it; before
    publication (b) the reader's edition had no gold, so v5-published is the same text there."""
    import subprocess
    # revisions before 2026-12-19 have these folders under data/, later ones under legacy-data/
    for root in ("legacy-data", "data"):
        if subprocess.run(["git", "cat-file", "-e", f"{rev}:{root}/text-files/v5-pregold"], cwd=REPO,
                          capture_output=True).returncode == 0:
            return f"{root}/text-files/v5-pregold"
    old = "data" if subprocess.run(["git", "cat-file", "-e", f"{rev}:data/text-files"], cwd=REPO,
                                   capture_output=True).returncode == 0 else "legacy-data"
    return f"{old}/text-files/v5-" + "published"
