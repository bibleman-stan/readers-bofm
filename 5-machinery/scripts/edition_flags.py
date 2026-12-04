"""The switches the published edition ships with - ONE committed file (edition-flags.json), read by the engine at
import time as its defaults. Shipping a switch = adding it there (Stan 2026-12-03: ship cleared work in small
increments, never one combined republish). An explicit environment variable still overrides a listed value, so a
measurement can switch a shipped flag off (SEAM_X=0) or try an unshipped one; the publish refuses such overrides.

    import edition_flags; edition_flags.apply()        # before any os.environ.get("SEAM_...")
"""
import json, os
from pathlib import Path

FILE = Path(__file__).resolve().parent / "edition-flags.json"


def load():
    return json.loads(FILE.read_text(encoding="utf-8"))["flags"] if FILE.exists() else {}


def apply():
    """Set every shipped flag as the default; an explicit environment value wins. Returns {name: value} applied."""
    done = {}
    for k, v in load().items():
        if k not in os.environ:
            os.environ[k] = str(v)
            done[k] = str(v)
    return done


def overrides():
    """Shipped flags the environment overrides with another value (the publish refuses these)."""
    return {k: os.environ[k] for k, v in load().items() if k in os.environ and os.environ[k] != str(v)}
