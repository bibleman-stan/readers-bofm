"""Classify the overrides that differ from the engine (atu-method on the pin audit, 2026-12-03): for every
break where the shipped layout (override as the generator's starting layout, then seam_sim) and the engine
alone (generator without overrides, then seam_sim) differ, record WHICH ENGINE DECISION makes the difference,
from seam_sim's own scoring:
  override breaks, engine does not -> "barred: <bar>" | "no seam opened" | "held: <join-default>" |
                                      "below threshold: <strongest counterforce>"
  engine breaks, override does not -> "taken: <seam type>; <strongest reason>"
Then a class table (class, verses, breaks, Skousen sides with override / engine / neither) and 3 sample verses
per class. Skousen's lines go only to the local report (third-party arrangement); the committed table carries
counts and verse names. Overridden verses are themselves the subject here, so nothing is left out.

    PYTHONPATH=../atu-method python 5-machinery/scripts/override_classes.py <engine_alone_dir> <table.md> <local.md>
"""
import sys, io, re, json, contextlib
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, bofm_generate as g, skousen_column as sc, override_provenance as op

REPO = Path(__file__).resolve().parents[2]
SHIPPED = REPO / "data/text-files/v5-published"


def short(r):
    r = re.sub(r"\s*\(.*$", "", r)
    return r[:90]


def classify(lines, sents, offset):
    """Why the engine does not break at `offset` in `lines` (its own layout)."""
    v = ss.Verse(lines, sents)
    starts, acc = [], 0
    for ln in lines:
        starts.append(acc); acc += len(ss.al(ln))
    starts.append(acc)
    k = max(i for i in range(len(lines)) if starts[i] <= offset)
    a, b = starts[k], starts[k + 1]
    cand = {o: (tys, s, i) for o, tys, s, i in v.cands}
    if offset not in cand:
        return "no seam opened"
    tys, s, i = cand[offset]
    sc_, rank, why = ss.score(v, a, offset, b, tys, s, i)
    if sc_ is None:
        return "barred: " + short(why[0] if why else "?")
    jd = [w for w in why if w.startswith("join-default:")]
    if jd:
        return "held: " + short(jd[0])
    neg = [w for w in why if re.search(r"\(-\d", w)]
    return "below threshold: " + (short(neg[0]) if neg else f"{'/'.join(sorted(tys))} without a motivation")


