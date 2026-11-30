"""Mosiah trial of the approved decisions (a1-a4, a11, a12b, a14c, a15, stranded leaders).
Read-only on the repo: rules are applied as IN-MEMORY patches; pins are bypassed in both
runs so the comparison is rules-vs-rules. Writes a markdown report to <out_md>.

Usage: python mosiah_trial.py <repo> <out_md> [short_threshold_words=12] [book=mosiah]
"""
import os, re, sys, io, contextlib, json
from collections import Counter, defaultdict
from pathlib import Path

repo, out_md = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
SHORT = int(sys.argv[3]) if len(sys.argv) > 3 else 12
BOOK = sys.argv[4] if len(sys.argv) > 4 else "mosiah"
os.environ["BOFM_BYPASS_OVERRIDES"] = "1"
sys.path.insert(0, str(repo / "5-machinery" / "scripts"))
import bofm_v1_fabric as fab  # noqa: E402
import bofm_generate as g     # noqa: E402
import bofm_decisions         # noqa: E402
# The decisions now live in the production code (bofm_decisions.py, 2026-11-30). This
# trial applies them itself as patches, so switch the production copy OFF here — the
# trial must patch the mechanical pipeline, never stack on top of the ported rules.
bofm_decisions.ACTIVE["on"] = False

TRIAL = {"on": False}
SPLIT_HEADS = set()            # id() of tokens the trial split off (a14 / a12)
MODALS = {"may", "might", "shall", "should", "will", "would", "can", "could", "must"}
R26_HEADS = {"expedient", "needful", "necessary", "wisdom", "possible", "desirous",
             "impossible", "better", "well", "requisite"}
WORD = re.compile(r"[A-Za-z']+")
_i = fab._i

# ---------------------------------------------------------------- a14 + a11 + a12 (fabric)
orig_ich = fab.is_clause_head
def kids(tok, by_id):
    return [c for c in by_id.values() if _i(c.head) == _i(tok.id)]

def trial_ich(tok, by_id=None):
    res = orig_ich(tok, by_id)
    if not TRIAL["on"] or by_id is None:
        return res
    if res:
        # a22(c): reason-"for" INSIDE a sentence, hanging on its main clause, behaves like
        # "because" under a21 - join by default, split only for a structural reason.
        # A sentence-initial "For" is the root of its own sentence and never reaches here.
        if (tok.deprel or "").split(":")[0] in ("advcl", "parataxis", "conj"):
            ks = kids(tok, by_id)
            has_for = any((c.form or "").lower() == "for" and
                          ((c.deprel or "") in ("mark", "cc") or c.upos in ("SCONJ", "CCONJ"))
                          for c in ks)
            own = any((c.deprel or "").split(":")[0] in ("nsubj", "csubj") for c in ks)
            head = by_id.get(_i(tok.head))
            for_tok = next((c for c in ks if (c.form or "").lower() == "for"), None)
            prev_tok = by_id.get(_i(for_tok.id) - 1) if for_tok is not None else None
            sentence_start = prev_tok is not None and (prev_tok.form or "") in (".", "?", "!")
            if sentence_start:
                return res        # "…bands. For I am Ammon…" - a new sentence stands (a22c)
            if has_for and own and head is not None and _i(tok.id) > _i(head.id):
                sub = _subtree(tok, by_id)
                clause = " ".join(t.form for t in sorted(sub, key=lambda x: _i(x.id))[:7])
                reason = a21_reason(tok, head, sub, ["for"], by_id)
                if reason:
                    A21_LOG[(STATE["verse"], clause)] = reason
                    return True
                A22_JOINED[(STATE["verse"], clause)] = True
                return False
        return res
    if (tok.deprel or "").split(":")[0] != "advcl":
        return res
    ks = kids(tok, by_id)
    marks = [(c.form or "").lower() for c in ks
             if (c.deprel or "") in ("mark", "fixed") or c.upos == "SCONJ"
             or (c.deprel or "").split(":")[0] == "advmod"]
    own_subj = any((c.deprel or "").split(":")[0] in ("nsubj", "csubj") for c in ks)
    participial = any((c.deprel or "").startswith("aux") and (c.form or "").lower() in ("having", "being") for c in ks)
    if not own_subj or participial:
        return res
    head = by_id.get(_i(tok.head))
    if head is None:
        return res
    # Guard: only split a clause that is ONE unbroken piece with no clause of its own
    # inside it (else the split exposes inner breaks and shatters it - Mosiah 2:18).
    sub = [tok]
    frontier = [tok]
    while frontier:
        nxt = []
        for t in frontier:
            nxt += kids(t, by_id)
        sub += nxt
        frontier = nxt
    ids = sorted(_i(t.id) for t in sub)
    if ids[-1] - ids[0] + 1 != len(ids):
        return res
    trailing = _i(tok.id) > _i(head.id)
    # the inner-clause guard applies to a FRONTED if-clause only (the 2:18 shattering);
    # a trailing because/that clause may contain its own coordinated verbs and still split
    if not trailing and any(orig_ich(t, by_id) for t in sub if t is not tok):
        return res
    modal = any((c.deprel or "").startswith("aux") and (c.lemma or c.form or "").lower() in MODALS for c in ks)
    if trailing and (head.lemma or "").lower() not in R26_HEADS:
        if "because" in marks or "insomuch" in marks or ("that" in marks and modal):
            # a21: JOIN by default; split only for a structural reason; never under negation
            reason = a21_reason(tok, head, sub, marks, by_id)
            if reason:
                SPLIT_HEADS.add(id(tok))
                A21_LOG[(STATE["verse"], " ".join(t.form for t in sorted(sub, key=lambda x: _i(x.id))[:7]))] = reason
                return True
            return res
    if not trailing and "if" in marks:
        head_subj = any((c.deprel or "").split(":")[0] in ("nsubj", "csubj", "expl")
                        for c in kids(head, by_id))
        in_complement = (head.deprel or "").split(":")[0] in ("ccomp", "csubj", "xcomp")
        if head_subj and not in_complement:       # "I know / if …" stays: the if starts what is known
            SPLIT_HEADS.add(id(tok))
            return True
    return res

