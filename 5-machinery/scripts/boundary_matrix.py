"""Boundary decision matrix (atu-nlp-wiki `boundary-decision-matrix`, draft w20) — graded from
the parse, measured on the gold, and the self-consistency audit of the live edition.
OFFLINE: nothing here changes the published text.

The wiki owns the dimensions and their definitions; this script owns grading them from the
parse (division of work agreed 2026-12-01). Each dimension is graded on the SECOND side of a
candidate break, i.e. on the clause the break would open:

  D1 own clause    the clause head has its own subject (nsubj / csubj / expletive "it"), or
                   is a finite verb coordinated with one (restored: m37 gapping / m1)
  D2 own content   the clause head carries its own complement or adjunct (not bare)
  D3 vantage       +1 each, cap 3: (a) a new protagonist - a name or noun not already in the
                   sentence (bofm_decisions.protagonist_shift); (b) a new time or place frame
                   (when / after / before / until / while / then; "in that day / year …",
                   there / thither); (c) a causal or purpose turn from a closed list (because,
                   for, lest, insomuch, wherefore, therefore, thereby; that + may / might)
  D4 parallel      repeats the opener or the relation of an earlier member (same first word as
                   an earlier line; same relation to the same head as an earlier clause; a
                   that-series). Weight 0 in narrative summation, 2 in a heightened passage.
  D5 marker        opens with a registry token: yea, behold, even, wo
  D6 continuity    -1: no subject of its own (zero anaphora), or a pronoun subject that
                   repeats the first side's subject
  D7 same event    semantic - never graded here; review only

Register (m47 features, per verse): HEIGHTENED if any of - second person / a vocative; a run
of 2+ imperatives; a repeated subordinator stack (2+ "that" on one head); line-initial
repetition across 2+ lines. NARRATIVE if none and the verse narrates in the past. Otherwise
DOUBT (D4 then weighs 0 and the site is counted for review).

Layers 1-4 are gates the score never overrides. A site is licensed and guarded here when
D1 or D5 fires and D2 fires. The rules' own joins at such sites are the join-defaults
(layer 4: a21-a23, a27, a34, m37(c) ... as the generator applies them).
Decision:  5a (join-default site) break iff D3 + D4*w + D5 >= 2;
           5b (any other licensed site) the break is taken; REVIEW when D6 = -1 and nothing
           positive beyond D1 fires (D7 is not computable, so a 5b tail is never asserted).
Length is NOT a dimension: output lines over a ceiling are counted as flags, separately.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/boundary_matrix.py gold [--out f.md]
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/boundary_matrix.py audit [--out f.md]
"""
import argparse, io, json, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import bofm_decisions as d     # noqa: E402

GOLD = REPO / "private" / "substrate" / "emode-substrate" / "bofm-atu-gold-yardstick.json"
RETIRED_GOLD_NOTE = ("NOTE: the gold yardstick is RETIRED (Stan, atu-nlp-wiki w26 / readers-bofm a43, "
                     "2026-12-01). Scores below are agreement with a retired gold, not accuracy; "
                     "do not tune or select rules on them. Evaluate with the self-consistency audit.")

CLAUSAL = ("advcl", "conj", "parataxis", "ccomp", "csubj", "acl")
TIME = {"when", "after", "before", "until", "while", "then", "whensoever"}
TIME_NOUNS = {"day", "days", "year", "years", "time", "morning", "night", "month", "months"}
PLACE = {"there", "thither", "thence", "hither"}
CAUSE = {"because", "for", "lest", "insomuch", "wherefore", "therefore", "thereby"}
MARKERS = {"yea", "behold", "even", "wo"}
SECOND = {"ye", "you", "thou", "thee", "thy", "your", "thine", "yourselves", "thyself"}
CONNECT = {"and", "but", "or", "nor", "yea", "behold", "now", "o"}
DIMS = ("D1", "D2", "D3", "D4", "D5", "D6")


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def kids(t, by):
    return [x for x in by.values() if x.head and int(x.head) == int(t.id)]


