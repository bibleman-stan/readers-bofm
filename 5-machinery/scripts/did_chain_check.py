"""'did V1 and V2' chains, read from the parse (Stan 2026-12-06: the text walker in build_book.apply_swaps
(_chain_coordinated_verbs) cannot see a chain whose 'did' is not right before V1 - Alma 55:27 'did, notwithstanding ...,
keep and protect', Ether 2:2 'did also lay snares and catch', 1 Ne 17:22 'did my brethren murmur and complain' - nor one
it stops early on - Mormon 2:14 'did curse God, and wish', 3 Ne 26:13 'did break bread oft, and bless', Alma 50:35 'did
slay Morianton and defeat').

From the live parse (bofm_generate.parse_book): every verb V1 carrying the auxiliary 'did', unless
  NEGATED        V1 has a 'not' / 'nor' / 'never' / "n't" / 'neither' dependent - "did not prosper nor progress" (Mosiah
                 1:17), "neither did they believe" - or a negative is fronted before an inverted 'did' ("in nothing did
                 they work miracles", 4 Ne 1:5): modern English keeps 'did' there too
  INTERROGATIVE  'did' precedes V1's subject (subject-auxiliary inversion) and nothing but a wh-word, a conjunction, or
                 punctuation stands before it in V1's clause                - "why did he not ... doom us" (Alma 26:19)
                 (decided from the tree, never from a '?'; a fronted phrase that is not a wh-word - "after this manner of
                 language did my brethren murmur" - is a declarative inversion and is recorded)
records CHAINS ONLY (Stan 2026-12-06: "Chains only"; a 'did' line with no second verb - "after this manner did he
speak", "well did Mosiah say", "did also go" - is left as it reads today)
  V2             every bare verb that is a conj of V1 (or of a conjunct of it) with no auxiliary and no subject of its own,
                 not past a ; : . ! ? (a new clause, as the text walker's CLAUSE_BOUNDARY), not negated, not taking a
                 bare finite clause (the presentative "and behold they were as white", 3 Ne 19:25), and not already put
                 in the past by the text pass; a chain with no such V2 is not recorded at all
  V1             of a recorded chain, when the text pass cannot reach it - not right after 'did' ("did, notwithstanding
                 ..., keep", "did also lay", "did my brethren murmur"), or right after it but left standing (DID_SKIP, or
                 an earlier phrase swap took V1) - together with the 'did' itself, whose modern form is empty (hidden,
                 as the orphan 'that' is)
  Bare = the form is its lemma, or the lemma is the form's modern swap (murmur/grumble), never a known past form ('slew').
  V1's or V2's modern verb: its single-word general swap (murmur -> grumble) put in the past.
--write derives data/parses/did-chain.json ("book c:v" -> [{"n": ordinal among that form's occurrences in the verse,
"form", "past"}]), which build_book.mark_did_chain reads. Past forms: build_book.past_tense (IRREGULAR_PAST, else the
regular rule). Without --write it checks the build against the parse. Calibration (m23) is asserted on the built
modern view: the six verses above get past forms; Mosiah 1:17 and Alma 26:19 stay bare; 1 Ne 8:11 reads 'went forth
and partook'.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/did_chain_check.py [--write] [--list]
"""
import sys, io, re, json, html, contextlib
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "5-machinery/scripts"))
sys.stdout.reconfigure(encoding="utf-8")

BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah", "alma", "helaman",
         "3nephi", "4nephi", "mormon", "ether", "moroni"]
OUT = R / "data/parses/did-chain.json"
NEG = {"not", "nor", "never", "n't", "neither"}
NEG_FRONT = NEG | {"no", "nothing", "none", "nowhere"}   # a fronted negative keeps 'did' in modern English too
STOP = {";", ":", ".", "!", "?"}   # a V2 past one of these starts a new clause (the text walker's CLAUSE_BOUNDARY too)
WH = {"why", "how", "what", "where", "whence", "whither", "who", "whom", "whose", "which", "when", "wherefore"}
SUBJ = ("nsubj", "nsubj:pass", "expl", "csubj")