# ---------------------------------------------------------------- a21 structural tests
A21_LOG = {}
A22_JOINED = {}
STATE = {"verse": ""}
NEG = {"not", "never", "neither", "nor", "no"}

def _subtree(t, by_id):
    out, frontier = [t], [t]
    while frontier:
        nxt = []
        for f in frontier:
            nxt += kids(f, by_id)
        out += nxt
        frontier = nxt
    return out

def a21_reason(tok, head, sub, marks, by_id):
    if any((c.lemma or c.form or "").lower() in NEG for c in kids(head, by_id)):
        return None                                   # negation scope: never split (2:15)
    first, last = min(_i(t.id) for t in sub), max(_i(t.id) for t in sub)
    toks = sorted(by_id.values(), key=lambda x: _i(x.id))
    # (iv) hinge: the next word after the clause is therefore / wherefore (20:15)
    after = [t for t in toks if _i(t.id) > last and t.upos != "PUNCT"]
    if after and (after[0].lemma or after[0].form or "").lower() in ("therefore", "wherefore"):
        return "hinge into therefore/wherefore"
    # (i) stack: the clause right before this one is also a that-clause (4:27, 18:9)
    if "that" in marks:
        before = [t for t in toks if _i(t.id) < first and t.upos not in ("PUNCT", "CCONJ")]
        if before:
            p = before[-1]
            seen = set()
            while p is not None and _i(p.id) not in seen:
                seen.add(_i(p.id))
                if any((c.deprel or "") == "mark" and (c.form or "").lower() == "that" for c in kids(p, by_id)):
                    return "stack of that-clauses"
                if p is head:
                    break
                p = by_id.get(_i(p.head))
    # (ii) parallel series: two or more trailing because-clauses in the sentence (10:14)
    if "because" in marks or "for" in marks:
        n = 0
        for t in toks:
            if (t.deprel or "").split(":")[0] in ("advcl", "parataxis", "conj") and _i(t.head) is not None \
               and _i(t.id) > _i(t.head) \
               and any((c.form or "").lower() in ("because", "for") for c in kids(t, by_id)):
                n += 1
        if n >= 2:
            return "parallel series of because/for-clauses"
    # (iii) list scope: the main clause carries a series of 3+ members (10:5)
    # only series members BEFORE the clause count: a purpose covers a list that precedes
    # it (10:5 spin, toil, work…), not clauses that follow it (29:20 …; and because…)
    if sum(1 for c in kids(head, by_id)
           if (c.deprel or "").split(":")[0] == "conj" and _i(c.id) < first) >= 2:
        return "scoped over a list"
    # (iii-b) a23: a REASON (for / because) that explains a whole multi-clause statement -
    # the statement before it already contains a clause of its own (that-clause, relative
    # clause, second verb). A reason explaining one plain clause still joins.
    if "because" in marks or "for" in marks:
        tsub = {id(x) for x in sub}
        # the parse hangs the reason on the NEAREST verb; if that verb is itself subordinate
        # (1:10: "for…proclaim" -> "that…they may be gathered"), test the whole statement
        top, seen = head, set()
        while (top.deprel or "").split(":")[0] in ("advcl", "ccomp", "xcomp", "acl", "csubj") \
                and _i(top.id) not in seen and by_id.get(_i(top.head)) is not None:
            seen.add(_i(top.id))
            top = by_id.get(_i(top.head))
        for x in _subtree(top, by_id):
            if x is top or id(x) in tsub or _i(x.id) is None or _i(x.id) > first:
                continue
            rel = (x.deprel or "").split(":")[0]
            # a real clause: a verb, or a predicate with its own subject / copula -
            # not a bare naming complement ("they called the valley Alma", 24:20)
            clausal = x.upos in ("VERB", "AUX") or any(
                (c.deprel or "").split(":")[0] in ("nsubj", "cop") for c in kids(x, by_id))
            if clausal and (rel in ("ccomp", "advcl", "acl", "csubj", "xcomp", "parataxis") or rel == "conj"):
                return "explains a multi-clause statement"
    return None