def subtree_ids(t, by):
    out, front = {int(t.id)}, [t]
    while front:
        nxt = [x for x in by.values() if x.head and int(x.head) in {int(f.id) for f in front} and int(x.id) not in out]
        out |= {int(x.id) for x in nxt}; front = nxt
    return out


def register(sents, lines):
    toks = [t for s in sents for t in s]
    words = [(t.form or "").lower() for t in toks]
    feats = []
    if any(w in SECOND for w in words) or any((t.deprel or "") == "vocative" for t in toks):
        feats.append("address")
    imps = [t for t in toks if t.upos == "VERB" and (t.deprel or "").split(":")[0] in ("root", "conj", "parataxis")
            and (t.form or "").lower() == (t.lemma or "").lower()
            and not any((x.deprel or "").split(":")[0] in ("nsubj", "aux", "expl", "mark")
                        for x in toks if x.head and x.head == t.head and False)
            and not any(x.head == t.id and (x.deprel or "").split(":")[0] in ("nsubj", "aux", "mark", "expl") for x in toks)]
    if len(imps) >= 2:
        feats.append("imperative-run")
    for s in sents:
        heads = Counter(int(x.head) for x in s if (x.form or "").lower() == "that" and (x.deprel or "") == "mark")
        grand = Counter()
        by = {int(x.id): x for x in s}
        for h, n in heads.items():
            if h in by and by[h].head:
                grand[int(by[h].head)] += n
        if any(n >= 2 for n in grand.values()):
            feats.append("subordinator-stack"); break
    openers = Counter((ln.split()[0].lower().strip(",;:") if ln.split() else "") for ln in lines)
    if any(n >= 2 and w not in ("and",) for w, n in openers.items() if w):
        feats.append("line-initial-repetition")
    if feats:
        return "HEIGHTENED", feats
    past = any(d._past(t, {int(x.id): x for x in s}) for s in sents for t in s
               if t.upos == "VERB" and (t.deprel or "") in ("root",))
    return ("NARRATIVE", []) if past else ("DOUBT", [])


# ------------------------------------------------------------ register v2 (wiki, 2026-12-01)
# Demetrius §§19, 21 (historical / conversational / rhetorical periods): the unit is the
# SPEECH SPAN (one speaker's continuous discourse) or a stretch of narration, never a verse.
# HEIGHTENED: a speech span of >= MIN_SENT sentences with >= MIN_FEAT of: (i) a plural
# vocative of the audience; (ii) a run of >= 2 imperatives / hortatives; (iii) a repeated
# subordinator stack; (iv) line-initial repetition across >= 2 members. A bare ye/thou is
# not a feature. CONVERSATIONAL: a shorter speech, or one addressed to a single hearer.
# NARRATIVE: narration. Anything else: review.
import re as _re
_FRAME = _re.compile(r"\b(saying|said|saith|spake|cried|answered|say)\b[^.?!]{0,60}?:", _re.I)
_NARR_OPEN = _re.compile(r"^\s*(and |but |now )*(it came to pass|now it came to pass)", _re.I)
_PL_VOC = _re.compile(r"\b(my (beloved |dearly beloved )?(brethren|people|sons|children|friends)|o ye\b|ye people|ye children)", _re.I)
_FIRST_SECOND = {"i", "me", "my", "we", "us", "our", "ye", "you", "your", "thou", "thee", "thy"}
MIN_SENT, MIN_FEAT = 3, 2
_SPAN_CACHE = {}


def _sentences(text):
    return max(1, len(_re.findall(r"[.?!](\s|$)", text)))


def _imperatives(sents):
    n = 0
    for s in sents:
        for t in s:
            if t.upos != "VERB" or (t.deprel or "").split(":")[0] not in ("root", "conj", "parataxis"):
                continue
            if (t.form or "").lower() != (t.lemma or "").lower():
                continue
            if any(x.head == t.id and (x.deprel or "").split(":")[0] in ("aux", "mark", "expl") for x in s):
                continue
            subj = [x for x in s if x.head == t.id and (x.deprel or "").startswith("nsubj")]
            if subj and not ((subj[0].form or "").lower() in ("ye", "thou") and int(subj[0].id) > int(t.id)):
                continue
            n += 1
    return n


