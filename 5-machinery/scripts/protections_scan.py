"""Step provenance A5 / C4 (design v5 A5, v5.1 C4): the protections scan. Every module of the publish chain (env_guard's
closure: publish_edition, parse_repair, the scripts it runs, every local module they import) is imported in a process
of its own, and every module-level container whose members are verse keys is listed at run time - a set built by a
BinOp or grown by a conditional .add is read as it stands, not by literal match. Each must have a row in the committed
table (protections.json), one class each:
  protection           holds a verse or switches a rule off for it - needs a skip:protected / exempt writer
  release              takes a verse back out of a protection (G7_RESOLVES for BP_HELD_NO_G7)
  verdict literal      sets a seam's verdict for the verses it names, either direction - needs a literal writer
  review               decides a review flag or a report only; no line moves
  calibration fixture  read by a calibration or an anchor report only
An entry the scan finds with no row, a row the scan no longer finds, or a row classed dead stops the build; the table is
asserted by hash. Usage: protections_scan.py --inventory <out.json> | --check <inventory.json>"""
import hashlib, importlib, json, re, sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
TABLE = SCRIPTS / "protections.json"
CLASSES = ("protection", "release", "verdict literal", "review", "calibration fixture")
_VK = re.compile(r"[1-4]?[a-z_-]+ \d+:\d+")
_BOOK = re.compile(r"[1-4]?[a-z_-]+")


def vkey(e):
    """a verse key in any shape the chain uses: 'book c:v'; (book, (c, v)); a tuple led by either"""
    if isinstance(e, str):
        return bool(_VK.fullmatch(e))
    if isinstance(e, tuple) and e:
        if vkey(e[0]):
            return True
        return (len(e) >= 2 and isinstance(e[0], str) and bool(_BOOK.fullmatch(e[0])) and isinstance(e[1], tuple)
                and len(e[1]) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in e[1]))
    return False


def verse_keyed(x):
    """True when at least half of a container's members (a dict's keys) are verse keys"""
    if not isinstance(x, (set, frozenset, dict, list, tuple)) or not x:
        return False
    try:
        it = list(x.keys() if isinstance(x, dict) else x)
    except Exception:
        return False
    return sum(1 for e in it if vkey(e)) * 2 >= len(it)


def inventory(modules):
    """{"module.NAME": {"type": ..., "n": members}} over the loaded modules' module-level containers"""
    out = {}
    for m, mod in sorted(modules.items()):
        for n, x in vars(mod).items():
            if not n.startswith("__") and verse_keyed(x):
                out[f"{m}.{n}"] = {"type": type(x).__name__, "n": len(x)}
    return out


def load_table(path=TABLE):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def table_hash(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def check(inv, table):
    """[] when the inventory and the table agree, else what stops the build: unclassified entries, vanished rows, a class
    outside CLASSES (dead included), and the table's hash against the one it records"""
    rows, bad = table["rows"], []
    un = sorted(set(inv) - set(rows))
    gone = sorted(set(rows) - set(inv))
    odd = sorted(k for k, r in rows.items() if r.get("class") not in CLASSES)
    if un:
        bad.append(f"{len(un)} verse-keyed list(s) with no row in protections.json: {', '.join(un[:5])}")
    if gone:
        bad.append(f"{len(gone)} row(s) the scan no longer finds: {', '.join(gone[:5])}")
    if odd:
        bad.append(f"{len(odd)} row(s) whose class is not one of {CLASSES} (a dead list is deleted, not classed): "
                   f"{', '.join(odd[:5])}")
    if table.get("hash") != table_hash(rows):
        bad.append("protections.json's rows do not match its recorded hash (rewrite it with --write-hash after review)")
    return bad


def tally(table):
    t = {}
    for r in table["rows"].values():
        t[r["class"]] = t.get(r["class"], 0) + 1
    return dict(sorted(t.items()))


def _calibrate():
    """m23: must-find - a planted module's 'book c:v' set, its (book, (c, v)) set, its (verse, band) set and its
    verse-keyed dict; must-not - a set of words and an empty set; check must name an unclassified entry, a vanished row,
    a dead row and a stale hash, and pass an agreeing table"""
    import types
    m = types.ModuleType("planted")
    m.HELD = {"alma 7:16", "mosiah 2:1"}
    m.TUPLE = {("mosiah", (26, 17))}
    m.BAND = {("alma 7:16", "oral")}
    m.DICT = {"ether 3:4": "why"}
    m.WORDS = {"and", "but"}
    m.EMPTY = set()
    inv = inventory({"planted": m})
    assert set(inv) == {"planted.HELD", "planted.TUPLE", "planted.BAND", "planted.DICT"}, f"calibration: scan ({sorted(inv)})"
    rows = {k: {"class": "protection"} for k in inv}
    good = {"rows": rows, "hash": table_hash(rows)}
    assert check(inv, good) == [], f"calibration: an agreeing table must pass ({check(inv, good)})"
    for name, t, want in (("unclassified", {"rows": {k: v for k, v in rows.items() if k != "planted.HELD"}}, "no row"),
                          ("vanished", {"rows": dict(rows, **{"planted.GONE": {"class": "review"}})}, "no longer finds"),
                          ("dead", {"rows": dict(rows, **{"planted.HELD": {"class": "dead"}})}, "class is not one")):
        t["hash"] = table_hash(t["rows"])
        assert any(want in b for b in check(inv, t)), f"calibration: check must name the {name} entry"
    assert any("hash" in b for b in check(inv, {"rows": rows, "hash": "0" * 64})), "calibration: a stale hash must be named"


def chain_modules():
    """import every module of the publish chain (env_guard's closure) in this process"""
    sys.path.insert(0, str(SCRIPTS))
    import env_guard
    out = {}
    for m in sorted(env_guard.modules(env_guard.roots())):
        if m in ("env_guard", "protections_scan"):
            continue
        out[m] = importlib.import_module(m)
    return out


if __name__ == "__main__":
    _calibrate()
    if sys.argv[1:2] == ["--inventory"]:
        inv = inventory(chain_modules())
        Path(sys.argv[2]).write_text(json.dumps(inv, sort_keys=True, indent=0), encoding="utf-8")
        print(f"protections scan: {len(inv)} verse-keyed lists in the chain's modules")
    elif sys.argv[1:2] == ["--check"]:
        bad = check(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), load_table())
        print("\n".join(bad) or f"protections scan: every list classified ({tally(load_table())})")
        sys.exit(1 if bad else 0)
    elif sys.argv[1:2] == ["--write-hash"]:
        t = load_table()
        t["hash"] = table_hash(t["rows"])
        TABLE.write_text(json.dumps(t, sort_keys=True, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"protections.json: hash written over {len(t['rows'])} rows ({tally(t)})")
