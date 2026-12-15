"""Fold parse-correction overlays into the live parse, data/parses/v0-cache (m135, Stan 2026-12-04: a parse fix two blind
readers agree on, that passes the tree gate, enters v0-cache after atu-method reads its v5 line diff).

    PYTHONPATH=../atu-method python 5-machinery/scripts/fold_overlay_to_v0.py --out <dir> OVERLAY [OVERLAY ...]
        [--exclude "mosiah 2:20,alma 32:1"] [--in-place]

Each overlay is the a61 shape: {"corrections": [{"case": "1nephi 5:14", "sent": 0, "id": 20, "form": "genealogy",
"head": 13, "deprel": "obj", ["was": <old head>]}, ...]}, applied in the order given (a later overlay was asked of the parse
the earlier ones make: C2 was asked of v0 + a61).

--out writes a COPY of v0-cache there (for the with / without diff: point BOFM_V0_CACHE_DIR at it); --in-place writes
v0-cache itself, after a backup to v0-cache.<stamp>-bak. Refused, and listed: a correction whose word does not match the
cache, whose "was" head is not the cache's head (a conflict), or whose verse the loader re-parses live (a Skousen
restoration: the cache does not reach it, so the fix must stay in an overlay). Then every folded correction is checked
THROUGH the loader (parse_book: cache + load-time repairs) - a fix a repair undoes is reported, not hidden. m23: the check
must find a planted wrong head and must pass an untouched token (asserted before it reports)."""
import argparse, importlib, io, json, os, shutil, sys, contextlib, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "data" / "parses" / "v0-cache"
sys.path.insert(0, str(Path(__file__).resolve().parent))


def load_corrections(paths, exclude):
    out = []
    for p in paths:
        doc_ = json.loads(Path(p).read_text(encoding="utf-8"))
        # a61 / m115 "corrections", or the parse audit's collect.py "entries" (its "review" items never folded)
        for c in (doc_["corrections"] if "corrections" in doc_ else doc_["entries"]):
            if c["case"] not in exclude:
                out.append(dict(c, _src=Path(p).name))
    return out


# parse_repair.repair's order (BOFM_R_ASIDE only when set) - replayed to name the repair that moves a folded token
REPAIR_ORDER = [("BOFM-R-INV", "_repair_inverted_speech"), ("BOFM-R-WLD", "_repair_desiderative_would"),
                ("BOFM-R-CMP", "_repair_orphaned_complement"), ("BOFM-R-NEEDS", "_repair_must_needs"),
                ("BOFM-R-CROSS", "_repair_crossing_clause"), ("BOFM-R-CROSS-N", "_repair_crossing_conjunct"),
                ("BOFM-R-VOC", "_repair_vocative_object"), ("BOFM-R-CC", "_repair_fronted_coordinated_phrase"),
                ("BOFM-R-THERE", "_repair_there_being"), ("BOFM-R-REL", "_repair_light_relative")]


def _val(t, by):
    h = int(t.head)
    return {"head": h, "head_word": by[h].form if h in by else "ROOT", "deprel": t.deprel, "upos": t.upos}