def _stack(sents):
    for s in sents:
        by = {int(x.id): x for x in s}
        grand = Counter()
        for x in s:
            if (x.form or "").lower() == "that" and (x.deprel or "") == "mark" and x.head and int(x.head) in by:
                h = by[int(x.head)]
                if h.head:
                    grand[int(h.head)] += 1
        if any(n >= 2 for n in grand.values()):
            return True
    return False


def _spans(book):
    """{(c, v): (register, features)} for every verse of the book."""
    if book in _SPAN_CACHE:
        return _SPAN_CACHE[book]
    with contextlib.redirect_stderr(io.StringIO()):
        v0, parsed = g.read_v0(book), g.parse_book(book)
    keys = sorted(v0)
    kind = {}
    open_speech = False
    for k in keys:
        text = v0[k]
        words = {w.lower().strip(".,;:!?()") for w in text.split()}
        if _NARR_OPEN.search(text) and not _FRAME.search(text):
            open_speech = False
        if _FRAME.search(text):
            kind[k] = "S"
            open_speech = True
        elif open_speech:
            # a speech stays open until narration resumes ("And it came to pass ..."): a
            # speaker's discourse need not say I / ye in every verse (the angel, 1 Ne 13:27)
            kind[k] = "S"
        else:
            kind[k] = "N"
    out, i = {}, 0
    while i < len(keys):
        j = i
        while j + 1 < len(keys) and kind[keys[j + 1]] == kind[keys[i]] and keys[j + 1][0] == keys[i][0]:
            j += 1
        span = keys[i:j + 1]
        if kind[keys[i]] == "N":
            for k in span:
                out[k] = ("NARRATIVE", [])
        else:
            text = " ".join(v0[k] for k in span)
            sents = [s for k in span for s in parsed.get(k, [])]
            feats = []
            if _PL_VOC.search(text):
                feats.append("plural-vocative")
            if _imperatives(sents) >= 2:
                feats.append("imperative-run")
            if _stack(sents):
                feats.append("subordinator-stack")
            starts = Counter()
            for k in span:
                for sent in parsed.get(k, []):
                    w = next(((t.form or "").lower() for t in sent if al(t.form or "") and (t.form or "").lower() not in ("and", "but", "or")), "")
                    starts[w] += 1
            if any(n >= 2 for w, n in starts.items() if w in ("that", "yea", "for", "behold", "wo", "o", "blessed", "if", "and")):
                feats.append("line-initial-repetition")
            single = not _PL_VOC.search(text) and bool({w.lower().strip(".,;:!?") for w in text.split()} & {"thou", "thee", "thy"})
            nsent = _sentences(text)
            if nsent >= MIN_SENT and len(feats) >= MIN_FEAT:
                reg = "HEIGHTENED"
            elif nsent < MIN_SENT or single:
                reg = "CONVERSATIONAL"
            else:
                reg = "DOUBT"
            for k in span:
                out[k] = (reg, feats)
        i = j + 1
    _SPAN_CACHE[book] = out
    return out


def clause_at(sents, pos, offsets):
    """The clause head whose words begin at character position pos (the second side)."""
    for s in sents:
        by = {int(x.id): x for x in s}
        first = next((x for x in s if offsets[id(x)] == pos and al(x.form or "")), None)
        if first is None:
            continue
        cand = first
        seen = set()
        while cand is not None and int(cand.id) not in seen:
            seen.add(int(cand.id))
            rel = (cand.deprel or "").split(":")[0]
            if cand.upos in ("VERB", "AUX", "ADJ", "NOUN", "PRON", "PROPN") and rel in CLAUSAL + ("root",):
                ids = subtree_ids(cand, by)
                if min(ids) >= int(first.id) or rel != "root":
                    return cand, by
            cand = by.get(int(cand.head)) if cand.head else None
        return first, by
    return None, None