orig_val = g.verse_atu_lines
def traced_val(verse_text, sentences, *a, **k):
    STATE["verse"] = verse_text
    return orig_val(verse_text, sentences, *a, **k)
g.verse_atu_lines = traced_val
fab.is_clause_head = trial_ich

# keep trial-split clauses from being pulled FORWARD by the word-based frame backup
orig_iff = g._is_forward_frame
def trial_iff(seg):
    if TRIAL["on"] and any(id(t) in SPLIT_HEADS for t in seg["toks"]):
        return False
    return orig_iff(seg)
g._is_forward_frame = trial_iff

# ---------------------------------------------------------------- a1 / a2 / a4 (markers)
orig_reg = set(g._MARKER_REGISTRY)
orig_cce = g._colon_closure_eligible
SUBORD = {"as", "that", "if", "so", "though", "when", "while", "until", "because"}
LEAD_SKIP = {"yea", "even", "and", "or", "rather", "lo"}

def content(toks):
    return [t for t in toks if WORD.search(t.form or "")]

def trial_cce(toks, j):
    if not TRIAL["on"]:
        return orig_cce(toks, j)
    m = (toks[j].form or "").lower()
    if m not in ("even", "wo", "lo") and orig_cce(toks, j):
        return True                           # existing yea / or rather path unchanged
    after = content(toks[j:])
    rest = [t for t in after if (t.form or "").lower() not in LEAD_SKIP]
    if len(rest) < 2:                         # a new line must carry more than markers
        return False
    before = content(toks[:j])
    prev = before[-1] if before else None
    if m == "even":
        if prev is not None and (prev.form or "").lower() in ("yea", "and"):
            return False                      # stacked: break before yea, not here
        if prev is not None and (prev.upos in ("VERB", "AUX", "ADP", "DET", "PART", "SCONJ")
                                 or (prev.deprel or "").startswith("nsubj")):
            return False                      # plain adverb: "pay even one senine",
                                              # "he will not even suffer", "he even..."
        nxt = after[1] if len(after) > 1 else None
        if nxt is not None and (nxt.form or "").lower() in SUBORD:
            third = after[2] if len(after) > 2 else None
            degree = (nxt.form or "").lower() == "so" and third is not None \
                and third.upos in ("ADJ", "ADV", "DET", "NUM")
            if not degree:                    # "even as / even so if…": clause rules decide;
                return False                  # but "even so many" (4:29) is an amplifier
    return m in ("yea", "even", "wo", "lo")
g._colon_closure_eligible = trial_cce

# ---------------------------------------------------------------- a18 (amplifier closes on resumption)
AMP = {"yea", "even", "lo", "wo"}
orig_ms = g._marker_split

def _seg_root(t, ids):
    seen, cur = set(), t
    while str(cur.head) in ids and str(cur.id) not in seen:
        seen.add(str(cur.id)); cur = ids[str(cur.head)]
    return cur

