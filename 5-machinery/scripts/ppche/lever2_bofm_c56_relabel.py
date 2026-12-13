"""Read-only measurement (atu-method 2026-12-12): which verses' PUBLISHED lines would move if the C6a complement-wh classes were relabelled in the parse cache.

    lever2_bofm_c56_relabel.py make <design-folder> <scratch>   build scratch caches N (no edit), B, A, P (plant) from the live v0-cache (read only)
    lever2_bofm_c56_relabel.py gen  <scratch> <variant>         regenerate v4-assembled for the variant into scratch (no conllu, no repo write)
    lever2_bofm_c56_relabel.py cmp  <dirA> <dirB> <label> [out] count verses whose lines differ between two editions

Variants: N = no edit (calibration: must equal the live v5); B = ccomp -> acl:relcl on the clause head of the both-differ which/whom/who items the readers
call relative; A = the clause head of the both-differ -soever/whoso items relabelled acl:relcl (UD has no free-relative label; acl:relcl is the nearest);
P = every ccomp whose child is a relative word, relabelled acl:relcl (the planted must-find: it must move verses, or a zero elsewhere means nothing).
Never writes the live cache, the repo's assembled/published folders, the conllu export, overrides or the baseline. Counts only on stdout.
"""
import sys, os, json, shutil, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(r"C:\Users\bibleman\repos\readers-bofm")
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah", "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]
SOEVER = {"whosoever", "whoso", "whatsoever", "whomsoever"}
WHREL = {"which", "whom", "who", "whose"}
TARGET = "acl:relcl"


def make(design, scratch):
    sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / "parse"))
    import lever2_bofm_c56_pilot as P
    L = P.libs(); lt = L["lt"]
    run = Path(design) / "pilot"
    idmap = json.loads((run / "idmap.json").read_text(encoding="utf-8"))
    items = {r["id"]: r for r in json.loads((Path(design) / "brief" / "cwh-items.json").read_text(encoding="utf-8"))}
    qs = {q["id"]: q for s in ("pilot", "full") for q in json.loads((run / f"{s}-questions.json").read_text(encoding="utf-8")) if q["id"] in items}
    assert len(qs) == 211 == len(items)
    need = {"|".join(idmap[i].split("|")[:4]) for i in items}
    toks = {}
    for book, ch, v, si, t in lt.iter_bofm_sentences():
        k = f"{book}|{ch}|{v}|{si}"
        if k in need:
            toks[k] = (book, ch, v, si, L["d"].view(t))
    sets = {"B": [], "A": []}
    for i, r in items.items():
        if r["outcome"] != "differ_both":
            continue
        sub = "A" if r["marker"] in SOEVER else ("B" if (r["marker"] in ("which", "whom", "who") and r["head_deprel"] == "ccomp" and r["reader"] == "relative") else None)
        if sub:
            k = "|".join(idmap[i].split("|")[:4])
            book, ch, v, si, S = toks[k]
            h = S[qs[i]["head"] - 1]
            assert h["deprel"] == r["head_deprel"], (i, h["deprel"], r["head_deprel"])
            sets[sub].append((book, f"{ch}:{v}", si, h["id"], h["form"], h["deprel"]))
    print("edit counts: B", len(sets["B"]), "A", len(sets["A"]))
    scratch = Path(scratch); scratch.mkdir(parents=True, exist_ok=True)
    src = REPO / "data" / "parses" / "v0-cache"
    raws = {b: json.loads((src / f"{b}.json").read_text(encoding="utf-8")) for b in BOOKS}
    # P: every ccomp that has a relative word as a child
    pset = []
    for b, raw in raws.items():
        for cv, sents in raw.items():
            for si, s in enumerate(sents):
                byhead = collections.defaultdict(list)
                for t in s:
                    byhead[t[1]].append(t)
                for t in s:
                    if t[2] == "ccomp" and any(c[5].lower() in WHREL for c in byhead[t[0]]):
                        pset.append((b, cv, si, t[0], t[5], t[2]))
    sets["P"] = pset
    sets["N"] = []
    print("edit counts: P", len(pset))
    manifest = {}
    for var, edits in sets.items():
        d = scratch / f"cache-{var}"
        d.mkdir(exist_ok=True)
        done = 0
        for b in BOOKS:
            raw = json.loads(json.dumps(raws[b]))
            for bk, cv, si, tid, form, old in edits:
                if bk != b:
                    continue
                t = next(x for x in raw[cv][si] if x[0] == tid)
                assert t[5] == form and t[2] == old, (var, bk, cv, si, tid, t)
                t[2] = TARGET; done += 1
            (d / f"{b}.json").write_text(json.dumps(raw), encoding="utf-8")
        assert done == len(edits), (var, done, len(edits))
        manifest[var] = edits
        print(f"cache-{var}: {done} edits written")
    (scratch / "edits.json").write_text(json.dumps(manifest), encoding="utf-8")


def gen(scratch, var):
    scratch = Path(scratch)
    os.environ["BOFM_V0_CACHE_DIR"] = str(scratch / f"cache-{var}")
    os.environ["BOFM_ASSEMBLED_DIR"] = str(scratch / f"asm-{var}")
    sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
    import bofm_generate as g
    assert str(g.CACHE_DIR) == os.environ["BOFM_V0_CACHE_DIR"] and str(g.ASSEMBLED_DIR) == os.environ["BOFM_ASSEMBLED_DIR"]
    edits = json.loads((scratch / "edits.json").read_text(encoding="utf-8"))[var]
    survived = 0
    byb = collections.defaultdict(list)
    for e in edits:
        byb[e[0]].append(e)
    for b in BOOKS:
        p = g.parse_book(b)
        for bk, cv, si, tid, form, old in byb.get(b, []):
            key = tuple(int(x) for x in cv.split(":"))
            t = next(x for x in p[key][si] if int(x.id) == tid)
            survived += (t.deprel == TARGET)
        g.write_book(b)
    print(f"variant {var}: books written to {g.ASSEMBLED_DIR}; edits that survive the load-time repairs and audited overlay: {survived} of {len(edits)}")


def blocks(path):
    out, cur = {}, None
    import re
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if re.fullmatch(r"\d+:\d+", ln.strip()):
            cur = ln.strip(); out[cur] = []
        elif ln.strip() and cur:
            out[cur].append(ln)
    return out


def cmp_(da, db, label):
    da, db = Path(da), Path(db)
    tot = diff = 0
    keys = []
    for f in sorted(da.glob("*.txt")):
        A, B = blocks(f), blocks(db / f.name)
        assert list(A) == list(B), f.name
        for k in A:
            tot += 1
            if A[k] != B[k]:
                diff += 1; keys.append(f"{f.name} {k}")
    print(f"{label}: verses whose lines differ: {diff} of {tot}")
    return keys


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "make":
        make(sys.argv[2], sys.argv[3])
    elif c == "gen":
        gen(sys.argv[2], sys.argv[3])
    elif c == "cmp":
        ks = cmp_(sys.argv[2], sys.argv[3], sys.argv[4])
        if len(sys.argv) > 5:
            Path(sys.argv[5]).write_text("\n".join(ks) + "\n", encoding="utf-8")
