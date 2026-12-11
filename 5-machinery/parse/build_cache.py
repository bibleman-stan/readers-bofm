"""The parse cache (data/parses/v0-cache/) is a build product: the 2026-06 base parse, as committed at 45278ed, plus the
corrections in ledger.jsonl, applied in order.

    python 5-machinery/parse/build_cache.py            # check: rebuild in memory and compare with the cache
    python 5-machinery/parse/build_cache.py --write    # write the rebuilt cache

A correction goes into the cache by appending a record to ledger.jsonl and running --write, never by editing a cache
file. Record kinds, one JSON object per line, each naming its step and verse ("book c:v"):
  set      [[sentence, token, field, old, new], ...]   fields 0-4 are id, head, deprel, upos, lemma; old must match
  verse    the first five fields of every token, where sentences were split or merged (old_lengths must match)
  replace  every field of every token (words and offsets included), where the verse's text itself changed

The ledger's first 22 steps were mined from this repo's history (atu-nlp-wiki admin/parse-sweep-2026-12-10/replay/).
Calibrated on every run: a planted difference must be found, and a record whose old value does not match must refuse."""
import copy, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LEDGER = HERE / "ledger.jsonl"
CACHE = REPO / "data/parses/v0-cache"
BASE = "45278ed"


def books():
    return sorted(p.stem for p in CACHE.glob("*.json"))


def base():
    out = {}
    for b in books():
        raw = subprocess.run(["git", "show", f"{BASE}:data/parses/v0-cache/{b}.json"], cwd=REPO, capture_output=True,
                             check=True).stdout
        out[b] = json.loads(raw.decode("utf-8"))
    return out


def apply(cache, record):
    book, cv = record["ref"].split()
    sents = cache[book][cv]
    where = f"{record['step']} {record['ref']}"
    if "set" in record:
        for s, t, field, old, new in record["set"]:
            if sents[s][t][field] != old:
                raise ValueError(f"ledger conflict {where} s{s} t{t} field {field}: {sents[s][t][field]!r} != {old!r}")
            sents[s][t][field] = new
    elif "replace" in record:
        cache[book][cv] = copy.deepcopy(record["replace"])
    else:
        if [len(x) for x in sents] != record["old_lengths"]:
            raise ValueError(f"ledger conflict {where}: segmentation")
        words = iter([t[5:] for x in sents for t in x])
        cache[book][cv] = [[t + next(words) for t in x] for x in record["verse"]]


def build():
    cache = base()
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if line.strip():
            apply(cache, json.loads(line))
    return cache


def dumps(book):
    return json.dumps(book)


def differing(built):
    """[(book, verse)] where the cache on disk is not the built one"""
    out = []
    for b in books():
        disk = json.loads((CACHE / f"{b}.json").read_text(encoding="utf-8"))
        out += [(b, cv) for cv in sorted(set(disk) | set(built[b])) if disk.get(cv) != built[b].get(cv)]
    return out


def calibrate(built):
    planted = copy.deepcopy(built)
    planted["enos"]["1:1"][0][0][2] = "PLANTED"
    assert ("enos", "1:1") in differing(planted), "calibration: a planted difference is not found"
    bad = {"step": "plant", "ref": "enos 1:1", "set": [[0, 0, 2, "NOT-THE-OLD-VALUE", "x"]]}
    try:
        apply(copy.deepcopy(built), bad)
    except ValueError:
        return
    raise AssertionError("calibration: a record whose old value does not match was applied")


def main():
    built = build()
    calibrate(built)
    if "--write" in sys.argv:
        for b in books():
            (CACHE / f"{b}.json").write_text(dumps(built[b]), encoding="utf-8")
    different = differing(built)
    if different:
        print(f"parse cache: {len(different)} verses differ from base + ledger, e.g. {different[:5]}")
        sys.exit(1)
    print(f"parse cache: equals base + ledger in all {len(books())} books")


if __name__ == "__main__":
    main()