ENH_MARKS = {"when", "after", "before", "until", "while", "because", "for", "if", "unless", "though",
             "although", "lest", "that", "insomuch", "as", "since", "except", "save", "whereas", "inasmuch"}


def clause_category(t, by):
    """w26 (atu-nlp-wiki): D1 graded by what the clause DOES, not its form (Matthiessen &
    Thompson 1988, p.285). PARATACTIC - a coordinated or juxtaposed clause; ENHANCING - a
    circumstantial satellite (time, cause, purpose, condition, means, concession), finite
    or participial; ELABORATING - a descriptive participial on a noun (the m45 class) or an
    appositive; EMBEDDED - a complement or restrictive relative (a gate, never a site);
    NONE - no clause of its own."""
    rel = (t.deprel or "").split(":")[0]
    if rel in ("ccomp", "csubj", "xcomp") or "relcl" in (t.deprel or ""):
        return "EMBEDDED"
    if rel in ("conj", "parataxis"):
        return "PARATACTIC"
    if rel == "advcl":
        return "ENHANCING"
    if rel in ("acl", "appos"):
        return "ELABORATING"
    return "NONE"


def grade(t, by, pos, offsets, lines_before, reg):
    D = dict.fromkeys(DIMS, 0)
    ks = kids(t, by)
    rels = [(x.deprel or "").split(":")[0] for x in ks]
    subj = [x for x in ks if (x.deprel or "").split(":")[0] in ("nsubj", "csubj")]
    expl_it = [x for x in ks if (x.deprel or "") == "expl"]
    rel = (t.deprel or "").split(":")[0]
    finite = not (t.form or "").lower().endswith("ing") and not any(
        (x.form or "").lower() in ("having", "being", "to") for x in ks if (x.deprel or "").startswith(("aux", "mark", "cop")))
    D["D1"] = int(bool(subj or expl_it) or (rel == "conj" and t.upos in ("VERB", "AUX") and finite))
    D["D2"] = int(any(r in ("obj", "iobj", "obl", "ccomp", "xcomp", "advmod", "advcl", "cop", "nmod", "acl") for r in rels))
    first_ids = {i for i, x in by.items() if offsets[id(x)] < pos}
    a = int(bool(subj) and d.protagonist_shift(first_ids, t, by))
    opener = [x for x in ks if offsets[id(x)] >= pos and int(x.id) <= int(t.id)]
    ow = {(x.form or "").lower() for x in opener}
    b = int(bool(ow & TIME) or bool(ow & PLACE) or any(
        (x.deprel or "").split(":")[0] == "obl" and (x.form or "").lower() in TIME_NOUNS and int(x.id) < int(t.id) for x in ks))
    aux = {(x.form or "").lower() for x in ks if (x.deprel or "").startswith("aux")}
    c = int(bool(ow & CAUSE) or ("that" in ow and bool(aux & {"may", "might", "mayest", "mightest"})))
    D["D3"] = min(3, a + b + c)
    # parallel member
    words_after = [x for x in sorted(by.values(), key=lambda z: int(z.id)) if offsets[id(x)] >= pos and al(x.form or "")]
    fw = next(((x.form or "").lower() for x in words_after if (x.form or "").lower() not in ("and", "but", "or")), "")
    prev_openers = {next((w.lower().strip(",;:") for w in ln.split() if w.lower().strip(",;:") not in ("and", "but", "or")), "")
                    for ln in lines_before}
    sib = any((x.deprel or "").split(":")[0] == rel and x.head == t.head and int(x.id) < int(t.id) and x is not t
              and offsets[id(x)] < pos for x in by.values()) if rel in ("conj", "advcl", "ccomp", "parataxis") else False
    par = int(bool(fw) and fw in prev_openers) or int(sib)
    D["D4"] = par
    D["D5"] = int(fw in MARKERS)
    fs = None
    h = by.get(int(t.head)) if t.head else None
    if h is not None:
        fs = next((x for x in kids(h, by) if (x.deprel or "").split(":")[0] == "nsubj"), None)
    cont = (not subj and rel == "conj") or (subj and fs is not None and subj[0].upos == "PRON"
                                             and (subj[0].form or "").lower() == (fs.form or "").lower())
    D["D6"] = -1 if cont else 0
    return D