def _subtree(tid, kids):
    out, stack = [], [tid]
    while stack:
        x = stack.pop()
        for k in kids[x]:
            out.append(k); stack.append(k.id)
    return out


def bare(t):
    """A base (uninflected) verb form: the form is its lemma, or the lemma is the form's modern swap (the parse gives
    some archaic verbs a modern lemma: murmur/grumble, smite/strike)."""
    import build_book as bb
    f, l = (t.form or "").lower(), (t.lemma or "").lower()
    if f in set(bb.IRREGULAR_PAST.values()) - set(bb.IRREGULAR_PAST):
        return False   # a past form the parse lemmatized as itself ('and slew many', Mosiah 21:8)
    return f == l or bb._get_swap_engine(bb.build_swap_list())[1].get(f) == l


def chains():
    """Yield (key, text, did, v1, [v2...], status) for every did-carrying verb in the corpus."""
    import bofm_generate as g
    for bk in BOOKS:
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            p = g.parse_book(bk)
            v0 = g.read_v0(bk)
        for (c, v), item in sorted(p.items()):
            sents = item.get("sentences") if isinstance(item, dict) else item
            text = v0.get((c, v), "")
            for s in sents:
                toks = s.get("tokens", s) if isinstance(s, dict) else s
                kids = defaultdict(list)
                for t in toks:
                    kids[t.head].append(t)
                for v1 in toks:
                    dids = [k for k in kids[v1.id] if k.deprel == "aux" and (k.form or "").lower() == "did"]
                    if not dids:
                        continue
                    d = dids[0]
                    status = "ok"
                    if any((k.form or "").lower() in NEG for k in kids[v1.id]):
                        status = "negated"
                    else:
                        subj = [k for k in kids[v1.id] if k.deprel in SUBJ]
                        if subj and d.id < min(k.id for k in subj):
                            before = [t for t in _subtree(v1.id, kids) if t.id < d.id and t.deprel not in ("cc", "punct")
                                      and not (t.deprel == "discourse"
                                               or (t.form or "").lower() in ("yea", "o", "behold", "now"))]
                            if not before or any((t.form or "").lower() in WH for t in before):
                                status = "interrogative"
                            elif any((t.form or "").lower() in NEG_FRONT for t in before):
                                status = "negated"   # negative fronting keeps the inversion: "in nothing did they work"
                    v2s, stack = [], [v1]
                    while stack:
                        cur = stack.pop()
                        for x in kids[cur.id]:
                            if x.deprel != "conj" or x.upos != "VERB" or x.id < v1.id:
                                continue
                            xk = kids[x.id]
                            if any(k.deprel in ("aux", "aux:pass", "mark") or k.deprel in SUBJ for k in xk):
                                continue
                            if any((k.form or "").lower() in NEG for k in xk):
                                continue
                            if any(k.deprel == "ccomp" and not any(j.deprel == "mark" for j in kids[k.id])
                                   and any(j.deprel in SUBJ for j in kids[k.id]) for k in xk):
                                continue  # takes a bare finite clause: the presentative "and behold they were as
                                #           white" (3 Ne 19:25), not a chain verb
                            if not bare(x):
                                continue
                            if any(t.form in STOP for t in toks if cur.id < t.id < x.id):
                                continue  # a new clause ("did ye labor; and behold the number", Alma 26:5)
                            v2s.append(x); stack.append(x)
                    v2s.sort(key=lambda t: t.id)
                    yield f"{bk} {c}:{v}", text, d, v1, v2s, status


def _ordinal(text, tok):
    """Ordinal of tok among the case-insensitive whole-word occurrences of its form in the verse text."""
    form = tok.form
    return len(re.findall(r"\b" + re.escape(form) + r"\b", text[:tok.start], re.I))


def _modern_base(bb, form):
    """The word the modern view would show for a bare verb: its single-word general swap (murmur -> grumble, hearken ->
    listen), else itself. The pre-pass swaps the word before the general pass runs, so the swap is conjugated here."""
    mod = bb._get_swap_engine(bb.build_swap_list())[1].get(form)
    return mod if mod and re.fullmatch(r"[a-z]+", mod) else form


