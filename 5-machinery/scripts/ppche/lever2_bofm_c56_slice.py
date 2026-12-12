"""Blind judging slice for the C5 / C6a run (atu-method protocol note, m169 / m170): draws, key, one self-contained HTML page per sitting.

    python lever2_bofm_c56_slice.py build <run-dir>

Everything is written to <run-dir>.parent / "slice" (the private evidence folder): key files (id -> side, set, cell; the page never holds them),
the drawn id lists, one offline page per sitting, and a hashes file. Output that leaves the folder is counts only. No verse key, no cell name and
no reader or parse label is written into a page. The sentence is the public-domain text exactly as the readers saw it (punctuation removed).
"""
import sys, os, re, json, math, random, hashlib, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "parse"))
import bofm_c56_guard as g                      # noqa: E402
import lever2_bofm_c56_pilot as P               # noqa: E402

SEED = "slice-2026-12-12"
TEMPLATE = HERE / "bofm_c56_judge_page.html"

SET_SPEC = {
    "C6a": {"id": "C6a", "title": "Sitting 1", "judged": 100, "control": 40, "cells": ("complement-that", "complement-wh", "relative-that", "relative-wh")},
    "C5": {"id": "C5", "title": "Sitting 2", "judged": None, "control": 40, "cells": ("complement-fin", "complement-inf", "purpose-fin", "purpose-inf")},
}

# plain-language card for every value the pages can show; (label, what it means, the one-line written test)
CARDS = {
    "C6a": {
        "relative": ("Relative clause on a noun", "It says which one is meant, or adds something about the noun just before it.",
                     "Test: the clause has a gap where that noun belongs; put the noun back in the gap and it reads as a whole sentence."),
        "free": ("Free relative (a noun of its own)", "It stands in for a noun itself, with no noun before it: \"whoever ...\", \"what ...\", \"that which ...\".",
                 "Test: you can swap the whole clause for \"the one who ...\" or \"the thing that ...\" and the sentence still works."),
        "cleft": ("Cleft (\"it is ... that ...\")", "The sentence is built \"it was X that ...\", pointing at X.",
                  "Test: drop \"it was\" and \"that\" and X can sit in the clause as a plain statement."),
        "complement": ("Content clause (what is said, thought or asked)", "It reports what someone says, thinks, knows or asks; it is a whole statement with nothing missing inside it.",
                       "Test: there is no gap inside the clause, and \"the fact that\" or \"this: that\" could stand in front of it."),
    },
    "C5": {
        "purpose": ("Purpose (why it is done)", "It says why the action is done: \"in order to ...\".",
                    "Test: you can put \"in order\" in front of it and the meaning stays the same."),
        "complement": ("Complement (what the word needs)", "It is what the word before it itself needs or reports; the sentence feels unfinished without it.",
                       "Test: take it away and the word before it is left hanging, and \"in order\" does not fit."),
    },
}


def largest_remainder(total, weights):
    s = sum(weights.values())
    raw = {k: total * v / s for k, v in weights.items()}
    base = {k: int(math.floor(x)) for k, x in raw.items()}
    left = total - sum(base.values())
    for k in sorted(raw, key=lambda k: (-(raw[k] - base[k]), k))[:left]:
        base[k] += 1
    return base


def group_of(q):
    return q["cell"] if q["lane"] == "main" else q["lane"]


def words_of(S, q):
    """[(word, flag)]: flag 0 plain, 1 inside the focal clause, 2 the clause's opening word. Same words and order as q['text'] (checked)."""
    STRIP = P.libs()["lt"].STRIP
    mark = set(q["mark"])
    out = []
    for t in S:
        w = STRIP(t["norm"] if "norm" in t else t["form"])
        if not w:
            continue
        flag = 2 if t["id"] in mark else (1 if q["lo"] <= t["id"] <= q["hi"] else 0)
        out.append([w, flag])
    return out