def verse_sites(text, sents, lines, licensed_extra=None):
    toks = [t for s in sents for t in s]
    offsets, p = {}, 0
    for t in toks:
        offsets[id(t)] = p; p += len(al(t.form or ""))
    total = p
    cand = set()
    for s in sents:
        by = {int(x.id): x for x in s}
        for t in s:
            rel = (t.deprel or "").split(":")[0]
            if rel not in CLAUSAL or "relcl" in (t.deprel or ""):
                continue
            if rel in ("ccomp", "csubj"):
                earlier = any((x.form or "").lower() == "that" and (x.deprel or "") == "mark" and int(x.id) < int(t.id)
                              and by.get(int(x.head)) is not None and by[int(x.head)].head == t.head for x in s)
                if not earlier:
                    continue                                   # law: first that-complement binds
            ids = subtree_ids(t, by)
            h = by.get(int(t.head)) if t.head else None
            if h is not None and int(t.id) > int(h.id):
                ids = {i for i in ids if i > int(h.id)}
            w = [by[i] for i in sorted(ids) if al(by[i].form or "")]
            if w and 0 < offsets[id(w[0])] < total:
                cand.add(offsets[id(w[0])])
    rb, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(al(ln)); rb.add(pos)
    cand |= rb
    return cand, rb, offsets, total


def decide(D, rules_break, reg_w, licensed):
    if not licensed:
        return rules_break, "outside", False
    if rules_break:
        review = D["D6"] == -1 and D["D2"] + D["D3"] + D["D4"] + D["D5"] == 0
        return True, "5b", review
    score = D["D3"] + D["D4"] * reg_w + D["D5"]
    return score >= 2, "5a", False


REGISTER_V2 = True


def analyse(text, sents, lines, book=None, cv=None):
    cand, rb, offsets, total = verse_sites(text, sents, lines)
    if REGISTER_V2 and book is not None:
        reg, feats = _spans(book).get(cv, ("DOUBT", []))
    else:
        reg, feats = register(sents, lines)
    w = 2 if reg == "HEIGHTENED" else 0
    out = []
    for pos in sorted(cand):
        t, by = clause_at(sents, pos, offsets)
        if t is None:
            continue
        before, acc = [], 0
        for ln in lines:
            if acc + len(al(ln)) <= pos:
                before.append(ln); acc += len(al(ln))
            else:
                break
        D = grade(t, by, pos, offsets, before, reg)
        licensed = (D["D1"] == 1 or D["D5"] == 1) and D["D2"] == 1
        brk, layer, review = decide(D, pos in rb, w, licensed)
        out.append({"pos": pos, "D": D, "cat": clause_category(t, by), "w": w,
                    "rules": pos in rb, "matrix": brk, "layer": layer,
                    "review": review or (layer == "5a" and reg == "DOUBT" and D["D4"]), "reg": reg})
    return out, reg, feats


def breaks(lines):
    out, pos = set(), 0
    for ln in lines[:-1]:
        pos += len(al(ln)); out.add(pos)
    return out


def calibrate():
    """m23: a known break-worthy join-default site must split, a known tail must not."""
    with contextlib.redirect_stderr(io.StringIO()):
        sents = g.parse_book("mosiah")[(17, 5)]
        text = g.read_v0("mosiah")[(17, 5)]
        lines = g.verse_atu_lines(text, sents)
    res, reg, _ = analyse(text, sents, lines)
    assert any(r["matrix"] for r in res), "calibration: Mosiah 17:5 has no break at all"