def trial_ms(segs):
    out = orig_ms(segs)
    if not TRIAL["on"]:
        return out
    res = []
    for idx, seg in enumerate(out):
        toks = seg["toks"]
        cont = content(toks)
        is_or_rather = len(cont) > 1 and (cont[0].form or "").lower() == "or" and (cont[1].form or "").lower() == "rather"
        if not cont or ((cont[0].form or "").lower() not in AMP and not is_or_rather):
            res.append(seg); continue
        ids = {str(t.id): t for t in toks}
        m = cont[0]
        rm = _seg_root(m, ids)
        prev_toks = out[idx - 1]["toks"] if idx > 0 else []
        cut, seen_amp = None, False
        for k, t in enumerate(toks):
            if not WORD.search(t.form or ""):
                continue
            r = _seg_root(t, ids)
            if r is rm:
                seen_amp = True; continue
            if seen_amp:
                # resumption = this piece belongs to the main thought, in EITHER direction:
                # (1) it hangs on a word before the marker ("…suffered…, even…, not knowing"),
                # (2) words before the marker hang on it ("And I, even I, …, am no better").
                piece = {str(x.id) for x in toks if _seg_root(x, ids) is r}
                try:
                    back = 0 < int(r.head) < int(m.id)
                except (TypeError, ValueError):
                    back = False
                fwd = any(str(p.head) in piece for p in prev_toks
                          if _i(p.id) is not None and _i(p.id) < _i(m.id))
                if back or fwd:
                    cut = k
                break
        if cut is None:
            # "X, even X, … <predicate>": the amplified word is itself the SUBJECT of what
            # follows (Mosiah 2:26 "And I, even I, whom ye call your king, am no better…").
            # The interjection ends where that word's own phrase ends; the predicate resumes.
            h = ids.get(str(m.head))
            prev_words = [x for x in prev_toks if WORD.search(x.form or "")]
            repeats = bool(prev_words) and h is not None and \
                (prev_words[-1].form or "").lower() == (h.form or "").lower()
            if repeats and h is not None and (h.deprel or "").startswith("nsubj") and str(h.head) in ids:
                sub, frontier = {str(h.id)}, [h]
                while frontier:
                    nxt = [x for x in toks if str(x.head) in {str(f.id) for f in frontier}
                           and str(x.id) not in sub]
                    sub |= {str(x.id) for x in nxt}
                    frontier = nxt
                last = max(int(x) for x in sub)
                for k, t in enumerate(toks):
                    if WORD.search(t.form or "") and int(t.id) > last:
                        cut = k
                        break
        if cut is not None and len(content(toks[:cut])) >= 3 and len(content(toks[cut:])) >= 3:
            res.append({"aid": seg["aid"], "lo": seg["lo"], "hi": toks[cut].start, "toks": toks[:cut]})
            res.append({"aid": seg["aid"], "lo": toks[cut].start, "hi": seg["hi"], "toks": toks[cut:]})
        else:
            res.append(seg)
    return res
g._marker_split = trial_ms

# ---------------------------------------------------------------- run both
def run(on):
    TRIAL["on"] = on
    g._MARKER_REGISTRY = (orig_reg | {"even", "wo", "lo"}) if on else orig_reg
    with contextlib.redirect_stderr(io.StringIO()):
        lines = g.generate(BOOK, stage="v2")
    out, ref = {}, None
    for ln in lines:
        s = ln.strip()
        if re.fullmatch(r"\d+:\d+", s):
            ref = s; out[ref] = []
        elif s and ref:
            out[ref].append(ln.rstrip())
    return out

base, raw = run(False), run(True)
if os.environ.get("TRIAL_DEBUG_REF"):
    _r = os.environ["TRIAL_DEBUG_REF"]
    print("BASE:", *base.get(_r, []), sep="\n  ")
    print("RAW TRIAL (before post-passes):", *raw.get(_r, []), sep="\n  ")

# ---------------------------------------------------------------- post-passes
LEADERS = {"yea", "even", "and", "or", "but", "nor", "behold", "lo", "now", "for",
           "wherefore", "therefore", "that"}   # "that": a17 - a joining that never ends a line
TRAIL_RE = re.compile(r"((?:\b(?:" + "|".join(LEADERS) + r")\b[\s,;:—-]*)+)$", re.I)

def words(s):
    return WORD.findall(s)

def alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

def starts(lines):
    out, pos = [], 0
    for ln in lines:
        out.append(pos); pos += len(alnum(ln))
    return out

def opener(line):
    w = [x.lower() for x in words(line)]
    while w and w[0] in ("and", "but", "now", "o"):
        w = w[1:]
    if w[:2] == ["or", "rather"]:
        return "or rather"
    return w[0] if w else ""

TAG = {"yea": "a1 yea", "or rather": "a1 or rather", "lo": "a1 lo", "even": "a2 even",
       "wo": "a4 wo", "because": "a21 reason (structural split)", "for": "reason-for (code as is; a22)",
       "that": "a21 purpose (structural split)", "insomuch": "a21 result (structural split)",
       "if": "a12 if-clause"}