def build(run):
    P.preflight(run)
    L = P.libs(); lt = L["lt"]
    out = run.parent / "slice"
    out.mkdir(exist_ok=True)
    qs = [q for s in ("pilot", "full") for q in json.loads((run / f"{s}-questions.json").read_text(encoding="utf-8")) if q["set"] != "cal"]
    ans = P.answers_of(run, tuple(f"{k}-{s}" for s in ("p", "f") for k in ("C5", "C6a")))
    idmap = json.loads((run / "idmap.json").read_text(encoding="utf-8"))
    bd = json.loads((run / "audit-questions.json").read_text(encoding="utf-8"))            # the 265 both-differ items, each with reader_value
    assert len(bd) == 265
    judged_pool = collections.defaultdict(list); control_pool = collections.defaultdict(list)
    for q in bd:
        judged_pool[q["class"]].append(q)
    for q in qs:
        if q["lane"] != "main":
            continue
        v = P._reader_outcome(q, ans)
        if v is not None and v == q["stanza"]:
            control_pool[q["class"]].append(q)
    # the decoy for a control item: the modal reader value among that cell's both-differ items, else the class's, never the parse's own value
    modal_cell = collections.defaultdict(collections.Counter); modal_cls = collections.defaultdict(collections.Counter)
    for q in bd:
        modal_cell[(q["class"], group_of(q))][q["reader_value"]] += 1; modal_cls[q["class"]][q["reader_value"]] += 1

    def decoy(q):
        if q["class"] == "C5":
            return "complement" if q["stanza"] == "purpose" else "purpose"
        for cnt in (modal_cell[(q["class"], group_of(q))], modal_cls[q["class"]]):
            for val, _ in cnt.most_common():
                if val != q["stanza"]:
                    return val
        raise ValueError("no decoy value")

    chosen = {}
    for cls, spec in SET_SPEC.items():
        pool = judged_pool[cls]
        by = collections.defaultdict(list)
        for q in pool:
            by[group_of(q)].append(q)
        if spec["judged"] is None:
            take = {k: len(v) for k, v in by.items()}
        else:
            keep = {k: len(v) for k, v in by.items() if k in ("relative-wh", "complement-that")}
            rest = {k: len(v) for k, v in by.items() if k not in keep}
            take = dict(keep, **largest_remainder(spec["judged"] - sum(keep.values()), rest))
        judged = []
        for k, v in sorted(by.items()):
            lst = sorted(v, key=lambda q: q["id"]); random.Random(f"{SEED}|judged|{cls}|{k}").shuffle(lst)
            judged += lst[:take[k]]
        # control: equal across the four main cells, a cell with fewer takes all it has and the rest is shared
        cp = collections.defaultdict(list)
        for q in control_pool[cls]:
            cp[q["cell"]].append(q)
        share = P.equal_shares(spec["control"], {c: len(cp[c]) for c in spec["cells"]})
        control = []
        for c in spec["cells"]:
            lst = sorted(cp[c], key=lambda q: q["id"]); random.Random(f"{SEED}|control|{cls}|{c}").shuffle(lst)
            control += lst[:share[c]]
        chosen[cls] = (judged, control, take, share)

    need = {q["id"] for cls in chosen for part in chosen[cls][:2] for q in part}
    needvk = {"|".join(idmap[i].split("|")[:4]) for i in need}
    bykey = {}
    for book, ch, v, si, toks in lt.iter_bofm_sentences():
        key = f"{book}|{ch}|{v}|{si}"
        if key in needvk:
            bykey[key] = toks
    assert needvk <= set(bykey), "a sentence of the draw was not found in the parse"
    hashes = []; report = {}
    for cls, spec in SET_SPEC.items():
        judged, control, take, share = chosen[cls]
        items = []; key = {}; nofocal = 0
        for q, kind in [(q, "judged") for q in judged] + [(q, "control") for q in control]:
            vk = "|".join(idmap[q["id"]].split("|")[:4])
            S = L["d"].view(bykey[vk])
            ws = words_of(S, q)
            if " ".join(("[" + w + "]") if f == 2 else w for w, f in ws) != q["text"]:
                nofocal += 1
                ws = [[w, 2 if (w.startswith("[") and w.endswith("]")) else 0] for w in q["text"].split()]
                ws = [[w.strip("[]"), f] for w, f in ws]
            reader_val = q["reader_value"] if kind == "judged" else decoy(q)
            rnd = random.Random(f"{SEED}|ab|{q['id']}")
            parse_is_a = rnd.random() < 0.5
            a_val, b_val = (q["stanza"], reader_val) if parse_is_a else (reader_val, q["stanza"])
            assert a_val != b_val
            items.append({"id": q["id"], "w": ws, "a": a_val, "b": b_val})
            key[q["id"]] = {"class": cls, "kind": kind, "cell": group_of(q), "parse": q["stanza"], "reader": reader_val, "reader_side": "B" if parse_is_a else "A"}
        random.Random(f"{SEED}|order|{cls}").shuffle(items)
        for it in items:                                          # the page gets the item's two candidate cards, never which is whose
            it["a"] = list(CARDS[cls][it["a"]]); it["b"] = list(CARDS[cls][it["b"]])
        key_path = out / f"key-{cls}.json"
        key_path.write_text(json.dumps({"seed": SEED, "class": cls, "items": key}, indent=1, ensure_ascii=False), encoding="utf-8")
        page = TEMPLATE.read_text(encoding="utf-8")
        data = {"setId": f"{cls}-{SEED}", "title": spec["title"], "items": items, "cheat": [[CARDS[cls][v][0], CARDS[cls][v][1], CARDS[cls][v][2]] for v in CARDS[cls]]}
        page = page.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
        assert "/*__DATA__*/" not in page
        page_path = out / f"judge-{cls}.html"
        page_path.write_text(page, encoding="utf-8")
        (out / f"drawn-{cls}.json").write_text(json.dumps({"judged": [q["id"] for q in judged], "control": [q["id"] for q in control]}, indent=1), encoding="utf-8")
        hashes.append(f"{cls} key sha256 {P.sha(key_path)}")
        hashes.append(f"{cls} drawn-list sha256 {P.sha(out / f'drawn-{cls}.json')}")
        hashes.append(f"{cls} page sha256 {P.sha(page_path)}")
        cnt = collections.Counter((v["kind"], v["cell"]) for v in key.values())
        report[cls] = {"items": len(items), "judged": len(judged), "control": len(control), "per_cell": {f"{k[0]}_{k[1]}": n for k, n in sorted(cnt.items())},
                       "side_reader_is_A": sum(1 for v in key.values() if v["reader_side"] == "A"), "focal_fallback": nofocal}
    (out / "hashes-slice.txt").write_text("\n".join(hashes) + "\n", encoding="utf-8")
    d = {}
    for cls, r in report.items():
        d[f"slice_items_{cls}"] = r["items"]; d[f"slice_judged_{cls}"] = r["judged"]; d[f"slice_control_{cls}"] = r["control"]
        d[f"slice_readerA_{cls}"] = r["side_reader_is_A"]; d[f"slice_focalfallback_{cls}"] = r["focal_fallback"]
        for k, n in r["per_cell"].items():
            d[f"slice_{cls}_{k}"] = n
    (out / "slice-counts.txt").write_text("\n".join(f"{k}\t{v}" for k, v in d.items()) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "build":
        run = Path(sys.argv[2])
        sys.exit(g.run_guarded(lambda: build(run), run / "log" / "slice-build", lambda: P._cur[0]))
    raise SystemExit(__doc__)