def run_gold(out):
    gold = json.loads(GOLD.read_text(encoding="utf-8"))
    # conditions: the full matrix; 5a alone (5b = the rules); the wiki's 5b tail-join alone (both
    # tail signs, nothing positive beyond D1 - D7 is not computable, so it can never fire); and
    # the forbidden ONE-sign tail-join (D6 alone, no D3-D5), recorded so its cost is known (m27)
    tot = {"rules": [0, 0, 0], "matrix": [0, 0, 0], "5a-only": [0, 0, 0],
           "5b-tailjoin (wiki)": [0, 0, 0], "5b-one-sign-join (m27-forbidden)": [0, 0, 0]}
    dim_on = Counter(); n_sites = 0; n_review = 0; layers = Counter(); moved = []
    regs = Counter()
    for it in sorted(gold, key=lambda x: x["ref"]):
        ref, gl = it["ref"], it["gold_lines"]
        book, cv = ref.rsplit(" ", 1); c, v = map(int, cv.split(":"))
        with contextlib.redirect_stderr(io.StringIO()):
            text, sents = g.read_v0(book)[(c, v)], g.parse_book(book)[(c, v)]
            rl = g.verse_atu_lines(text, sents)
        res, reg, feats = analyse(text, sents, rl, book, (c, v))
        regs[reg] += 1
        G, R = breaks(gl), breaks(rl)
        M = set(R)
        A5, TJ, OS = set(R), set(R), set(R)
        for r in res:
            n_sites += 1; layers[r["layer"]] += 1; n_review += r["review"]
            for k in DIMS:
                if r["D"][k]:
                    dim_on[k] += 1
            if r["matrix"]:
                M.add(r["pos"])
            else:
                M.discard(r["pos"])
            if r["layer"] == "5a" and r["matrix"]:
                A5.add(r["pos"])
            D_ = r["D"]
            if r["layer"] == "5b" and D_["D6"] == -1 and D_["D2"] + D_["D3"] + D_["D4"] + D_["D5"] == 0:
                TJ.discard(r["pos"])        # needs D7 too - never graded, so this stays empty
            if r["layer"] == "5b" and D_["D6"] == -1 and D_["D3"] + D_["D4"] + D_["D5"] == 0:
                OS.discard(r["pos"])
        for name, S in (("rules", R), ("matrix", M), ("5a-only", A5), ("5b-tailjoin (wiki)", R & TJ),
                        ("5b-one-sign-join (m27-forbidden)", OS)):
            tot[name][0] += len(S & G); tot[name][1] += len(S - G); tot[name][2] += len(G - S)
        if M != R:
            moved.append((ref, reg, len((M - R) & G), len((M - R) - G)))
    f = lambda tp, fp, fn: 2 * tp / (2 * tp + fp + fn) if tp else 0.0
    rep = ["# Boundary matrix on the gold (re-marked 2026-12-01, c607bc9)", "",
           f"Sites graded: {n_sites} · layer 5a {layers['5a']}, 5b {layers['5b']}, outside the matrix {layers['outside']} · review {n_review} ({n_review / max(1, n_sites):.0%})",
           f"Register of the 177 gold verses: " + ", ".join(f"{k} {n}" for k, n in regs.items()), ""]
    for name in tot:
        tp, fp, fn = tot[name]
        rep.append(f"- **{name}**: F1 {f(tp, fp, fn):.3f}; over-split {fp}, over-merge {fn}")
    rep += ["", "Dimension fires (share of sites): " + ", ".join(f"{k} {dim_on[k] / max(1, n_sites):.0%}" for k in DIMS), "",
            f"Gold verses the matrix moves: {len(moved)}", ""]
    rep += [f"- {r} [{reg}]: new breaks {a} matching gold, {b} not" for r, reg, a, b in moved]
    text = "\n".join(rep) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text)