def _today(bb, texts, form, k):
    """How the text pass alone (no did-chain marks) renders the verse's k-th occurrence of form, over texts (the line
    view's lines, or [the paragraph]; the chain walker works one line at a time): None when it is left as plain text,
    else the modern form of the swap span holding it."""
    h = " ".join(bb.apply_swaps(t, bb.build_swap_list()) for t in texts)
    pat = r"\b" + re.escape(form) + r"\b"
    n, pos = 0, 0
    for m in list(SPAN.finditer(h)) + [None]:
        plain = h[pos:m.start() if m else len(h)]
        c = len(re.findall(pat, plain, re.I))
        if n + c > k:
            return None
        n += c
        if m is None:
            return None
        c = len(re.findall(pat, html.unescape(m.group(1)), re.I))
        if n + c > k:
            return html.unescape(m.group(2))
        n += c
        pos = m.end()
    return None


def _did_survives(bb, views, k):
    """Does the text pass leave the verse's k-th 'did' standing in the modern view (line view or paragraph view)?"""
    for texts in views:
        mod = _today(bb, texts, "did", k)
        if mod is None or re.search(r"\bdid\b", mod, re.I):
            return True
    return False


def derive():
    import build_book as bb
    data, rows, vv = defaultdict(list), [], v5_verses()
    for key, text, d, v1, v2s, status in chains():
        if status != "ok":
            rows.append((key, status, d, v1, v2s, False, text))
            continue
        # chains only (Stan 2026-12-06, "Chains only"): a V2 the text pass already puts in the past stays as it is,
        # and a 'did' line with no V2 left to swap is not touched at all ("after this manner did he speak").
        views = [vv.get(key, []), [text]]   # line view, paragraph view: a V2 is left alone only if both have it past

        def _past_today(t):
            want = bb.past_tense(_modern_base(bb, t.form.lower()))
            for texts in views:
                mod = _today(bb, texts, t.form, _ordinal(text, t))
                if mod is None or not re.search(r"\b" + re.escape(want) + r"\b", mod, re.I):
                    return False
            return True
        v2s = [t for t in v2s if not _past_today(t)]
        if not v2s:
            rows.append((key, "no V2 to swap", d, v1, v2s, False, text))
            continue
        bare1 = bare(v1)
        detached = v1.id != d.id + 1 or (v1.form or "").lower() in bb.DID_SKIP
        if not detached and v2s and _did_survives(bb, views, _ordinal(text, d)):
            detached = True   # an earlier swap took V1 ("did prosper exceedingly"), so the text pass leaves 'did' standing
        if detached and not bare1:
            rows.append((key, "V1 not bare", d, v1, v2s, False, text))
            continue
        recs = [d, v1] if detached else []
        recs += v2s
        for t in recs:
            form = t.form
            past = "" if t is d else bb.past_tense(_modern_base(bb, form.lower()))
            data[key].append({"n": _ordinal(text, t), "form": form.lower(), "past": past})
        rows.append((key, status, d, v1, v2s, detached and bare1, text))
    for key in data:
        seen, uniq = set(), []
        for e in data[key]:
            k = (e["form"], e["n"])
            if k not in seen:
                seen.add(k); uniq.append(e)
        data[key] = uniq
    return dict(sorted(data.items())), rows


