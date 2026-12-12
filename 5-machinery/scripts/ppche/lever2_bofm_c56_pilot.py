"""Lever-2 C5 / C6a on the Book of Mormon's own parse: the PILOT driver (design v3, analysis plan amendments a-h).

Every run is private: all output goes to a run folder in the private evidence folder, stdout and stderr are redirected there by the guard
(bofm_c56_guard) before anything else runs, and the only things that leave it are COUNTS files whose keys pass the plan's allow-list. A reader
call is made by the session (Agent tool) on a prompt file this driver writes; this driver itself calls no model.

    python lever2_bofm_c56_pilot.py <step> <run-dir>

    cal-prepare    the reader-prompt calibration check: OT calibration items only, 3 variants, no Book of Mormon text
    cal-score      scores the two readers' answers on them; counts
    pilot-prepare  the Book of Mormon draw (equal cell shares, span lane, C5 parallel lane), ids, examples, batches, prompts; counts
    pilot-score    both readers' answers, calibration, agreement, per-cell rates, the pre-registered stop rule; counts
    models         the model id each call returned, read from the subagent transcripts (the request is never logged as the answer)

Refuses to start unless <run-dir>/rulings.json names the permission ruling and the size ruling, and the plan, the reader prompt, the span
function and the parse still carry the hashes the plan was frozen with.
"""
import sys, os, re, json, math, random, hashlib, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "parse"))
import bofm_c56_guard as g                      # noqa: E402

SEED = 112
PILOT_SHARE = 0.10
PER_CALL, N_CAL = 18, 2                           # 18 real items and 2 calibration items per call
SPAN_FAULT_STOP = 0.03                            # pre-registered before any pilot call: span-flagged share of a class's firings
SUBAGENTS = Path(os.path.expanduser("~")) / ".claude" / "projects" / "c--Users-bibleman-repos-readers-bofm" / "f9a8d221-1959-4218-973b-c31c8bd12c62" / "subagents"
READER_MODELS = {"claude-sonnet-5-5"}
AUDIT_MODELS = {"claude-opus-5-5"}                # plan amendment (j) / rule (c): disjoint from the readers' set in id
assert not (READER_MODELS & AUDIT_MODELS)
ALLOW = [r"audit_(asked|agree-readers|agree-parse|other|split|unsure|missing)_(C5|C6a)(_[a-z-]+)?", r"audit_calls_[A-Za-z0-9-]+",r"sentences", r"firings_(C5|C6a)", r"cell_size_(C5|C6a)_[a-z-]+", r"drawn_(C5|C6a)_[a-z-]+", r"verdict_(C5|C6a)_[a-z:_-]+",
         r"span_flagged_(C5|C6a)", r"punct_only_gap_(C5|C6a)", r"asked_(C5|C6a)(_[a-z-]+)?", r"pilot_(C5|C6a)(_[a-z-]+)?",
         r"per_book_asked_(C5|C6a)_[A-Za-z0-9-]+", r"(agree_both|differ_both|split|unsure)_(C5|C6a)(_[a-z-]+)?", r"differ_(C5|C6a)_[a-z-]+",
         r"calib_(pass|total)_(C5|C6a)", r"lane_(C5|C6a)_(span|parallel|main)", r"substratum_(C5|C6a)_[a-z-]+"]
_cur = [None]
_lazy = {}


def libs():
    """Imported on first use, after the guard has redirected the file descriptors."""
    if not _lazy:
        import lever2_trial as lt
        import lever2_c567 as c567
        import clause_span as cs
        import lever2_bofm_c56 as d
        import lever2_bofm_c56_counts as cn
        _lazy.update(lt=lt, c567=c567, cs=cs, d=d, cn=cn)
    return _lazy