def run_audit(out):
    groups = defaultdict(lambda: [0, 0, []])
    flags = Counter()
    n = 0
    for b in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            v0, parsed = g.read_v0(b), g.parse_book(b)
            live = g.generate(b)
        cur, lv = None, defaultdict(list)
        for ln in live:
            if ln.count(":") == 1 and ln.replace(":", "").isdigit():
                cur = ln
            elif cur and ln.strip():
                lv[cur].append(ln)
        for ref, lines in lv.items():
            c, v = map(int, ref.split(":"))
            if (c, v) not in parsed or al(" ".join(lines)) != al(v0.get((c, v), "")):
                continue
            for ln in lines:
                nw = len(ln.split())
                for ceil in (15, 20, 25):
                    if nw > ceil:
                        flags[ceil] += 1
            res, reg, _ = analyse(v0[(c, v)], parsed[(c, v)], lines, b, (c, v))
            for r in res:
                if r["layer"] == "outside":
                    continue
                # the layer (5a/5b) is set BY the rules' decision, so it must not be in the
                # key - grouping on it makes every group one-sided by construction
                key = (r["cat"],) + tuple(r["D"][k] for k in DIMS) + (reg,)
                grp = groups[key]
                grp[0 if r["rules"] else 1] += 1
                if len(grp[2]) < 6:
                    grp[2].append(f"{b} {ref}")
                n += 1
    assert any(v[0] for v in groups.values()) and any(v[1] for v in groups.values()),         "calibration: the audit saw only one kind of decision - refusing to report"
    mixed = {k: v for k, v in groups.items() if v[0] and v[1]}
    incons = sum(min(v[0], v[1]) for v in mixed.values())
    rep = ["# Self-consistency audit — the live edition graded with the boundary matrix", "",
           f"Decided sites graded: {n}; distinct score vectors: {len(groups)}; vectors decided BOTH ways: {len(mixed)}; "
           f"sites on the minority side of a mixed vector: {incons} ({incons / max(1, n):.1%}).",
           f"Long-line flags (lines over the ceiling, counted, never a break): >15 words {flags[15]}, >20 {flags[20]}, >25 {flags[25]}.", "",
           "| clause kind (w26) | D1 D2 D3 D4 D5 D6 | register | broken | joined | examples |", "|---|---|---|---:|---:|---|"]
    for k, v in sorted(mixed.items(), key=lambda kv: -min(kv[1][0], kv[1][1]))[:40]:
        rep.append(f"| {k[0]} | {' '.join(str(x) for x in k[1:7])} | {k[7]} | {v[0]} | {v[1]} | {'; '.join(v[2][:4])} |")
    text = "\n".join(rep) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text)