def v5_verses():
    out = {}
    for line in (R / "booklist.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        bid, path = line.split()[:2]
        from edition_paths import pregold_of
        path = pregold_of(path)   # booklist names the reader's edition; measure pre-gold
        cur = None
        for l in (R / path).read_text(encoding="utf-8").splitlines():
            m = re.fullmatch(r"(\d+):(\d+)", l.strip())
            if m:
                cur = f"{bid} {m.group(1)}:{m.group(2)}"; out[cur] = []; continue
            if cur and l.strip():
                out[cur].append(l)
    return out


SPAN = re.compile(r'<span class="swap[^"]*" data-orig="([^"]*)" data-mod="([^"]*)">[^<]*</span>')


def modern(bb, lines, key, sl):
    """The verse's line view as the modern toggle shows it (lines joined with ' / ')."""
    out = []
    for l in bb.mark_did_chain(bb.mark_suffer(lines, key), key):
        h = bb.apply_swaps(l, sl)
        h = SPAN.sub(lambda m: m.group(2), h)
        out.append(html.unescape(re.sub(r"<[^>]+>", "", h)))
    return re.sub(r"\s+", " ", " / ".join(out)).replace(" ,", ",")


MUST = {  # verse -> phrases the modern view must contain
    "alma 55:27": ["kept and protected", "also maintained"],
    "ether 2:2": ["also laid snares and caught"],
    "mormon 2:14": ["cursed God, and wished"],
    "3nephi 26:13": ["broke bread oft, and blessed"],
    "alma 50:35": ["and defeated his army"],
    "1nephi 17:22": ["my brothers grumbled and complained"],  # brethren -> brothers, murmur -> grumble (general swaps)
    "1nephi 8:11": ["went forth and partook"],
}
MUST_NOT = {  # verse -> bare phrases that must survive
    "mosiah 1:17": ["prosper nor progress"],
    "alma 26:19": ["doom us"],
    # chains only: an inverted or interrupted 'did' with no second verb reads as it does today
    "alma 10:19": ["well did Mosiah say", "well did he say"],
    "1nephi 5:8": ["did she speak"],
    "ether 2:2": ["they did also prepare a vessel"],
}


def main():
    data, rows = derive()
    if "--list" in sys.argv:
        for key, status, d, v1, v2s, det, text in rows:
            if status != "ok" or det or v2s:
                lo = min([d.start, v1.start] + [t.start for t in v2s])
                hi = max([d.end, v1.end] + [t.end for t in v2s])
                print(f"{key:18} {status:13} {'DET' if det else '   '} {v1.form} + {[t.form for t in v2s]}  | "
                      f"{text[max(0, lo - 30):lo]}[{text[lo:hi]}]{text[hi:hi + 15]}")
    if "--write" in sys.argv:
        OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {OUT.name}: {sum(len(v) for v in data.values())} forms in {len(data)} verses")
    import build_book as bb
    bb._DID_CHAIN = None
    sl = bb.build_swap_list()
    vv = v5_verses()
    fail = []
    for key, want in MUST.items():
        m = modern(bb, vv[key], key, sl)
        print(f"  {key:14} {m}")
        fail += [f"{key}: missing '{w}'" for w in want if w not in m.replace(' / ', ' ')]
    for key, want in MUST_NOT.items():
        m = modern(bb, vv[key], key, sl)
        print(f"  {key:14} {m}")
        fail += [f"{key}: lost bare '{w}'" for w in want if w not in m.replace(' / ', ' ')]
    if fail:
        print("CALIBRATION FAILED:\n  " + "\n  ".join(fail)); sys.exit(2)
    print(f"calibration: {len(MUST)} must-find and {len(MUST_NOT)} must-not verses hold")
    # every recorded form must be found in the line text at its ordinal, and come out past (or hidden)
    bad = defaultdict(list)
    for key, recs in (bb._did_chain() or {}).items():
        joined = " ".join(vv.get(key, []))
        for e in recs:
            n = len(re.findall(r"\b" + re.escape(e["form"]) + r"\b", joined, re.I))
            if e["n"] >= n:
                bad["ordinal not in the line text"].append(f"{key} {e}")
        m = modern(bb, vv[key], key, sl)
        if re.search(r"\bdid\b", m, re.I):
            bad["'did' still visible in a verse with a recorded chain (read these)"].append(f"{key}: {m}")
    print(f"recorded: {sum(len(v) for v in data.values())} forms in {len(data)} verses; "
          f"skipped chains: {sum(1 for r in rows if r[1] == 'negated')} negated, "
          f"{sum(1 for r in rows if r[1] == 'interrogative')} interrogative")
    for k, v in bad.items():
        print(f"\n== {k}: {len(v)}")
        for s in v:
            print("  ", s)
    if bad.get("ordinal not in the line text"):
        sys.exit(1)


if __name__ == "__main__":
    main()