def counts(d, path):
    bad = [k for k in d if not any(re.fullmatch(p, k) for p in ALLOW)]
    if bad:
        Path(path).with_suffix(".refused-keys").write_text("\n".join(bad) + "\n", encoding="utf-8")      # key names only, next to the counts file
        raise ValueError("counts: a key is outside the allow-list")
    g.emit_counts(d, list(d), path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def parse_hash():
    h = hashlib.sha256()
    for f in sorted((HERE.parent.parent.parent / "data" / "parses" / "v0-cache").glob("*.json")):
        h.update(f.read_bytes())
    return h.hexdigest().upper()


def preflight(run):
    r = json.loads((run / "rulings.json").read_text(encoding="utf-8"))
    assert r.get("permission", {}).get("id") and r.get("size", {}).get("id"), "rulings.json must name the permission and the size ruling"
    want = dict(ln.split(" sha256 ")[0:2] for ln in (run.parent / "hashes-2026-12-12.txt").read_text(encoding="utf-8").splitlines() if " sha256 " in ln)
    got = {"plan": sha(run.parent / "analysis-plan-DRAFT.md"), "reader-prompt": sha(HERE / "bofm_c56_reader_prompt.txt"),
           "clause_span": sha(HERE.parent.parent / "parse" / "clause_span.py")}
    for k, v in got.items():
        assert want[k].split()[0].upper() == v, "a frozen hash changed"
    ph = run / "parse-hash.txt"
    now = parse_hash()
    if ph.exists():
        assert ph.read_text(encoding="utf-8").strip() == now, "the parse changed since the dry run"
    else:
        ph.write_text(now + "\n", encoding="utf-8")
    libs()["cs"].calibrate()                          # the span function refuses to report if it fails its own plants


def write_prompt(run, reader, bid):
    tpl = (HERE / "bofm_c56_reader_prompt.txt").read_text(encoding="utf-8")
    p = run / "prompts" / f"{reader}__{bid}.txt"
    p.write_text(tpl.format(batch=(run / "batches" / f"{bid}.json").as_posix(), answers=(run / "answers" / f"{reader}__{bid}.json").as_posix()), encoding="utf-8")


def gates(items, label, pool):
    c = libs()["c567"]
    c.dedupe_calibrate(); c.leak_calibrate(); c.conflicts_calibrate()
    c.leak_gate(items, label)                         # BuildError on any leak
    held = c.item_conflicts(items)
    return len(held)


def ot_setup():
    c = libs()["c567"]
    ot = c.dedupe(c.load_clause_gold(c.is_ot))
    cal = c.calibrate_detectors(ot)
    cal_sids = {q["ref"] for qs in cal.values() for q in qs}
    pool = c.example_pool([x for x in ot if c.sid_of(x) not in cal_sids])
    pool, _ = c.dedupe_pool(pool)
    pool, _ = c.drop_calibration_overlap(pool, [q["text"] for qs in cal.values() for q in qs])
    return cal, pool


def cal_items(cal, pool, tag, nid):
    """Calibration items of C5 and C6a with fresh ids and examples drawn for this tag."""
    c = libs()["c567"]
    out = []
    for cls in ("C5", "C6a"):
        for j, q in enumerate(cal[cls]):
            rnd = random.Random(f"{SEED}|{tag}|{cls}|{j}")
            k = dict(q, id=f"q{nid + len(out):06d}", set="cal", examples=c.pick_examples(q, pool, rnd, {q["ref"]}))
            k["cal_expect"] = c.canon_expected(cls, q)
            out.append(k)
    return out


# ------------------------------------------------------------------ the calibration check (OT items only)
def cal_prepare(run):
    preflight(run)
    c = libs()["c567"]
    cal, pool = ot_setup()
    for sub in ("batches", "answers", "prompts"):
        (run / sub).mkdir(exist_ok=True)
    allitems = []
    for v in (1, 2, 3):
        items = cal_items(cal, pool, f"cal{v}", 700000 + 100 * v)
        for q in items:
            q["batch"] = f"CAL-v{v}"
        gates(items, f"calibration check v{v}", pool)
        random.Random(f"{SEED}|calorder|{v}").shuffle(items)
        (run / "batches" / f"CAL-v{v}.json").write_text(json.dumps([c.reader_view(q) for q in items], indent=1, ensure_ascii=False), encoding="utf-8")
        for r in ("R1", "R2"):
            write_prompt(run, r, f"CAL-v{v}")
        allitems += items
    (run / "cal-questions.json").write_text(json.dumps(allitems, indent=1, ensure_ascii=False), encoding="utf-8")


def answers_of(run, bids=None):
    ans = collections.defaultdict(dict)
    for f in (run / "answers").glob("*.json"):
        r, b = f.stem.split("__", 1)
        if bids is not None and not b.startswith(bids):
            continue
        for a in json.loads(f.read_text(encoding="utf-8")):
            ans[r][a["id"]] = a.get("answer")
    return ans


def cal_score(run):
    preflight(run)
    c = libs()["c567"]
    qs = json.loads((run / "cal-questions.json").read_text(encoding="utf-8"))
    ans = answers_of(run, "CAL")
    out = {}
    lines = []
    for r in ("R1", "R2"):
        for cls in ("C5", "C6a"):
            sel = [q for q in qs if q["class"] == cls]
            ok = sum(1 for q in sel if q["id"] in ans[r] and c.resolve(q, ans[r][q["id"]]) == q["cal_expect"])
            lines.append(f"{r} {cls}: {ok} of {len(sel)}")
            out[(cls, "pass")] = out.get((cls, "pass"), 0) + ok
            out[(cls, "total")] = out.get((cls, "total"), 0) + len(sel)
    d = {}
    for cls in ("C5", "C6a"):
        d[f"calib_pass_{cls}"] = out[(cls, "pass")]; d[f"calib_total_{cls}"] = out[(cls, "total")]
    counts(d, run / "cal-counts.txt")
    (run / "cal-detail.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ the draw
def equal_shares(cap, sizes):
    """Equal share per cell, a cell smaller than its share takes all it has, the remainder is shared among the cells with room,
    in the sorted order of the cell list."""
    take = {c: 0 for c in sizes}
    left = cap
    while left > 0:
        act = [c for c in sorted(sizes) if take[c] < sizes[c]]
        if not act:
            break
        each, rem = divmod(left, len(act))
        gave = 0
        for i, c in enumerate(act):
            n = min(each + (1 if i < rem else 0), sizes[c] - take[c])
            take[c] += n; gave += n
        if not gave:
            break
        left -= gave
    return take


def cell_of(key, q):
    if key == "C5":
        return f"{q['stanza']}-{q['form']}"
    return f"{q['stanza']}-" + ("that" if q["rel_word"] == "that" else "wh")


def pilot_prepare(run, stage="pilot"):
    preflight(run)
    L = libs()
    lt, c, cs, d, cn = L["lt"], L["c567"], L["cs"], L["d"], L["cn"]
    cal, pool = ot_setup()
    idx, ans = cn.build_index()
    cnt = collections.Counter(); pools = {"C5": collections.defaultdict(list), "C6a": collections.defaultdict(list)}
    span = {"C5": [], "C6a": []}; par = {"C5": [], "C6a": []}
    sentences = 0
    verdicts = {"C5": collections.Counter(), "C6a": collections.Counter()}; punct_only = collections.Counter(); shares_text = collections.Counter()
    for book, ch, v, si, toks in lt.iter_bofm_sentences():
        sentences += 1
        S = d.view(toks); R = d.span_rows(S)
        w, ix = cn._words(S); grams = cn._grams(w, idx)
        for kc in cn.CLS:
            key = kc[1]
            for q in cn.items_of(S, kc):
                _cur[0] = None
                verdict = cs.clause_span_check(R, q["head"], None if key == "C5" else q["mark"][0])
                verdicts[key][verdict] += 1; cnt[("firings", key)] += 1
                share, al = cn.item_parallel(S, q, key, idx, ans, w, ix, grams)
                shares_text[key] += bool(share)
                q.update(set="bofm", verdict=verdict, cell=cell_of(key, q), book=book, parallel=bool(al), shares_text=bool(share))
                q["vk"] = f"{book}|{ch}|{v}|{si}|{q['head']}"
                if key == "C5":
                    q["sub"] = "notspanchecked" if verdict == "unchecked:no-relativizer" else ""
                if verdict.startswith("span-flagged"):
                    span[key].append(q)
                    if verdict == "span-flagged:dangling-edge" and d.punct_only_gap(S, q["head"]):
                        punct_only[key] += 1
                elif key == "C5" and al:
                    par[key].append(q)
                else:
                    pools[key][q["cell"]].append(q)
    CAPS = d.CAPS
    drawn = {}; planned = {}
    for key in ("C5", "C6a"):
        sizes = {cell: len(v) for cell, v in pools[key].items()}
        planned[key] = equal_shares(CAPS[key], sizes)
        for cell, n in planned[key].items():
            lst = pools[key][cell]
            random.Random(f"{SEED}|{key}|{cell}").shuffle(lst)
            for i, q in enumerate(lst[:n]):
                q["lane"] = "main"; q["pilot"] = i < math.ceil(PILOT_SHARE * n)
            drawn[(key, cell)] = lst[:n]
        for lane, src in (("span", span[key]), ("parallel", par[key])):
            lst = list(src)
            random.Random(f"{SEED}|{key}|{lane}").shuffle(lst)
            lst = lst[:90]
            for i, q in enumerate(lst):
                q["lane"] = lane; q["pilot"] = i < math.ceil(PILOT_SHARE * len(lst))
            drawn[(key, lane)] = lst
    chosen = [q for k, lst in sorted(drawn.items()) for q in lst]
    rows, vmap = g.assign_ids([(q["vk"], q) for q in chosen], SEED)
    items = g.ItemTable()
    for qid, q in rows:
        q["id"] = qid; q.pop("vk", None); items[qid] = q          # the verse key lives only in vmap (written to the private idmap file)
    pilot = [q for q in items.values() if bool(q["pilot"]) == (stage == "pilot")]       # stage "full": the items the pilot did not ask
    for q in pilot:
        rnd = random.Random(f"{SEED}|ex|{q['id']}")
        q["examples"] = c.pick_examples(q, pool, rnd)
    nid = 800001 if stage == "pilot" else 900001
    batches = []
    for sub in ("batches", "answers", "prompts"):
        (run / sub).mkdir(exist_ok=True)
    allfinal = []
    for key in ("C5", "C6a"):
        lst = sorted((q for q in pilot if q["class"] == key), key=lambda q: q["id"])
        n = PER_CALL
        for b in range(0, len(lst), n):
            bid = f"{key}-{stage[0]}{b // n + 1:03d}"
            chunk = lst[b:b + n]
            cq = cal[key]
            cq = ([cq[0], cq[1]] if (b // n) % 2 == 0 else [cq[3], cq[2]]) if key == "C5" else cq
            for j, q in enumerate(cq):
                k = dict(q, id=f"q{nid:06d}", set="cal", examples=c.pick_examples(q, pool, random.Random(f"{SEED}|calp|{bid}|{j}"), {q["ref"]}))
                k["cal_expect"] = c.canon_expected(key, q); nid += 1
                chunk = chunk + [k]
            random.Random(f"{SEED}|order|{bid}").shuffle(chunk)
            for q in chunk:
                q["batch"] = bid
            allfinal += chunk
            (run / "batches" / f"{bid}.json").write_text(json.dumps([c.reader_view(q) for q in chunk], indent=1, ensure_ascii=False), encoding="utf-8")
            for r in ("R1", "R2"):
                write_prompt(run, r, bid)
            batches.append(bid)
    nconf = gates(allfinal, "pilot", pool)
    (run / f"{stage}-questions.json").write_text(json.dumps(allfinal, indent=1, ensure_ascii=False), encoding="utf-8")
    if stage == "pilot":
        (run / "idmap.json").write_text(json.dumps(vmap), encoding="utf-8")                  # id -> verse key: private only
        (run / "full-draw.json").write_text(json.dumps({q["id"]: {"class": q["class"], "cell": q["cell"], "lane": q["lane"], "pilot": q["pilot"]} for q in items.values()}), encoding="utf-8")
    else:
        assert json.loads((run / "idmap.json").read_text(encoding="utf-8")) == vmap, "the draw is not the pilot's draw"
    (run / f"launch-list-{stage}.txt").write_text("\n".join(f"{r} {b}" for b in batches for r in ("R1", "R2")) + "\n", encoding="utf-8")
    out = {"sentences": sentences}
    for key in ("C5", "C6a"):
        out[f"firings_{key}"] = cnt[("firings", key)]
        for vd, n in verdicts[key].items():
            out[f"verdict_{key}_{vd}"] = n
        out[f"span_flagged_{key}"] = len(span[key]); out[f"punct_only_gap_{key}"] = punct_only[key]
        for cell, n in sorted(planned[key].items()):
            out[f"cell_size_{key}_{cell}"] = len(pools[key][cell]); out[f"drawn_{key}_{cell}"] = n
            out[f"pilot_{key}_{cell}"] = sum(1 for q in drawn[(key, cell)] if q["pilot"])
        for lane in ("span", "parallel"):
            out[f"lane_{key}_{lane}"] = len(drawn[(key, lane)])
        out[f"lane_{key}_main"] = sum(planned[key].values())
        out[f"asked_{key}"] = sum(len(v) for k, v in drawn.items() if k[0] == key)
        out[f"pilot_{key}"] = sum(1 for q in pilot if q["class"] == key)
        bk = collections.Counter(q["book"] for q in items.values() if q["class"] == key)
        for b, n in bk.items():
            out[f"per_book_asked_{key}_{b.replace(' ', '')}"] = n
    out["substratum_C5_notspanchecked"] = sum(1 for k, lst in drawn.items() if k[0] == "C5" for q in lst if q.get("sub"))
    out["substratum_C5_notspanchecked-pilot"] = sum(1 for k, lst in drawn.items() if k[0] == "C5" for q in lst if q.get("sub") and q["pilot"])
    out["substratum_C5_parallel-left-unasked"] = len(par["C5"]) - len(drawn[("C5", "parallel")])
    out["substratum_C6a_sharestext"] = shares_text["C6a"]
    counts(out, run / f"{stage}-prepare-counts.txt")
    (run / f"{stage}-prepare-extra.txt").write_text(f"batches {len(batches)}; example-conflicted items {nconf}\n", encoding="utf-8")


# ------------------------------------------------------------------ scoring and the stop rule
def pilot_score(run, stage="pilot"):
    preflight(run)
    c = libs()["c567"]
    stages = ("pilot", "full") if stage == "all" else (stage,)
    qs = [q for s in stages for q in json.loads((run / f"{s}-questions.json").read_text(encoding="utf-8"))]
    draw = json.loads((run / "full-draw.json").read_text(encoding="utf-8"))
    pre_ = tuple(f"{k}-{s[0]}" for s in stages for k in ("C5", "C6a"))
    ans = answers_of(run, pre_)
    if os.environ.get("C56_PARTIAL") == "1":                           # a wave check: only batches both readers have answered
        have = {f.stem.split("__", 1)[1] for f in (run / "answers").glob("R1__*.json")} & {f.stem.split("__", 1)[1] for f in (run / "answers").glob("R2__*.json")}
        qs = [q for q in qs if q["batch"] in have]
    R = ("R1", "R2")
    batches = sorted({q["batch"] for q in qs})
    missed = {r: set() for r in R}; lines = []
    for r in R:
        for q in qs:
            if q["set"] == "cal":
                hit = q["id"] in ans[r] and c.resolve(q, ans[r][q["id"]]) == q["cal_expect"]
                if not hit:
                    missed[r].add(q["batch"])
    cal_ok = {cls: 0 for cls in ("C5", "C6a")}; cal_n = dict(cal_ok)
    for q in qs:
        if q["set"] == "cal":
            for r in R:
                cal_n[q["class"]] += 1
                cal_ok[q["class"]] += (q["id"] in ans[r] and c.resolve(q, ans[r][q["id"]]) == q["cal_expect"])
    res = collections.defaultdict(collections.Counter)             # (class, group) -> outcome counts
    byv = collections.defaultdict(collections.Counter)             # (class, verdict) -> outcome counts
    sub = collections.Counter()
    nmissing = 0
    for q in qs:
        if q["set"] == "cal":
            continue
        got = [c.resolve(q, ans[r].get(q["id"])) if q["id"] in ans[r] else None for r in R]
        nmissing += sum(1 for r in R if q["id"] not in ans[r])
        if None in got or got[0] == "N" or got[1] == "N":
            o = "unsure"
        elif got[0] != got[1]:
            o = "split"
        elif got[0] == q["stanza"]:
            o = "agree_both"
        else:
            o = "differ_both"
        grp = q["cell"] if q["lane"] == "main" else q["lane"]
        res[(q["class"], grp)][o] += 1; res[(q["class"], "ALL")][o] += 1
        byv[(q["class"], q["verdict"].split(":")[0] if q["verdict"].startswith("span") else q["verdict"])][o] += 1
        if q.get("sub"):
            sub[o] += 1
    out = {}
    for (cls, grp), cn in sorted(res.items()):
        suf = "" if grp == "ALL" else f"_{grp}"
        for o in ("agree_both", "differ_both", "split", "unsure"):
            out[f"{o}_{cls}{suf}"] = cn[o]
        out[f"asked_{cls}{suf}"] = sum(cn.values())
    for cls in ("C5", "C6a"):
        out[f"calib_pass_{cls}"] = cal_ok[cls]; out[f"calib_total_{cls}"] = cal_n[cls]
    for o in ("agree_both", "differ_both", "split", "unsure"):
        out[f"substratum_C5_notspanchecked-{o.replace('_', '-')}"] = sub[o]
    counts(out, run / f"{stage}-score-counts.txt")
    # the report and the stop rule (rates only; no item text)
    rep = []
    stops = []
    for r in R:
        if len(missed[r]) > 0.25 * len(batches):
            stops.append(f"{r} missed calibration in {len(missed[r])} of {len(batches)} calls (more than 25%)")
    for cls in ("C5", "C6a"):
        a = res[(cls, "ALL")]; n = sum(a.values())
        agree = (a["agree_both"] + a["differ_both"]) / n if n else 0
        rep.append(f"{cls}: asked {n}; readers agree with each other on {a['agree_both'] + a['differ_both']} ({100 * agree:.1f}%); both agree with the parse {a['agree_both']}; "
                   f"both differ from the parse {a['differ_both']}; split {a['split']}; unsure or none-of-these {a['unsure']}")
        if n and agree < 0.85:
            stops.append(f"{cls}: reader agreement {100 * agree:.1f}% is below 85%")
        cells = sorted(k[1] for k in res if k[0] == cls and k[1] not in ("ALL", "span", "parallel"))
        wsum = 0; pooled = 0
        for cell in cells:
            cn_ = res[(cls, cell)]; m = sum(cn_.values())
            plan = sum(1 for q in qs if q["class"] == cls and q["set"] != "cal" and q["lane"] == "main" and q["cell"] == cell)
            full = sum(1 for v in draw.values() if v["class"] == cls and v["lane"] == "main" and v["cell"] == cell)
            rate = cn_["differ_both"] / m if m else 0
            wsum += full; pooled += full * rate
            rep.append(f"   cell {cell}: planned in pilot {plan}, answered {m}; both-differ {cn_['differ_both']} ({100 * rate:.1f}%, Wilson 95% lower {100 * c.wilson_low(cn_['differ_both'], m, 1.96):.1f}%); drawn in full run {full}")
            if plan and m < 0.5 * plan:
                stops.append(f"{cls} cell {cell}: asked {m}, below half of {plan}")
        if wsum:
            p = pooled / wsum
            k = round(p * n)
            rep.append(f"   design-weighted pooled both-differ rate {100 * p:.2f}% (weights = full-run cell shares; Wilson 95% lower with n={n}: {100 * c.wilson_low(k, n, 1.96):.2f}%)")
        for lane in ("span", "parallel"):
            if (cls, lane) in res:
                cn_ = res[(cls, lane)]; rep.append(f"   lane {lane}: asked {sum(cn_.values())}, both-differ {cn_['differ_both']}, agree-with-parse {cn_['agree_both']}, split {cn_['split']}, unsure {cn_['unsure']}")
    rep.append("by span-verdict group (class, verdict: asked, both-differ, both-agree-parse, split, unsure):")
    for (cls, vd), cn_ in sorted(byv.items()):
        rep.append(f"   {cls} {vd}: {sum(cn_.values())}, {cn_['differ_both']}, {cn_['agree_both']}, {cn_['split']}, {cn_['unsure']}")
    rep.append("   (span groups: plants only; no check on real parse rows. Same-family readers and auditors show agreement only.)")
    rep.append(f"calibration: " + "; ".join(f"{cls} {cal_ok[cls]} of {cal_n[cls]}" for cls in cal_ok) + f"; calls with a calibration miss: " + ", ".join(f"{r} {len(missed[r])} of {len(batches)}" for r in R))
    rep.append(f"answers missing: {nmissing}")
    if nmissing:
        stops.append(f"{nmissing} answers missing")
    nconf = sum(int(re.search(r"conflicted items (\d+)", (run / f"{s}-prepare-extra.txt").read_text(encoding="utf-8")).group(1)) for s in stages)
    if nconf:
        stops.append(f"{nconf} items hold conflicting worked examples")
    rep.append("STOP RULE: " + ("; ".join(stops) if stops else "none triggered"))
    (run / f"{stage}-report.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")


def models(run):
    """For every transcript in the subagent folder whose first user text names a prompt file of this run: the model ids of its assistant turns
    and any tool call that is not a Read of its prompt / batch or a Write of its answers."""
    rows = []
    run_s = run.as_posix().lower()
    for f in sorted(SUBAGENTS.glob("agent-*.jsonl")):
        first = None; ids = collections.Counter(); stray = 0
        for ln in f.open(encoding="utf-8"):
            try:
                o = json.loads(ln)
            except ValueError:
                continue
            if o.get("type") == "user" and first is None:
                m = o.get("message", {}).get("content")
                txt = m if isinstance(m, str) else " ".join(b.get("text", "") for b in m if isinstance(b, dict))
                first = re.search(r"([RA][12]__[A-Za-z0-9-]+)\.txt", txt) if run_s in txt.replace("\\", "/").lower() else None
                if first is None:
                    break
                own = first.group(1)
            if o.get("type") == "assistant":
                msg = o.get("message", {})
                if msg.get("model"):
                    ids[msg["model"]] += 1
                for b in msg.get("content", []) if isinstance(msg.get("content"), list) else []:
                    if b.get("type") == "tool_use":
                        p = str(b.get("input", {}).get("file_path", "")).replace("\\", "/").lower()
                        r_, bid = own.split("__", 1)
                        okp = [f"prompts/{own}.txt", f"batches/{bid}.json", f"answers/{own}.json"]
                        if b.get("name") == "SubagentHandback":          # the harness's own hand-back call, not a reader action
                            continue
                        if b.get("name") not in ("Read", "Write") or not any(p.endswith(x.lower()) for x in okp):
                            stray += 1
        if first is not None:
            rows.append((own, ",".join(sorted(ids)), stray))
    (run / "models.tsv").write_text("call\treturned_model_ids\tstray_tool_calls\n" + "\n".join(f"{a}\t{b}\t{c_}" for a, b, c_ in rows) + "\n", encoding="utf-8")
    want = lambda a: AUDIT_MODELS if a.startswith("A") else READER_MODELS
    bad = [a for a, b, c_ in rows if not b or not set(b.split(",")) <= want(a)]
    rr = [r for r in rows if r[0].startswith("R")]; aa = [r for r in rows if r[0].startswith("A")]
    ln = f"calls found {len(rows)}; outside the reader set or no id {len([a for a in bad if a.startswith('R')])}; with stray tool calls {sum(1 for r in rows if r[2])}\n"
    if aa:
        ln += f"audit calls found {len(aa)}; outside the audit set or no id {len([a for a in bad if a.startswith('A')])}; with stray tool calls {sum(1 for r in aa if r[2])}\n"
    (run / "models-check.txt").write_text(ln, encoding="utf-8")
    (run / "models-bad.txt").write_text("\n".join(bad) + ("\n" if bad else ""), encoding="utf-8")


# ------------------------------------------------------------------ the audit pair (plan amendment (j))
def _reader_outcome(q, ans):
    """The readers' value for one item, or None when they did not agree on a real value."""
    c = libs()["c567"]
    got = [c.resolve(q, ans[r].get(q["id"])) if q["id"] in ans[r] else None for r in ("R1", "R2")]
    if None in got or "N" in got or got[0] != got[1]:
        return None
    return got[0]


def audit_prepare(run):
    preflight(run)
    c = libs()["c567"]
    qs = [q for s in ("pilot", "full") for q in json.loads((run / f"{s}-questions.json").read_text(encoding="utf-8"))]
    ans = answers_of(run, tuple(f"{k}-{s}" for s in ("p", "f") for k in ("C5", "C6a")))
    items = []
    for q in qs:
        if q["set"] == "cal":
            continue
        v = _reader_outcome(q, ans)
        if v is not None and v != q["stanza"]:
            items.append(dict(q, reader_value=v))
    assert len(items) == 265, f"expected 265 both-differ items, found {len(items)}"
    assert sum(1 for q in items if q["class"] == "C5") == 62 and sum(1 for q in items if q["class"] == "C6a") == 203
    random.Random(f"{SEED}|audit").shuffle(items)
    nb = 14
    for j, q in enumerate(items):
        q["audit_batch"] = f"A-a{j % nb + 1:02d}"
    for sub in ("batches", "answers", "prompts"):
        (run / sub).mkdir(exist_ok=True)
    bids = sorted({q["audit_batch"] for q in items})
    for b in bids:
        (run / "batches" / f"{b}.json").write_text(json.dumps([c.reader_view(q) for q in items if q["audit_batch"] == b], indent=1, ensure_ascii=False), encoding="utf-8")
        for r in ("A1", "A2"):
            write_prompt(run, r, b)
    (run / "audit-questions.json").write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
    d = {f"audit_asked_{cl}": sum(1 for q in items if q["class"] == cl) for cl in ("C5", "C6a")}
    for q in items:
        k = f"audit_asked_{q['class']}_{q['cell'] if q['lane'] == 'main' else q['lane']}"
        d[k] = d.get(k, 0) + 1
    d["audit_calls_batches"] = len(bids)
    counts(d, run / "audit-prepare-counts.txt")


def audit_score(run):
    preflight(run)
    c = libs()["c567"]
    models(run)
    bad = set((run / "models-bad.txt").read_text(encoding="utf-8").split())
    items = json.loads((run / "audit-questions.json").read_text(encoding="utf-8"))
    ans = answers_of(run, ("A-",))
    res = collections.defaultdict(collections.Counter)
    for q in items:
        got = []
        for r in ("A1", "A2"):
            ok = q["id"] in ans[r] and f"{r}__{q['audit_batch']}" not in bad          # a call outside the audit set is discarded, never relabelled
            got.append(c.resolve(q, ans[r][q["id"]]) if ok else None)
        if None in got:
            o = "missing"
        elif "N" in got:
            o = "unsure"
        elif got[0] != got[1]:
            o = "split"
        elif got[0] == q["reader_value"]:
            o = "agree-readers"
        elif got[0] == q["stanza"]:
            o = "agree-parse"
        else:
            o = "other"
        grp = q["cell"] if q["lane"] == "main" else q["lane"]
        res[(q["class"], grp)][o] += 1; res[(q["class"], "ALL")][o] += 1
    out = {}; rep = []
    for (cl, grp), cn_ in sorted(res.items()):
        suf = "" if grp == "ALL" else f"_{grp}"
        for o in ("agree-readers", "agree-parse", "other", "split", "unsure", "missing"):
            out[f"audit_{o}_{cl}{suf}"] = cn_[o]
        out[f"audit_asked_{cl}{suf}"] = sum(cn_.values())
        rep.append(f"{cl} {grp}: asked {sum(cn_.values())}; audit agrees with the readers {cn_['agree-readers']}; audit agrees with the parse {cn_['agree-parse']}; "
                   f"audit pair splits {cn_['split']}; unsure or none-of-these {cn_['unsure']}; a third value {cn_['other']}; missing {cn_['missing']}")
    counts(out, run / "audit-score-counts.txt")
    nmiss = sum(cn_["missing"] for (cl, grp), cn_ in res.items() if grp == "ALL")
    rep.append("(same-family readers and auditors show agreement only; plants only, no check on real parse rows. A cell where the audit sides with the parse or splits is a cell where the parse label and the readers' reading differ; it is not a finding.)")
    rep.append(f"audit calls discarded for a model id outside the audit set: {len(bad)}; items missing: {nmiss}")
    (run / "audit-report.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")


STEPS = {"cal-prepare": cal_prepare, "cal-score": cal_score, "pilot-prepare": pilot_prepare, "pilot-score": pilot_score, "models": models,
         "full-prepare": lambda r: pilot_prepare(r, "full"), "full-score": lambda r: pilot_score(r, "full"), "all-score": lambda r: pilot_score(r, "all"),
         "audit-prepare": audit_prepare, "audit-score": audit_score}


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in STEPS:
        run = Path(sys.argv[2])
        step = STEPS[sys.argv[1]]
        if os.environ.get("C56_DEBUG") == "1" and sys.argv[1].startswith("cal-"):       # Old Testament items only: no Book of Mormon text on this path
            step(run)
        else:
            sys.exit(g.run_guarded(lambda: step(run), run / "log" / sys.argv[1], lambda: _cur[0]))
    else:
        raise SystemExit(__doc__)