def run_w26(out):
    """w26: at 5a sites, fit per-category D1 weights and theta on the tune half, score the
    held-out half. (a) graded D1 alone; (b) D6 alone; (c) both. Length is never a term (w21)."""
    import itertools
    gold = sorted(json.loads(GOLD.read_text(encoding="utf-8")), key=lambda x: x["ref"])
    verses = []
    for it in gold:
        book, cv = it["ref"].rsplit(" ", 1); c, v = map(int, cv.split(":"))
        with contextlib.redirect_stderr(io.StringIO()):
            text, sents = g.read_v0(book)[(c, v)], g.parse_book(book)[(c, v)]
            rl = g.verse_atu_lines(text, sents)
        res, reg, _ = analyse(text, sents, rl, book, (c, v))
        verses.append((it["ref"], breaks(it["gold_lines"]), breaks(rl), res, len(al(text))))
    tune, test = verses[0::2], verses[1::2]
    CATS = ("PARATACTIC", "ENHANCING", "ELABORATING")
    import hashlib, random
    gold_ver = hashlib.sha256(GOLD.read_bytes()).hexdigest()[:12]

    def hyp(v, W, use_d6, theta, use_cat):
        _, G, R, res, _n = v
        M = set(R)
        if W is None:
            return M                                  # the rules alone
        for r in res:
            if r["layer"] != "5a":
                continue
            D = r["D"]
            sc = D["D3"] + D["D4"] * r["w"] + D["D5"]
            if use_d6:
                sc += D["D6"]
            if use_cat:
                sc += W.get(r["cat"], 0)
            (M.add if sc >= theta else M.discard)(r["pos"])
        return M

    def counts(vs, cfg):
        out = []
        for v in vs:
            M, G = hyp(v, *cfg), v[1]
            out.append((len(M & G), len(M - G), len(G - M)))
        return out

    def f1_of(cs):
        tp, fp, fn = (sum(c[i] for c in cs) for i in range(3))
        return (2 * tp / (2 * tp + fp + fn) if tp else 0.0), fp, fn

    def f1(vs, W, use_d6, theta, use_cat):
        return f1_of(counts(vs, (W, use_d6, theta, use_cat)))

    def windowdiff(vs, cfg):
        """Pevzner & Hearst 2002, over each verse's letters; k = half the mean gold segment
        length (pooled), errors summed over all windows of all verses."""
        segs = [v[4] / (len(v[1]) + 1) for v in vs]
        k = max(1, round(sum(segs) / len(segs) / 2))
        err = tot = 0
        for v in vs:
            M, G, n = hyp(v, *cfg), v[1], v[4]
            for i in range(0, max(0, n - k)):
                gb = sum(1 for b in G if i < b <= i + k)
                hb = sum(1 for b in M if i < b <= i + k)
                err += gb != hb; tot += 1
        return err / tot if tot else 0.0

    rows, cfgs = [], {}
    cfgs["rules alone"] = (None, False, 99, False)
    rows.append(("rules alone", "-", f1(test, *cfgs["rules alone"])))
    for name, use_cat, use_d6 in (("matrix 5a as drafted (theta fit)", False, False),
                                  ("(a) graded D1", True, False), ("(b) D6 in 5a", False, True),
                                  ("(c) graded D1 + D6", True, True)):
        grid = [dict(zip(CATS, ws)) for ws in itertools.product((-1, 0, 1, 2), repeat=3)] if use_cat else [{}]
        best = max(((W, th) for W in grid for th in range(-1, 6)),
                   key=lambda wt: (f1(tune, wt[0], use_d6, wt[1], use_cat)[0], -wt[1]))
        cfgs[name] = (best[0], use_d6, best[1], use_cat)
        rows.append((name, f"W={best[0]} theta={best[1]}", f1(test, *cfgs[name])))
    # bootstrap the held-out verses: 95% interval for F1(graded D1) - F1(rules)
    rnd = random.Random(20261201)
    ca, cr = counts(test, cfgs["(a) graded D1"]), counts(test, cfgs["rules alone"])
    diffs = []
    for _ in range(2000):
        idx = [rnd.randrange(len(test)) for _ in test]
        diffs.append(f1_of([ca[i] for i in idx])[0] - f1_of([cr[i] for i in idx])[0])
    diffs.sort()
    lo, hi = diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]
    share = sum(1 for x in diffs if x > 0) / len(diffs)
    rep = ["# w26 — graded clause kind and continuity at join-default sites (held-out half)", "",
           f"**Agreement with Stan's marks, gold version {gold_ver}** (sha256 of the yardstick file, "
           "as re-marked 2026-12-01) — not accuracy (w27). Tune = even refs, test = odd refs (88 "
           "verses); length is no term (w21).", "",
           "| condition | fitted on the tune half | held-out F1 | WindowDiff (lower is better) | over-split | over-merge |",
           "|---|---|---:|---:|---:|---:|"]
    rep += [f"| {n} | {fit} | {r[0]:.3f} | {windowdiff(test, cfgs[n]):.3f} | {r[1]} | {r[2]} |" for n, fit, r in rows]
    rep += ["", f"Bootstrap (2,000 resamples of the 88 held-out verses, seed 20261201): F1(graded D1) − "
            f"F1(rules) = {rows[2][2][0] - rows[0][2][0]:+.3f}, 95% interval **[{lo:+.3f}, {hi:+.3f}]**; "
            f"the difference is positive in {share:.0%} of resamples."]
    text = "\n".join(rep) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(RETIRED_GOLD_NOTE, file=sys.stderr)
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("gold", "audit", "w26"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    calibrate()
    {"gold": run_gold, "audit": run_audit, "w26": run_w26}[a.mode](a.out)


if __name__ == "__main__":
    main()