JOINABLE = {"if"}          # a21 retired the length test for reason/purpose; a12 keeps an interim one

trial, gmoves, joins, candidates = {}, defaultdict(set), [], []
# a17 detectors (FIRST VERSION, text-level - a production version should use the parse +
# the deixis test): the speaker's own present-tense "I/we say/declare/testify (unto you)
# (that)" at the END of a line joins the next line; a past/third-person frame
# (said/saith/spake/cried/answered/saying) followed by a capitalised quotation splits.
OWN_FRAME = re.compile(r"(?i)\b(?:I|we)\s+(?:do\s+|would\s+|will\s+)?(?:say|declare|testify|speak|tell)\b(.*)$")
QUOTE_FRAME = re.compile(r"\b(?:said|saith|spake|cried|answered|saying|says)\b"
                         r"(?:\s+(?:unto|to)\s+(?:him|her|them|me|us|you|thee|the\s+\w+|\w+)"
                         r"(?:,?\s+and\s+(?:also\s+)?unto\s+\w+(?:\s+\w+)?)?)?\s*:\s*(?=[A-Z])", re.I)
a17_joined, a17_split = defaultdict(set), defaultdict(set)
for ref, lines in raw.items():
    L = list(lines)
    # a17 (i): own-words frame at the end of a line joins what follows
    i = 0
    while i < len(L) - 1:
        m = OWN_FRAME.search(L[i])
        if m and len(words(m.group(1))) <= 4 and not re.search(r"[.?!]\s*$", L[i]):
            L[i] = L[i].rstrip() + " " + L[i + 1].lstrip()
            del L[i + 1]
            a17_joined[ref].add(L[i])
            continue
        i += 1
    # a17 (ii): a quotation starts its own line
    i = 0
    while i < len(L):
        m = QUOTE_FRAME.search(L[i])
        if m and len(words(L[i][:m.end()])) >= 2 and len(words(L[i][m.end():])) >= 3:
            head, tail = L[i][:m.end()].rstrip(), L[i][m.end():].lstrip()
            L[i:i + 1] = [head, tail]
            a17_split[ref].add(tail)
            i += 1
        i += 1
    # G: move stranded leaders to the start of the next line
    for i in range(len(L) - 1):
        m = TRAIL_RE.search(L[i])
        if not m or not re.search(r"[A-Za-z]", L[i][:m.start()]):
            continue
        tail = m.group(1)
        if re.search(r"[.?!;]\s*$", tail):            # "Yea." / "and behold;" - leave
            continue
        if re.search(r"(?i)\bthat\s*:\s*$", tail):    # "thou saidst that:" before a quotation - leave
            continue
        if re.match(r"(?i)\s*now\b", tail) and re.search(r"(?i)\b(until|till|since|from|unto|even)\s*$", L[i][:m.start()]):
            continue                                   # "…until now," - an adverb, not a leader (1:6)
        if re.search(r"\b(say|saith|said)\b", L[i], re.I) and tail.strip(" ,;:").lower() in ("yea", "nay"):
            continue
        L[i] = L[i][:m.start()].rstrip()
        L[i + 1] = tail.strip() + " " + L[i + 1].lstrip()
        gmoves[ref].add(i + 1)
    # short-join: a NEW boundary opened by a14/a12 markers rejoins when short
    bstarts = set(starts(base.get(ref, [])))
    i = 1
    while i < len(L):
        st = starts(L)[i]
        op = opener(L[i])
        if st not in bstarts and op in JOINABLE and i not in gmoves[ref]:
            n = len(words(L[i - 1])) + len(words(L[i]))
            candidates.append((ref, op, n, L[i - 1], L[i]))
            if n <= SHORT:
                joins.append((ref, op, n))
                L[i - 1] = L[i - 1].rstrip() + " " + L[i].lstrip()
                del L[i]
                continue
        i += 1
    # tiny-line net: a line the trial created with fewer than 3 words merges forward
    i = 0
    while i < len(L) and len(L) > 1:
        bst = set(starts(base.get(ref, [])))
        st = starts(L)
        end_new = (i + 1 < len(L) and st[i + 1] not in bst)
        # a20(b): "And I, / even I, …" - a bare subject may stand when the next line is an
        # amplifier that repeats it (X, even X)
        nw = [w.lower() for w in words(L[i + 1])] if i + 1 < len(L) else []
        cw = [w.lower() for w in words(L[i])]
        x_even_x = len(nw) >= 2 and nw[0] == "even" and cw and nw[1] == cw[-1]
        if len(words(L[i])) < 3 and not x_even_x and (st[i] not in bst or end_new) and L[i] not in base.get(ref, []):
            if i + 1 < len(L):
                L[i + 1] = L[i].rstrip() + " " + L[i + 1].lstrip()
            else:
                L[i - 1] = L[i - 1].rstrip() + " " + L[i].lstrip()
            del L[i]
            continue
        i += 1
    trial[ref] = L

