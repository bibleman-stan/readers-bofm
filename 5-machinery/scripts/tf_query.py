#!/usr/bin/env python3
"""Run a Text-Fabric search so the result carries its provenance tuple (query, parse version, TF version, input commit).

    .venv python 5-machinery/scripts/tf_query.py run    <query-file> <result.json> [--version 1.0] --features f1,f2,...
    .venv python 5-machinery/scripts/tf_query.py replay <result.json>

A result without the full header is invalid. `replay` refuses if the dataset on disk no longer matches the
manifest hash the result recorded (and says which input moved), or if the installed Text-Fabric differs.
Result files hold the header, the row count and a hash of the sorted rows -- NOT verse keys -- so a result that
touches private material can be kept where its owner chooses; write it to a private folder for any private query.
"""
import argparse, datetime, hashlib, json, sys
from importlib import metadata
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
from tf.fabric import Fabric

REPO = Path(__file__).resolve().parent.parent.parent
TF_DIR = REPO / "data" / "tf"
HEADER = ("query", "query_sha256", "parse_version", "tf_version", "tf_dataset_version", "input_commit",
          "run_date", "manifest_sha256", "row_count", "features", "feature_status")


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def search(version, query, features):
    api = Fabric(locations=str(TF_DIR), modules=version, silent="deep").load(" ".join(features), silent="deep")
    if api is False:
        raise SystemExit("dataset did not load")
    rows = sorted(tuple(r) for r in api.S.search(query))
    return rows


def run(version, query_file, out, features):
    mf = TF_DIR / version / "MANIFEST.json"
    if not mf.exists():
        raise SystemExit(f"no MANIFEST.json in data/tf/{version}: refusing (a result needs the dataset's provenance)")
    man = json.loads(mf.read_text(encoding="utf-8"))
    if not str(man.get("verified", "")).startswith("tf_calibration:"):
        raise SystemExit("dataset manifest is not marked verified by tf_calibration: refusing")
    query = Path(query_file).read_text(encoding="utf-8")
    rows = search(version, query, features)
    # stage A features are all parse-derived; a later stage-B feature would put its <f>_status here
    status = {f: man.get("feature_status", {}).get(f, "stage-A") for f in features}
    res = {
        "query": query, "query_sha256": _sha(query.encode()),
        "parse_version": man["parse_version"], "tf_version": metadata.version("text-fabric"),
        "tf_dataset_version": version, "input_commit": man["input_commit"],
        "run_date": datetime.date.today().isoformat(), "manifest_sha256": _sha(mf.read_bytes()),
        "row_count": len(rows), "features": features, "feature_status": status,
        "rows_sha256": _sha(json.dumps(rows).encode()),
    }
    missing = [k for k in HEADER if res.get(k) in (None, "")]
    if missing:
        raise SystemExit(f"invalid result, header fields missing: {missing}")
    Path(out).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(rows)} rows -> {out}")
    return res


def replay(result_file):
    res = json.loads(Path(result_file).read_text(encoding="utf-8"))
    missing = [k for k in HEADER if res.get(k) in (None, "")]
    if missing:
        raise SystemExit(f"REFUSED: result lacks header fields {missing}")
    version = res["tf_dataset_version"]
    mf = TF_DIR / version / "MANIFEST.json"
    if _sha(mf.read_bytes()) != res["manifest_sha256"]:
        raise SystemExit("REFUSED: the dataset manifest on disk differs from the one the result recorded "
                         "(the parse, lemma table, v5 files or builder moved); rebuild the old dataset or re-run the query")
    if metadata.version("text-fabric") != res["tf_version"]:
        raise SystemExit(f"REFUSED: Text-Fabric is {metadata.version('text-fabric')}, the result was run on {res['tf_version']}")
    if _sha(res["query"].encode()) != res["query_sha256"]:
        raise SystemExit("REFUSED: the stored query text does not match its hash")
    rows = search(version, res["query"], res["features"])
    ok = len(rows) == res["row_count"] and _sha(json.dumps(rows).encode()) == res["rows_sha256"]
    print("REPLAY " + ("OK" if ok else f"MISMATCH ({len(rows)} rows now, {res['row_count']} recorded)"))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("query_file"); r.add_argument("out"); r.add_argument("--version", default="1.0")
    r.add_argument("--features", required=True)
    p = sub.add_parser("replay"); p.add_argument("result")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.version, a.query_file, a.out, a.features.split(","))
    else:
        sys.exit(replay(a.result))