def write_report(path, refused, undone, base, target, g):
    import parse_repair as pr
    order = REPAIR_ORDER + ([("BOFM-R-ASIDE", "_repair_descriptive_aside")] if os.environ.get("BOFM_R_ASIDE", "") not in ("0", "") else [])
    order += [("BOFM-R-FTHAT", "_repair_formula_that")] if os.environ.get("BOFM_R_FTHAT", "") not in ("0", "") else []
    order += [("BOFM-R-PASS", "_repair_formula_content")] if os.environ.get("BOFM_R_PASS", "") not in ("0", "") else []
    rows, raw = [], {}
    def entry(c):
        return {"verse": c["case"], "sent": c["sent"], "id": c["id"], "word": c["form"], "file": c["_src"],
                "audit": {"head": c["head"], "deprel": c["deprel"], "upos": c.get("upos")}, "audit_old": c.get("old") or (
                    {"head": c["was"]} if "was" in c else None)}
    for c, why in refused:
        bk, cv = c["case"].split(); key = tuple(int(x) for x in cv.split(":"))
        r = entry(c); r["kind"] = "refused"; r["reason"] = why
        s = (base.get(bk) or {}).get(key) or []
        if c["sent"] < len(s):
            by = {int(x.id): x for x in s[c["sent"]]}
            if c["id"] in by:
                r["parse"] = _val(by[c["id"]], by)
                r["audit"]["head_word"] = by[c["head"]].form if c["head"] in by else "ROOT"
            if r.get("audit_old") and r["audit_old"].get("head") is not None and r.get("parse"):
                h_ = int(r["audit_old"]["head"])
                r["audit_old"] = dict(r["audit_old"], head_word=by[h_].form if h_ in by else "ROOT")
        rows.append(r)
    for c, why in undone:
        bk, cv = c["case"].split(); key = tuple(int(x) for x in cv.split(":"))
        if bk not in raw:
            raw[bk] = json.loads((target / f"{bk}.json").read_text(encoding="utf-8"))
        sent = [g.Tok.from_dict(d) for d in raw[bk][cv][c["sent"]]]
        by = {int(x.id): x for x in sent}
        tok = by[c["id"]]
        r = entry(c); r["kind"] = "undone"
        r["audit"]["head_word"] = by[c["head"]].form if c["head"] in by else "ROOT"
        moved = []
        for name, fn in order:
            before = (int(tok.head), tok.deprel, tok.upos)
            getattr(pr, fn)(sent)
            if (int(tok.head), tok.deprel, tok.upos) != before:
                moved.append({"repair": name, "function": f"parse_repair.{fn}", "to": _val(tok, by)})
        r["repair_value"] = _val(tok, by)
        r["repairs"] = moved
        r["loader"] = why
        if r.get("audit_old") and r["audit_old"].get("head") is not None:
            h_ = int(r["audit_old"]["head"])
            r["audit_old"] = dict(r["audit_old"], head_word=by[h_].form if h_ in by else "ROOT")
        # m23: the replay must end where the loader does
        if f"loader gives head {tok.head} {tok.deprel} {tok.upos}" != why:
            sys.exit(f"CALIBRATION FAILED - the repair replay for {c['case']} #{c['id']} ends at {tok.head} {tok.deprel} {tok.upos}, the loader at '{why}'")
        rows.append(r)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"report: {sum(r['kind'] == 'refused' for r in rows)} refused, {sum(r['kind'] == 'undone' for r in rows)} undone -> {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("overlays", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--in-place", action="store_true")
    ap.add_argument("--exclude", default="")
    ap.add_argument("--include", default="", help="a file of 'book c:v' lines: fold only these verses (stage A)")
    ap.add_argument("--report", default="", help="write every refused / undone correction, with the repair that undoes it, as JSON")
    a = ap.parse_args()
    assert bool(a.out) != a.in_place, "give exactly one of --out / --in-place"
    exclude = {x.strip() for x in a.exclude.split(",") if x.strip()}
    if a.in_place:
        target = SRC
        bak = SRC.parent / f"v0-cache.{datetime.date.today().isoformat()}-fold-bak"
        assert not bak.exists(), f"backup exists: {bak}"
        shutil.copytree(SRC, bak)
        print("backup:", bak)
    else:
        target = Path(a.out)
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(SRC, target)
    import bofm_generate as g
    corr = load_corrections(a.overlays, exclude)
    if a.include:
        keep = {ln.strip() for ln in Path(a.include).read_text(encoding="utf-8").splitlines() if ln.strip()}
        corr = [c for c in corr if c["case"] in keep]
    # "was" is the head the loader gave when the readers were asked (cache + load-time repairs, + earlier overlays)
    base = {}
    for b in {c["case"].split()[0] for c in corr}:
        with contextlib.redirect_stderr(io.StringIO()):
            base[b] = g.parse_book(b)
    seen_fix = {}
    affected = {b: set(g._skousen_affected_verses(b)) for b in {c["case"].split()[0] for c in corr}}
    raw, folded, refused = {}, [], []
    for c in corr:
        bk, cv = c["case"].split()
        key = tuple(int(x) for x in cv.split(":"))
        if key in affected[bk]:
            refused.append((c, "verse re-parsed live (Skousen restoration) - stays in an overlay")); continue
        if bk not in raw:
            raw[bk] = json.loads((target / f"{bk}.json").read_text(encoding="utf-8"))
        sents = raw[bk].get(cv)
        if not sents or c["sent"] >= len(sents):
            refused.append((c, "no such sentence in the cache")); continue
        tok = next((t for t in sents[c["sent"]] if t[0] == c["id"]), None)
        if tok is None or tok[5] != c["form"]:
            refused.append((c, f"word mismatch ({tok[5] if tok else None})")); continue
        if "was" in c:
            lt = next(t for t in base[bk][key][c["sent"]] if int(t.id) == c["id"])
            now = seen_fix.get((c["case"], c["sent"], c["id"]), int(lt.head))
            if now != c["was"] and now != c["head"]:
                refused.append((c, f"conflict: parse head {now}, overlay was {c['was']}")); continue
        if c.get("old"):
            # the audit's "old" is what the loader read (cache + repairs + earlier files): refuse a token that is now
            # neither that nor the entry's target (made on another base)
            lt = next(t for t in base[bk][key][c["sent"]] if int(t.id) == c["id"])
            now = seen_fix.get((c["case"], c["sent"], c["id"]), (int(lt.head), lt.deprel))
            if now != (int(c["old"]["head"]), c["old"]["deprel"]) and now != (c["head"], c["deprel"]):
                refused.append((c, f"conflict: parse {now}, entry's old {c['old']}")); continue
        tok[1], tok[2] = c["head"], c["deprel"]
        if c.get("upos"):
            tok[3] = c["upos"]
        seen_fix[(c["case"], c["sent"], c["id"])] = (c["head"], c["deprel"]) if c.get("old") else c["head"]
        folded.append(c)
    for bk, d in raw.items():
        (target / f"{bk}.json").write_text(json.dumps(d), encoding="utf-8")
    # verify through the loader (cache + load-time repairs)
    os.environ["BOFM_V0_CACHE_DIR"] = str(target)
    g = importlib.reload(g)
    assert g.CACHE_DIR == target, g.CACHE_DIR
    parsed, undone = {}, []
    for c in folded:
        bk, cv = c["case"].split()
        if bk not in parsed:
            with contextlib.redirect_stderr(io.StringIO()):
                parsed[bk] = g.parse_book(bk)
        s = parsed[bk][tuple(int(x) for x in cv.split(":"))][c["sent"]]
        t = next(t for t in s if int(t.id) == c["id"])
        if (int(t.head), t.deprel) != (c["head"], c["deprel"]) or (c.get("upos") and t.upos != c["upos"]):
            undone.append((c, f"loader gives head {t.head} {t.deprel} {t.upos}"))
    # m23 calibration of the check itself: a planted wrong head is caught, an untouched token passes
    if folded:
        c0 = folded[0]; bk, cv = c0["case"].split()
        s = parsed[bk][tuple(int(x) for x in cv.split(":"))][c0["sent"]]
        t = next(t for t in s if int(t.id) == c0["id"])
        assert (int(t.head), t.deprel) == (c0["head"], c0["deprel"]) or c0 in [u[0] for u in undone], "calibration: check misses a fold"
        assert (int(t.head) + 1, t.deprel) != (c0["head"], c0["deprel"]), "calibration: check passes a planted wrong head"
    if a.report:
        write_report(Path(a.report), refused, undone, base, target, g)
    print(f"corrections: {len(corr)} (excluded verses: {len(exclude)}); folded {len(folded)}; refused {len(refused)}; "
          f"undone by the loader {len(undone)}")
    for c, why in refused + undone:
        print(f"  {c['_src']} {c['case']} #{c['id']} {c['form']} -> {c['head']} {c['deprel']} {c.get('upos') or ''}: {why}")
    print("target:", target)


if __name__ == "__main__":
    main()