def taken(lines, sents, k):
    """Why the engine breaks before line k of its own layout (scored in the two-line window)."""
    v = ss.Verse(lines, sents)
    starts, acc = [], 0
    for ln in lines:
        starts.append(acc); acc += len(ss.al(ln))
    starts.append(acc)
    a, o, b = starts[k - 1], starts[k], starts[k + 1]
    c = [(tys, s, i) for oo, tys, s, i in v.cands if oo == o]
    if not c:
        return "taken: no seam (a generator break kept)"
    tys, s, i = c[0]
    sc_, rank, why = ss.score(v, a, o, b, tys, s, i)
    pos = [w for w in why[1:] if not re.search(r"\(-\d", w)]
    return f"taken: {'/'.join(sorted(tys))}" + (f"; {short(pos[0])}" if pos else "")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    eng, table, local = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    ov = json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))
    norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    files = {norm(re.sub(r"^\d+-|-2020.*$", "", f.stem)): f.name for f in SHIPPED.glob("*-v5.txt")}
    by_book = defaultdict(list)
    for key in ov:
        book, cv = key.rsplit(" ", 1)
        by_book[book].append(cv)
    prov = op.provenance()
    op.calibrate(prov)
    global STANV, NOSEAM, GARBLED
    GARBLED = []
    NOSEAM = []
    STANV = {}
    classes = defaultdict(lambda: {"verses": set(), "breaks": 0, "finer": 0, "coarser": 0, "sk": Counter(),
                                   "prov": Counter(), "cross": Counter(), "gold": 0, "samples": []})
    for book, cvs in by_book.items():
        fn = files.get(norm(book))
        if fn is None:
            continue
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        VS, VE = sc.verses(SHIPPED / fn), sc.verses(eng / fn)
        skf = sc.skousen_file(SHIPPED / fn, sc.SKOUSEN)
        VK = sc.verses(skf) if skf else {}
        for cv in cvs:
            S_, E_ = VS.get(cv), VE.get(cv)
            if not S_ or not E_ or S_ == E_:
                continue
            if sc.al(" ".join(S_)) != sc.al(" ".join(E_)):
                # the engine-alone text differs (the generator garbles this verse without its override: Jacob 3:3
                # "But, But, wo, wo,"); offsets cannot be compared - listed, never classified
                GARBLED.append(f"{book} {cv}"); continue
            c, vv = map(int, cv.split(":"))
            sents = parsed.get((c, vv), [])
            bs, be = sc.breaks(S_), sc.breaks(E_)
            sk = VK.get(cv)
            bk = sc.breaks(sk) if sk and sc.al(" ".join(sk)) == sc.al(" ".join(S_)) else None
            for off in sorted(bs ^ be):
                try:
                    if off in bs:                       # override breaks here, engine does not
                        cls = classify(E_, sents, off); kind = "coarser"
                    else:                               # engine breaks here, override does not
                        starts = [0]
                        for ln in E_:
                            starts.append(starts[-1] + len(sc.al(ln)))
                        cls = taken(E_, sents, starts.index(off)); kind = "finer"
                except Exception as e:                  # counted, never hidden
                    cls, kind = f"error: {type(e).__name__}", "?"
                C = classes[cls]
                C["verses"].add(f"{book} {cv}"); C["breaks"] += 1; C[kind] = C.get(kind, 0) + 1
                side = "n/a" if bk is None else ("override" if (off in bs) == (off in bk) else "engine")
                C["sk"][side] += 1
                pb = prov.get(f"{book} {cv}", {}).get("bucket", "unknown")
                if pb in ("gold", "stan"):
                    lines_here = S_ if off in bs else E_
                    st = [0]
                    for ln in lines_here:
                        st.append(st[-1] + len(sc.al(ln)))
                    opener = re.sub(r"[^a-z]", "", lines_here[st.index(off)].split()[0].lower()) if off in st[:-1] else ""
                    STANV.setdefault(f"{book} {cv}", []).append((cls, side, kind, opener))
                if pb == "gold":                        # a43: gold-set lines are evidence, like batch (atu-method)
                    C["gold"] += 1; pb = "batch"
                C["prov"][pb] += 1
                C["cross"][(pb, side)] += 1
                if len(C["samples"]) < 3 and f"{book} {cv}" not in [x[0] for x in C["samples"]]:
                    C["samples"].append((f"{book} {cv}", S_, E_, sk))
                if cls == "no seam opened":             # the wiki's data request: each break with its context
                    NOSEAM.append((f"{book} {cv}", off, S_, E_, prov.get(f"{book} {cv}", {}).get("bucket", "unknown")))
    order = sorted(classes.items(), key=lambda kv: -kv[1]["breaks"])
    if "--no-seam" in sys.argv:
        # every override break where the engine opens no seam: the verse, three words either side, the engine-alone
        # lines and who set the override. Skousen is left out (third-party arrangement): no side, no lines.
        out = Path(sys.argv[sys.argv.index("--no-seam") + 1])
        rows = []
        for ref, off, S_, E_, lab in NOSEAM:
            ws = " ".join(S_).split()
            acc, k = 0, None
            for i, w in enumerate(ws):
                acc += len(sc.al(w))
                if acc == off:
                    k = i + 1; break
            ctx = (" ".join(ws[max(0, k - 3):k]) + " / " + " ".join(ws[k:k + 3])) if k else "?"
            rows.append((ref, ctx, E_, lab))
        with open(out, "w", encoding="utf-8") as f:
            f.write("# The override breaks where the engine opens no seam (2026-12-03)\n\n"
                    "For atu-nlp-wiki's data request (atu-method, 2026-12-03): every break an override makes where "
                    "seam_sim finds no candidate seam at all, so the wiki can sort them by the seam type each one "
                    "needs. Each row: the verse, three words either side of the break, the engine-alone lines "
                    "(generator without overrides, then seam_sim at default switches), and who set the override "
                    "(override_provenance.py: batch / gold (a43) / stan = hand-set / stan-rule). Skousen is left "
                    "out (third-party arrangement); his side is counted only in override-classes-2026-12-03.md.\n\n"
                    f"**{len(rows)} breaks in {len({r[0] for r in rows})} verses.**\n\n")
            for i, (ref, ctx, E_, lab) in enumerate(rows, 1):
                f.write(f"### {i}. {ref} - `{ctx}` ({lab})\n\nengine alone:\n" + "".join(f"    {x}\n" for x in E_) + "\n")
        print(f"no-seam list: {len(rows)} breaks -> {out}")
    with open(table, "w", encoding="utf-8") as f:
        f.write("# The overrides that differ from the engine, by engine decision (2026-12-03)\n\n"
                "Each break where the shipped layout (override as starting layout, then seam_sim) and the engine "
                "alone differ is classed by seam_sim's own decision there. *coarser*: the override breaks and the "
                "engine does not; *finer*: the engine breaks and the override does not. Skousen (settled file, "
                "20a597f) sides with the override or the engine at each break. Samples: override and engine lines; "
                "Skousen's lines stay local.\n\n")
        if GARBLED:
            f.write(f"**Not classified ({len(GARBLED)}): the engine-alone words differ from the override's** "
                    f"(the generator garbles the verse without its override, so break offsets cannot be compared): "
                    + ", ".join(GARBLED) + ".\n\n")
        f.write("| class | verses | breaks | engine coarser | engine finer | Skousen: override | engine | n/a |\n|---|---|---|---|---|---|---|---|\n")
        for cls, C in order:
            f.write(f"| {cls} | {len(C['verses'])} | {C['breaks']} | {C.get('coarser', 0)} | {C.get('finer', 0)} | "
                    f"{C['sk']['override']} | {C['sk']['engine']} | {C['sk']['n/a']} |\n")
        f.write("\n## Provenance by class\n\n"
                "Who set each override's current lines (override_provenance.py, every commit to both homes of the "
                "layer). Breaks, by provenance and by Skousen's side. Under atu-method's reading of a13 (2026-12-03): "
                "**batch, Skousen with the engine** = drop; **batch, Skousen with the override** = keep as evidence "
                "against the rule (a13 branch 1, to the w65 basis list); **stan** = a question for Stan (m121-style); "
                "**stan-rule** = lines a ratified Stan ruling produced by class.\n\n")
        f.write("| class | breaks | stan | stan-rule | batch | batch, Skousen with engine (drop) | "
                "batch, Skousen with override (evidence) | stan: Skousen override / engine |\n"
                "|---|---|---|---|---|---|---|---|\n")
        for cls, C in order:
            X = C["cross"]
            f.write(f"| {cls} | {C['breaks']} | {C['prov']['stan']} | {C['prov']['stan-rule']} | {C['prov']['batch']} | "
                    f"{X[('batch', 'engine')]} | {X[('batch', 'override')]} | "
                    f"{X[('stan', 'override')]} / {X[('stan', 'engine')]} |\n")
        T = Counter()
        for C in classes.values():
            T.update(C["cross"])
        f.write("\n**All classes:** " + "; ".join(f"{b}, Skousen with {sd}: {n}" for (b, sd), n in sorted(T.items())) + "\n")
        f.write(f"\n**Gold-set columns:** gold-set breaks (a43) are counted inside the batch columns above: "
                f"{sum(C['gold'] for C in classes.values())} breaks.\n")
        f.write("\n## The Stan-set and gold-set verses\n\n"
                "atu-method's ruling (2026-12-03): **gold-set** (a Stan-gold deploy, retired by a43) = evidence, like "
                "batch; no question to Stan. **hand-set** (a commit naming Stan and the verse) = his deliberate lines; "
                "m121 covers only Stan's earlier JOINS of a reason clause against m119's split; a hand-set SPLIT of a "
                "finite reason clause the engine holds under a21 agrees with m119 (the engine joins only while "
                "SEAM_M119 is off; Mosiah 18:8 checked engine-alone: with SEAM_M119=1 it splits before '(for thus were "
                "they called)'). Every other hand-set break is evidence against the rule that decides it, on the w65 "
                "basis list (atu-method, corrected 2026-12-03). No hand-set override waits on m121. The overrides stay "
                "as they are until the wiki grades the rules.\n\n"
                "| verse | setting commit | differing breaks: engine class, Skousen's side, engine finer / coarser - **label** |\n|---|---|---|\n")
        for v in sorted(STANV):
            P = prov[v]

            def lab(c, o, sd):
                if P["bucket"] == "gold":
                    return "gold-set (a43): evidence"
                if c.startswith("held: join-default") and o in ("for", "because"):
                    return f"agrees with m119 (Stan split a '{o}' reason clause; engine joins only while SEAM_M119 is off)"
                if sd == "override":
                    return f"hand-set + Skousen: evidence against <{c}> (basis list)"
                return f"hand-set against <{c}>, Skousen with the engine (basis list)"
            f.write(f"| {v} | {P['set'][0]} | " +
                    "; ".join(f"{c}, Skousen with {sd}, {k} - **{lab(c, o, sd)}**" for c, sd, k, o in STANV[v]) + " |\n")
        f.write("\n## Samples (3 per class)\n\n")
        for cls, C in order:
            f.write(f"### {cls}\n\n")
            for ref, S_, E_, sk in C["samples"]:
                f.write(f"**{ref}**\n\noverride (shipped):\n" + "".join(f"    {x}\n" for x in S_) +
                        "\nengine alone:\n" + "".join(f"    {x}\n" for x in E_) + "\n")
    with open(local, "w", encoding="utf-8") as f:
        f.write("# LOCAL ONLY - Skousen's lines for the samples; never commit\n\n")
        for cls, C in order:
            for ref, S_, E_, sk in C["samples"]:
                if sk:
                    f.write(f"## {ref} ({cls})\n" + "".join(f"    {x}\n" for x in sk) + "\n")
    print(f"classes: {len(classes)}; differing breaks: {sum(C['breaks'] for C in classes.values())}")
    for cls, C in order[:25]:
        print(f"  {C['breaks']:4d} br  {len(C['verses']):3d} v  sk o/e {C['sk']['override']}/{C['sk']['engine']}  "
              f"stan {C['prov']['stan']} rule {C['prov']['stan-rule']} batch {C['prov']['batch']} "
              f"(drop {C['cross'][('batch', 'engine')]}, evidence {C['cross'][('batch', 'override')]})  {cls}")


if __name__ == "__main__":
    main()