# ---------------------------------------------------------------- attribution
pins = json.loads((repo / "data/text-files/v2-adjudicated/overrides.json").read_text(encoding="utf-8"))
tagcount, changed, removed_unexplained = Counter(), [], []
_bbt = {alnum(" ".join(v)): r for r, v in base.items()}
a22_refs = {_bbt.get(alnum(v)) for (v, _c) in A22_JOINED}
for ref, L in trial.items():
    B = base.get(ref, [])
    if L == B:
        continue
    bset, tst = set(starts(B)), starts(L)
    blen = {s: len(alnum(b)) for s, b in zip(starts(B), B)}
    tags = []
    for i, ln in enumerate(L):
        if ln in B:
            tags.append("")
        elif ln in a17_split[ref]:
            tags.append("a17 quotation starts its own line"); tagcount["a17 quotation starts its own line"] += 1
        elif ln in a17_joined[ref]:
            tags.append("a17 speaker's own words joined"); tagcount["a17 speaker's own words joined"] += 1
        elif i in gmoves[ref] and tst[i] not in bset:
            tags.append("G stranded word moved"); tagcount["G stranded word moved"] += 1
        elif tst[i] not in bset:
            t = None
            if i > 0 and (opener(L[i - 1]) in ("yea", "even", "lo", "wo", "or rather")) \
               and opener(ln) not in ("yea", "even", "lo", "wo", "or rather"):
                t = "a18 main thought resumes"
            t = t or TAG.get(opener(ln))
            if t is None and i > 0 and re.search(r"(?i)^\W*(?:\w+\W+){0,2}?if\b", L[i - 1]):
                t = "a12 main clause after if"
            if t is None and i > 0 and opener(L[i - 1]) in ("yea", "even", "lo", "wo"):
                t = "a18 main thought resumes"
            if t is None:
                t = "knock-on (a neighbouring split moved this break)"
            tags.append(t); tagcount[t] += 1
        else:
            grew = len(alnum(ln)) > blen.get(tst[i], 10 ** 9)
            if grew and ref in a22_refs:
                t = "a22 for-clause joined"
                tags.append(t); tagcount[t] += 1
            else:
                tags.append("(joined)" if grew else "(shortened)")
    gone = [p for p in bset - set(tst)]
    if gone and not gmoves[ref] and not a17_joined[ref] and ref not in a22_refs:
        removed_unexplained.append(ref)
    changed.append((ref, B, L, tags))

def chapnum(ref):
    c, v = ref.split(":"); return int(c), int(v)
changed.sort(key=lambda x: chapnum(x[0]))

nb, nt = sum(len(v) for v in base.values()), sum(len(v) for v in trial.values())
wb = sum(len(words(l)) for v in base.values() for l in v)

# ---------------------------------------------------------------- a15 review list
A15 = re.compile(r"\b(since|seeing(?: that)?|inasmuch as|insomuch as|forasmuch as|for that|considering that|as)\b", re.I)
SUBJ = re.compile(r"^(?:he|she|it|they|i|we|ye|thou|the|this|these|those|my|our|his|their|there|men|man|god)\b", re.I)
EXCL = re.compile(r"\b(even as|so as|as many as|as well as|as it were|as to|as the lord liveth|as thy soul liveth|as i live|as the lord god liveth)\b", re.I)
review = []
for ref, L in trial.items():
    for ln in L:
        for m in A15.finditer(ln):
            if not re.search(r"[A-Za-z]", ln[:m.start()]):
                continue                          # starts the line: not mid-line
            w = m.group(1).lower()
            if w == "as":
                after = ln[m.end():].lstrip(" ,")
                if not SUBJ.match(after) or EXCL.search(ln[max(0, m.start() - 8):m.end() + 25]):
                    continue
            review.append((ref, w, ln))

