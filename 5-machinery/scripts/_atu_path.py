"""Make the `atu_method` package importable without a PYTHONPATH, so a stamped query replays from a clean shell.

Import this BEFORE anything that imports bofm_generate. It looks for the sibling checkout ../atu-method (override:
the ATU_METHOD_DIR environment variable); if neither exists it stops with the exact instruction."""
import importlib.util, os, sys
from pathlib import Path

if importlib.util.find_spec("atu_method") is None:
    cand = Path(os.environ.get("ATU_METHOD_DIR", "")) if os.environ.get("ATU_METHOD_DIR") else Path(__file__).resolve().parents[3] / "atu-method"
    if (cand / "atu_method").is_dir():
        sys.path.insert(0, str(cand))
    else:
        raise SystemExit(f"atu_method package not found. Check out atu-method next to this repo ({cand}) or set "
                         "ATU_METHOD_DIR to its folder (or set PYTHONPATH to it), then re-run.")