# ---------------------------------------------------------------- report
R = []
R.append(f"# {BOOK.title()} trial — approved rules applied (2026-11-30)\n")
R.append("**Nothing here is deployed or committed.** The rules were applied as in-memory "
         "patches to the current code; hand-pins were switched off in both runs, so "
         "*before* = what the rules give today and *after* = what the approved rules give. "
         "Verses marked 📌 are hand-pinned: the site shows the pin, not either version.\n")
R.append(f"Decisions applied: a1 (*yea / lo / or rather* amplifiers), a2 (*even*), a4 (*wo*), "
         f"**a21** (a trailing *because / that…may / insomuch* clause **joins by default** and "
         f"splits only for a structural reason — a stack of *that*-clauses, a parallel series, "
         f"scope over a list, or a hinge into *therefore* — and never under a negation), a12(b) "
         f"(an *if*-clause before its main clause may stand when both halves have their own "
         f"subject; interim length test ≤ {SHORT} words → joined), **a22(c)** (reason-*for* "
         f"inside a sentence behaves like *because* — joins by default; *For* starting a "
         f"sentence stands), the "
         f"stranded-leader fix (G), a17 (a quotation starts its own line; the speaker's own "
         f"*I say unto you* joins what follows), a18 (an amplifier closes where the main "
         f"thought resumes), and a15 (review list below). a3 was reversed by a17; *verily* has "
         f"{sum(1 for v in trial.values() for l in v if re.search(r'(?i)verily', l))} "
         f"occurrence(s) in this book.\n")
R.append("## Summary\n")
R.append(f"| | before | after |\n|---|---:|---:|\n| lines | {nb} | {nt} |\n"
         f"| average words per line | {wb/nb:.1f} | {wb/nt:.1f} |\n"
         f"| verses changed | | {len(changed)} of {len(trial)} |\n")
R.append("\n| new line opened by | count |\n|---|---:|")
for k, n in tagcount.most_common():
    R.append(f"| {k} | {n} |")
R.append(f"\nVerses where a line break disappeared with no explanation (side effects to check): "
         f"{', '.join(removed_unexplained) or 'none'}.\n")

R.append("## What this trial does not cover — read before judging it\n")
R.append("- **Rules already in the rulebook but not in the code** are not added here, so some "
         "of Stan's 2026-11-30 hand edits to chapter 18 do not appear: the three-or-more list "
         "rule (18:8 *to come / to be called / willing to bear*; 18:9 *comfort / and to "
         "stand*) and noun + *that* binding (18:10 *as a witness before him that ye have "
         "entered…*). Those are code-vs-rulebook fixes, separate from these decisions.\n"
         "- **a17's detectors are text-level first versions.** *Own words*: a present-tense "
         "*I/we say / declare / testify (unto you) (that)* at the end of a line joins the next "
         "line. *Quotation*: a past or third-person speech verb (*said, saith, spake, cried, "
         "answered, saying*) followed by a capitalised quotation after a colon starts a new "
         "line — the colon here is a stand-in for the deixis test (does the *I/you* change?), "
         "which a production version must take from the parse, since punctuation has no force.\n"
         "- **Detectors are first versions.** The *even* test is grammatical but heuristic. The "
         "stranded-word move skips a word followed by a full stop or semicolon (*\"Yea.\"* as an "
         "answer, *\"and behold;\"* as a verb) — a punctuation guard used only for this cleanup, "
         "never to decide a break; a production version should use the parse.\n"
         f"- **Length decides nothing for reason/purpose clauses (a21).** *If*-clauses (a12) still "
         f"use an interim test — joined when the combined line is ≤ {SHORT} words, set from "
         "Stan's Mosiah 2:21 call (16 words, joined). Whether *if*-clauses should get a21's "
         "structural treatment too is open.\n"
         f"- **a22:** {len(A22_JOINED)} reason-*for* clauses inside a sentence were joined to "
         "their main clause (lines marked `a22 for-clause joined`). Reason-*for* that the parse "
         "mis-tags as a preposition (*\"for behold\"*, *\"for he\"* — about a third, per the "
         "causal-marker audit) is not reached by this yet.\n"
         "- **a21's structural tests are first versions:** stack = the clause just before is also "
         "a *that*-clause; parallel = two or more trailing *because*-clauses in the sentence "
         "(a chiastic *because…/…because* pair, as in 29:20, does not count); list = the main "
         "clause carries a series of 3+ members; hinge = the next word is *therefore / "
         "wherefore*; negation = the main clause carries *not / never / neither / nor / no*.\n"
         "- 📌 verses are hand-pinned; the site shows the pin. They are sorted under a13.\n"
         "- **A case to look at.** *Mosiah 15:7*: *\"the flesh becoming subject / even unto "
         "death,\"* separates *subject* from the phrase it needs (*subject unto death*) — the "
         "*even* test should probably not fire when the amplifier is the word's required "
         "complement.\n")
base_by_text = {alnum(" ".join(v)): r for r, v in base.items()}
# a5 detector: lines that GREW through a join and now run long - flagged, never auto-split
FLAG_AT = 25
flagged = []
for ref, B, L, tags in changed:
    for ln, t in zip(L, tags):
        n = len(words(ln))
        if n > FLAG_AT and (t.startswith("a22") or t.startswith("a17 speaker") or t == "(joined)"):
            flagged.append((ref, n, t, ln.strip()))
R.append(f"## Flagged for a human (a5 length detector) — joined lines over {FLAG_AT} words\n")
R.append(f"Lines that a join (a22 *for*, a17 *I say unto you*) made longer and that now exceed "
         f"{FLAG_AT} words (≈ the 35-syllable limit in Marschall's research). Length never "
         f"splits a line by itself (a5); these are listed so a person can judge whether the "
         f"join over-merges. {len(flagged)} lines.\n")
for ref, n, t, ln in sorted(flagged, key=lambda x: -x[1]):
    R.append(f"- **{ref}** · {n} words · `{t}` · {ln}")
R.append("")
R.append("## a21 — every structural split, and its reason\n")
R.append("Each reason or purpose clause the approved rules split off, with the structural "
         "reason that licensed it. All others stay joined to their main clause.\n")
a21_rows = sorted(((base_by_text.get(alnum(v), "?"), why, c) for (v, c), why in A21_LOG.items()),
                  key=lambda x: chapnum(x[0]) if x[0] != "?" else (999, 0))
R.append("| reason | count |\n|---|---:|")
for why, n in Counter(w for _, w, _ in a21_rows).most_common():
    R.append(f"| {why} | {n} |")
R.append("")
for r, why, c in a21_rows:
    R.append(f"- **{r}** · {why} · *{c.strip(' ,;:')} …*")
R.append(f"\n## If-clauses (a12) — interim length test\n")
R.append(f"Every new break before or after an *if*-clause, with the length of the line it "
         f"would rejoin. At the interim setting (≤ {SHORT} words) "
         f"{len(joins)} of {len(candidates)} rejoined.\n")
buckets = Counter(("≤8" if n <= 8 else "9–12" if n <= 12 else "13–16" if n <= 16 else "17–20" if n <= 20 else "21+") for _, _, n, _, _ in candidates)
R.append("| combined words | breaks |\n|---|---:|")
for b in ("≤8", "9–12", "13–16", "17–20", "21+"):
    R.append(f"| {b} | {buckets[b]} |")
R.append("\n**Borderline cases (9–16 words)** — where the threshold actually bites:\n")
for ref, op, n, a, b in sorted(candidates, key=lambda x: x[2]):
    if 9 <= n <= 16:
        R.append(f"- **{ref}** ({n} words, {'joined' if n <= SHORT else 'split'}): *{a.strip()}* / *{b.strip()}*")

R.append("\n## a15 review list — possible reason clauses a human should judge\n")
R.append("Found by text pattern (a human decides; the parse cannot tell these senses apart). "
         "Mid-line only.\n")
for ref, w, ln in sorted(review, key=lambda x: chapnum(x[0])):
    R.append(f"- **{ref}** · *{w}* · {ln.strip()}")

R.append("\n## Every changed verse\n")
for ref, B, L, tags in changed:
    pin = " 📌" if f"{BOOK} {ref}" in pins else ""
    R.append(f"### {ref}{pin}\n")
    R.append("*before*\n")
    for ln in B:
        R.append(f"> {ln.strip()}  ")
    R.append("\n*after*\n")
    for ln, t in zip(L, tags):
        R.append(f"> {ln.strip()}" + (f"  « `{t}`" if t else "") + "  ")
    R.append("")

out_md.write_text("\n".join(R) + "\n", encoding="utf-8")
if os.environ.get("TRIAL_DUMP"):
    Path(os.environ["TRIAL_DUMP"]).write_text(json.dumps({"base": base, "trial": trial}, indent=0), encoding="utf-8")
print(f"lines {nb} -> {nt}; verses changed {len(changed)}/{len(trial)}; "
      f"short joins {len(joins)}/{len(candidates)}; review {len(review)}")
print("tags:", dict(tagcount))
print("unexplained removals:", removed_unexplained[:20], len(removed_unexplained))
