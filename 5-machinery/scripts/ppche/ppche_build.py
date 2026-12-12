"""m109: the Penn Parsed Corpora of Historical English (2024 release) as UD gold, by sentence.

PPCHE splits a sentence into clause-sized units: "And Adam knew Eue his wife, / and shee conceiued, / and
bare Cain, / and said, I haue gotten a man from the Lord." is four IP-MAT units, and a clause that shares
the last overt subject carries an empty subject (NP-SBJ *con*). This script converts each unit with the
PCEEC converter (pceec_to_conllu.py, Penn -> UD, first conjunct as head) and rebuilds the sentence:
units run together until one ends in . ? or !, each later unit opening with a coordinator or a *con*
subject. A later unit's head attaches as `conj`
  - to the head of the nearest earlier unit with an overt subject, when its own subject is *con*
    (the shared-subject verb coordination: "shee conceiued, and bare Cain, and said");
  - to the sentence's first head otherwise.
Gold trees are never changed by normalisation; the form Stanza is fed is stored beside the original.

    python 5-machinery/scripts/ppche/ppche_build.py
writes <substrate>/ppche-work/gold/<release>__<file>.jsonl (private: CC BY-NC-SA 4.0 derived data)
"""
import re, sys, json
from collections import defaultdict
from pathlib import Path

SUB = Path.home() / "Dropbox/bom-reader-private/substrate"
PPCHE = SUB / "ppche-2024"
OUT = SUB / "ppche-work/gold"
sys.path.insert(0, str(SUB / "emode-substrate"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))   # build_book (archaic_normalize imports it)
import pceec_to_conllu as cv          # noqa: E402
from nltk.tree import Tree            # noqa: E402
from archaic_normalize import normalize as archaic   # noqa: E402

SMAP = json.loads((SUB / "ppche-work/spelling-map.json").read_text(encoding="utf-8"))

# --- coordination and apposition, fixed for UD (the PCEEC converter is left as it is; its training-data
# use did not need these). Found on the first measurement: in "(NP (NP wonders …) , (CONJP and (NP signes
# …)) : (NP-PRN (NP blood) , (CONJP and (NP fire)) …))" (Acts 2:19) the converter's rightmost-NP rule
# made "blood" head the object and hung "wonders" on it as nmod; UD heads a coordination on its first
# conjunct and an apposition on the noun it renames.
_PHRASAL = ("NP", "NX", "WNP", "QP", "ADJP", "ADVP", "PP", "WPP", "NUMP")
_orig_head, _orig_rel = cv.head_child_index, cv.deprel_for


def _kids(t):
    return [c for c in t if isinstance(c, Tree)]


def _coordinated(t):
    return any(isinstance(c, Tree) and cv._phrase_base(c.label()) == "CONJP" for c in t)


_NOUNS = {"N", "NS", "NPR", "NPRS", "N$", "NS$", "NPR$", "NX", "PRO", "ONE", "ONES"}


def _cat(label):
    """A coordination category: the phrase type, or the word class family for a bare word."""
    b = cv._phrase_base(label)
    if b == "NX":
        return "N"                     # a noun group in a CONJP matches a bare noun ("men, women, and children")
    if b != cv.base_pos(label) or b in ("NP", "PP", "ADJP", "ADVP", "IP", "CP", "QP", "WNP"):
        return b
    p = cv.base_pos(label)
    if p in _NOUNS:
        return "N"
    if p in cv._VERB_LEX or p in cv._AUX:
        return "V"
    if p.startswith("ADJ"):
        return "ADJ"
    return p


def reattach_nominal_conj(rows):
    """A noun or prepositional conjunct that a clause-level CONJP hangs on the verb coordinates with the
    nearest nominal dependent of that verb before it ("called his father Iacob to him, and all his
    kinred", Acts 7:14): UD heads it on that nominal."""
    rows = [list(r) for r in rows]
    upos = {r[0]: r[2] for r in rows}
    for r in rows:
        i, form, up, xp, gov, rel = r
        if rel == "conj" and up in ("NOUN", "PROPN", "PRON", "NUM") and upos.get(gov) in ("VERB", "AUX"):
            has_case = any(x[4] == i and x[5] == "case" for x in rows)
            for c in sorted((x for x in rows if x[4] == gov and x[0] < i and x[2] in ("NOUN", "PROPN", "PRON", "NUM")
                             and x[5] in (("obl", "nmod") if has_case else ("obj", "iobj", "nsubj", "xcomp"))),
                            key=lambda x: -x[0]):
                r[4] = c[0]
                break
    return [tuple(r) for r in rows]


def head_child_index(tree):
    base = cv._phrase_base(tree.label())
    labels = [cv._child_label(c) for c in tree]
    if base in _PHRASAL and _coordinated(tree):
        # the first conjunct is the first child of the CONJP conjunct's own category - a shared
        # determiner is not a conjunct ("the men, women, and children", Deut 3:6 1611)
        cj = next(c for c in tree if isinstance(c, Tree) and cv._phrase_base(c.label()) == "CONJP")
        inner = next((c for c in cj if isinstance(c, Tree) and cv.base_pos(c.label()) != "CONJ"), None)
        if inner is not None:
            cat = _cat(inner.label())
            for i, l in enumerate(labels):
                if cv._phrase_base(l) == "CONJP":
                    break
                if _cat(l) == cat and "PRN" not in l.split("-")[1:]:
                    return i
        # else: the first phrase or word before the first CONJP that is not punctuation, a coordinator,
        # an apposition or a discourse word ("both", "either" are CONJ)
        for i, l in enumerate(labels):
            b = cv._phrase_base(l)
            if b == "CONJP":
                break
            if cv.base_pos(l) not in ("PUNC", "CONJ", "INTJ") and "PRN" not in l.split("-")[1:]:
                return i
    if base in ("IP", "RRC", "FRAG", "VP", "QTP"):
        lex = [i for i, l in enumerate(labels) if cv.base_pos(l) in cv._VERB_LEX]
        prd = [i for i, l in enumerate(labels) if l.startswith(("NP-PRD", "ADJP-PRD", "PP-PRD", "IP-PPL"))]
        auxs = [i for i, l in enumerate(labels) if cv.base_pos(l) in cv._AUX]
        if not lex and not prd and len(auxs) >= 2:
            # "so will I doe to you", "that they might haue to accuse him": do / have as the main verb
            # are tagged DO / HV; the last verb of the chain heads it, the others are its auxiliaries
            return auxs[-1]
        if not lex and not prd and not auxs and not any(cv._phrase_base(l) == "IP" for l in labels):
            cps = [i for i, l in enumerate(labels) if cv._phrase_base(l) == "CP"]
            if cps and cv.base_pos(labels[0]) == "P":
                return cps[0]               # "(IP-MAT-PRN (P When) (CP-ADV …))", John 6:24: the clause heads
    if base in ("NP", "NX", "WNP"):
        # a noun phrase made of noun phrases heads on the FIRST (apposition, "his brother Abel"): only
        # when it has no noun word of its own
        if not any(cv.base_pos(l) in {"N", "NS", "NPR", "NPRS", "N$", "NS$", "NPR$", "NX", "PRO", "PRO$", "WPRO",
                                       "EX", "ONE", "ONES", "Q", "QR", "QS", "NUM", "ADJ"} for l in labels):
            for i, l in enumerate(labels):
                if cv._phrase_base(l) in ("NP", "NX") and "PRN" not in l.split("-")[1:]:
                    return i
            for i, l in enumerate(labels):                      # "those that follow": D heads
                if cv.base_pos(l) in ("D", "WD"):
                    return i
    return _orig_head(tree)


def deprel_for(child, parent, is_root_clause=False):
    clabel = child.label() if isinstance(child, Tree) else child
    pb = cv._phrase_base(parent.label()) if isinstance(parent, Tree) else ""
    cb = cv._phrase_base(clabel)
    fset = set(clabel.split("-")[1:])
    if cb == "IP" and isinstance(child, Tree):
        words = [t for t in child.subtrees() if cv._is_leaf_tree(t) and cv.base_pos(t.label()) != "PUNC"]
        if len(words) == 1 and words[0][0].lower() in ("behold", "beholde", "lo", "loe", "loo"):
            return "discourse"          # "(IP-IMP-PRN (VBI Behold))", John 4:35: UD's discourse word
    if cv.base_pos(clabel) == "P" and pb == "IP" and isinstance(parent, Tree) and any(
            isinstance(c, Tree) and cv._phrase_base(c.label()) == "CP" for c in parent):
        return "mark"
    if pb in ("NP", "NX", "WNP") and cb in ("NP", "NX") and "PRN" in fset:
        return "appos"
    if pb in _PHRASAL and isinstance(parent, Tree) and _coordinated(parent) and cb == cv._phrase_base(
            cv._child_label(parent[head_child_index(parent)])) and cb != "CONJP" and "PRN" not in fset:
        return "conj"                                           # a series member with no "and" of its own
    if pb in ("NP", "NX") and cb in ("NP", "NX") and not fset:
        return "appos"                                          # "(NP (NP his brother) (NP Abel))"
    return _orig_rel(child, parent, is_root_clause)


cv.head_child_index, cv.deprel_for = head_child_index, deprel_for
FINAL = {".", "?", "!"}
MARKS = {}                       # unit id -> {token: purpose / complement mark} (phrase_marks)
CLAUSES = False                   # lever-2 C5/C6/C7: keep each token's enclosing CP / IP / RRC and the clause records (clause_info)
CL = {}                          # unit id -> (clause records, cp, ip, rrc) per 1-based token


def stanza_form(w):
    """The 1611-style spelling standardised (EarlyPrint map), then the edition's own archaic normaliser."""
    lw = w.lower()
    if lw in SMAP:
        r = SMAP[lw]
        w = r.capitalize() if w[:1].isupper() else r
    return archaic(w)


def info_map():
    """file key -> (genre, date) from each release's philological info files."""
    out = {}
    for rel in ("PPCME2-RELEASE-5", "PPCEME-RELEASE-4", "PPCMBE2-RELEASE-2"):
        for f in (PPCHE / rel / "docs/philological_info_files").glob("*.html"):
            t = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", f.read_text(encoding="utf-8", errors="replace")))
            g = re.search(r"Genre (.+?) (?:Edition|Sample|Remarks|Dialect|Manuscript|Text name)", t)
            d = re.search(r"Date(?:&nbsp;of&nbsp;composition| of composition)? ([0-9][^ ]*)", t)
            out[(rel, key_info(rel, f.stem))] = ((g.group(1).strip() if g else "?"), (d.group(1) if d else "?"))
    return out


def key_info(rel, stem):
    if rel.startswith("PPCME2"):
        return re.sub(r"-m\d+$", "", stem)
    return stem                                              # authnew-e2 / adams-1787


def key_psd(rel, stem):
    if rel.startswith("PPCME2"):
        return re.sub(r"-m\d+$", "", stem)
    if rel.startswith("PPCEME"):
        return re.sub(r"-(p1|p2|h)$", "", re.sub(r"-\d{4}(?=-e\d)", "", stem))
    return re.sub(r"-\d+$", "", stem)


def info_fallback(info, rel, stem):
    """Multi-part texts whose info file has a shorter name: "hooker-a-1614-e2-h" -> hooker-e2,
    "stat-1543-e1-h" -> stat-period1-e1, "morelet1-1529" -> morelet-e1, "turner4-1756-2" ->
    turner4-1756-1761-1765, "cmancriw-1-m1" -> cmancriw-m1. Author prefix, then the period."""
    s = re.sub(r"-\d+(?=-m\d)", "", stem) if rel.startswith("PPCME2") else stem
    if (rel, re.sub(r"-m\d+$", "", s)) in info:
        return info[(rel, re.sub(r"-m\d+$", "", s))]
    m = re.match(r"[a-z]+\d?", stem)
    if not m:
        return ("?", "?")
    p, p0 = m.group(0), re.sub(r"\d$", "", m.group(0))
    per = re.search(r"-e(\d)", stem)
    keys = [k for (r, k) in info if r == rel and (k.startswith(p + "-") or k.startswith(p0 + "-") or p.startswith(k.split("-")[0]))]
    if per:
        keys = sorted(keys, key=lambda k: (per.group(1) not in re.sub(r"[^\d]", "", k.split("-")[-1]), k))
    return info[(rel, keys[0])] if keys else ("?", "?")


def period(rel, stem):
    if rel.startswith("PPCME2"):
        m = re.search(r"-(m\d)", stem); return m.group(1) if m else "m?"
    if rel.startswith("PPCEME"):
        m = re.search(r"-(e\d)", stem); return m.group(1) if m else "e?"
    m = re.search(r"-(\d{4})", stem)
    y = int(m.group(1)) if m else 0
    return "b1 1700-1769" if y < 1770 else ("b2 1770-1839" if y < 1840 else "b3 1840-1914")


def unit_info(raw):
    """(starts with a coordinator, has a *con* subject, ends in final punctuation) for a raw unit."""
    top = next((c for c in raw if isinstance(c, Tree) and cv._phrase_base(c.label()) in ("IP", "CP", "FRAG")), None)
    leaves = [t for t in raw.subtrees() if cv._is_leaf_tree(t) and not cv.is_trace_leaf(t[0])
              and cv.base_pos(t.label()) not in cv.DROP_LABELS]
    first = next((t for t in leaves if cv.base_pos(t.label()) != "PUNC"), None)
    starts_cc = first is not None and cv.base_pos(first.label()) == "CONJ"
    con = top is not None and any(isinstance(c, Tree) and c.label().startswith("NP-SBJ") and len(c) == 1
                                  and not isinstance(c[0], Tree) and c[0].startswith("*con*") for c in top)
    overt = top is not None and any(isinstance(c, Tree) and c.label().startswith("NP-SBJ") and not
                                    (len(c) == 1 and not isinstance(c[0], Tree) and cv.is_trace_leaf(c[0])) for c in top)
    ends = bool(leaves) and leaves[-1][0] in FINAL
    return starts_cc, con, overt, ends


def phrase_marks(cleaned):
    """{1-based token: mark} for the head word of each clause the w57 measurement scores (atu-method on
    b475bbc): inf_prp an IP-INF-PRP (a purpose infinitive); inf_other any other IP-INF (complement,
    subject); fin_prp a CP-ADV opened by "that" whose clause has may / might (a finite purpose clause);
    fin_tht a CP-THT whose clause has may / might (a complement that-clause of the same shape)."""
    pre = []
    cv.leaves_in_order(cleaned, pre)
    idx = {id(x): i + 1 for i, x in enumerate(pre)}

    def head_of(node):
        while not cv._is_leaf_tree(node):
            node = node[head_child_index(node)]
        return idx.get(id(node))

    def words(node):
        return [t for t in node.subtrees() if cv._is_leaf_tree(t)]
    marks = {}
    for t in cleaned.subtrees():
        lab = t.label()
        base, fs = cv._phrase_base(lab), set(lab.split("-")[1:])
        if base == "IP" and "INF" in fs:
            h = head_of(t)
            if h:
                marks.setdefault(h, "inf_prp" if "PRP" in fs else "inf_other")
        elif base == "CP" and ("ADV" in fs or "THT" in fs):
            ws = words(t)
            that = any(cv.base_pos(w.label()) == "C" and w[0].lower() == "that" for w in ws[:3])
            ip = next((c for c in t if isinstance(c, Tree) and cv._phrase_base(c.label()) == "IP"), None)
            modal = ip is not None and any(cv._is_leaf_tree(c) and cv.base_pos(c.label()) in ("MD", "MD0")
                                           and c[0].lower() in ("may", "might", "mayest", "mightest") for c in ip)
            if that and modal:
                h = head_of(ip)
                if h:
                    marks.setdefault(h, "fin_prp" if "ADV" in fs else "fin_tht")
    return marks


def _feats(label):
    """The feature suffixes of a Penn label, less the co-indexing numbers: CP-REL-SPE-1 -> ['REL', 'SPE']."""
    return [re.sub(r"=\d+$", "", f) for f in label.split("-")[1:] if not f.isdigit()]


def clause_info(raw, cleaned):
    """Lever-2 C5/C6/C7 (design-lever2-c5-c6-c7-trial-2026-12-10.md, build step 1): for one unit, the clause
    records and, per 1-based token, its enclosing CP / IP / RRC label.
    records: {lab, kind, head, lo, hi, parent, att, att_how} for every CP-REL / FRL / CLF / THT / ADV, IP-INF,
    IP-PPL and RRC; head = the token that heads the clause (the converter's own head rule), lo / hi = its
    first and last token, parent = the base label of the node it sits under, att = for a CP-REL the head of
    the noun phrase it modifies (an extraposed CP-REL-n is resolved through its *ICH*-n trace to the NP that
    holds the trace; att_how 'np' / 'ich' / 'clause' when it hangs on no noun phrase)."""
    pre = []
    cv.leaves_in_order(cleaned, pre)
    n = len(pre)
    idx = {id(x): i + 1 for i, x in enumerate(pre)}
    # raw tree: index the surviving leaves the way clean() does, and find each *ICH*-n host NP's span
    ctr = [0]
    ich = {}

    def rwalk(t, anc):
        """-> (lo, hi) of the surviving leaves under t, or None."""
        if cv._is_leaf_tree(t):
            w = t[0]
            if cv.base_pos(t.label()) in cv.DROP_LABELS:
                return None
            m = re.match(r"\*ICH\*-(\d+)$", w)
            if m and cv._phrase_base(t.label()) == "CP":
                host = next((a for a in reversed(anc) if cv._phrase_base(a.label()) in ("NP", "NX")), None)
                ich[int(m.group(1))] = host
            if cv.is_trace_leaf(w):
                return None
            ctr[0] += 1
            return ctr[0], ctr[0]
        lo = hi = None
        for c in t:
            if isinstance(c, Tree):
                r = rwalk(c, anc + [t])
                if r:
                    lo = r[0] if lo is None else lo
                    hi = r[1]
        return (lo, hi) if lo is not None else None
    spans = {}

    def rspan(t, anc):
        # remember each host NP's span (the node is a key by identity)
        if cv._is_leaf_tree(t):
            return None
        lo = hi = None
        for c in t:
            if isinstance(c, Tree):
                if cv._is_leaf_tree(c):
                    w = c[0]
                    if cv.base_pos(c.label()) in cv.DROP_LABELS or cv.is_trace_leaf(w):
                        continue
                    ctr[0] += 1
                    r = (ctr[0], ctr[0])
                else:
                    r = rspan(c, anc + [t])
                if r:
                    lo = r[0] if lo is None else lo
                    hi = r[1]
        spans[id(t)] = (lo, hi)
        return (lo, hi) if lo is not None else None
    ctr[0] = 0
    rwalk(raw, [])
    if ctr[0] != n:
        return [], [None] * n, [None] * n, [None] * n          # the raw and cleaned leaves do not line up: no records
    ctr[0] = 0
    rspan(raw, [])
    host_span = {k: spans.get(id(v)) for k, v in ich.items() if v is not None}

    nodes = []                                                   # (node, parent, lo, hi)
    cp, ip, rrc = [None] * n, [None] * n, [None] * n

    def cwalk(t, par, ecp, eip, err):
        if cv._is_leaf_tree(t):
            i = idx[id(t)]
            cp[i - 1], ip[i - 1], rrc[i - 1] = ecp, eip, err
            return i, i
        b = cv._phrase_base(t.label())
        if b == "CP":
            ecp = t.label()
        elif b == "IP":
            eip = t.label()
        elif b == "RRC":
            err = t.label()
        lo = hi = None
        for c in t:
            if isinstance(c, Tree):
                r = cwalk(c, t, ecp, eip, err)
                lo = r[0] if lo is None else min(lo, r[0])
                hi = r[1] if hi is None else max(hi, r[1])
        nodes.append((t, par, lo, hi))
        return lo, hi
    cwalk(cleaned, None, None, None, None)

    def head_of(node):
        while not cv._is_leaf_tree(node):
            node = node[head_child_index(node)]
        return idx.get(id(node))
    recs = []
    parent_of = {id(x[0]): x[1] for x in nodes}
    for t, par, lo, hi in nodes:
        gpar = parent_of.get(id(par)) if par is not None else None
        lab = t.label()
        b, fs = cv._phrase_base(lab), _feats(lab)
        kind = None
        if b == "CP" and any(f in fs for f in ("REL", "FRL", "CLF", "THT", "ADV")):
            kind = next(f for f in ("REL", "FRL", "CLF", "THT", "ADV") if f in fs)
        elif b == "IP" and ("INF" in fs or "PPL" in fs):
            kind = "INF" if "INF" in fs else "PPL"
        elif b == "RRC":
            kind = "RRC"
        if not kind:
            continue
        h = head_of(t)
        if not h:
            continue
        rec = {"lab": re.sub(r"(=\d+|-\d+)$", "", lab), "kind": kind, "head": h, "lo": lo, "hi": hi,
               "parent": cv._phrase_base(par.label()) if par is not None else "ROOT",
               "gparent": cv._phrase_base(gpar.label()) if gpar is not None else "ROOT"}
        if par is not None:
            rec["plab"] = par.label()
        if kind == "REL":
            num = re.search(r"-(\d+)$", lab)
            att, how = None, "clause"
            if num and int(num.group(1)) in host_span and host_span[int(num.group(1))]:
                hs = host_span[int(num.group(1))]
                cand = [(x[3] - x[2], x[0]) for x in nodes if (x[2], x[3]) == hs and cv._phrase_base(x[0].label()) in ("NP", "NX", "WNP")]
                if cand:
                    att, how = head_of(min(cand, key=lambda c: c[0])[1]), "ich"
            elif par is not None and cv._phrase_base(par.label()) in ("NP", "NX"):
                a = head_of(par)
                if a and not (lo <= a <= hi):
                    att, how = a, "np"
            if att:
                rec["att"] = att
            rec["att_how"] = how
        recs.append(rec)
    return recs, cp, ip, rrc


def speech_info(raw, cleaned):
    """(the unit is itself speech, the 1-based token of the last speech clause embedded in it or None,
    whether that clause has an overt subject). PPCHE marks direct speech -SPE."""
    top = next((c for c in raw if isinstance(c, Tree) and cv._phrase_base(c.label()) in ("IP", "CP", "FRAG")), None)
    is_spe = top is not None and "SPE" in top.label().split("-")[1:]
    if is_spe:
        return True, None, False
    pre = []
    cv.leaves_in_order(cleaned, pre)
    idx = {id(x): i + 1 for i, x in enumerate(pre)}
    # the last OUTERMOST speech clause: one inside another speech clause ("I wote not who hath done this
    # thing", Gen 20:6 - "who hath done" is speech too) is not where the speech's coordination hangs
    last = None

    def walk(t, inside):
        nonlocal last
        for c in t:
            if not isinstance(c, Tree):
                continue
            spe = cv._phrase_base(c.label()) == "IP" and "SPE" in c.label().split("-")[1:]
            if spe and not inside:
                last = c
            walk(c, inside or spe)
    walk(cleaned, False)
    if last is None:
        return False, None, False
    node = last
    while not cv._is_leaf_tree(node):
        node = node[head_child_index(node)]
    overt = any(isinstance(c, Tree) and c.label().startswith("NP-SBJ") for c in last)
    return False, idx.get(id(node)), overt


def build_file(rel, psd, genre, date):
    text = psd.read_text(encoding="utf-8", errors="replace")
    units = []
    for sid, raw in cv.iter_sentences(text):
        cleaned = cv.clean(raw)
        if cleaned is None or len(cleaned) == 0:
            continue
        try:
            rows, _p = cv.convert_sentence(cleaned, None)
        except Exception:
            continue
        rows = reattach_nominal_conj(rows)
        if rows:
            MARKS[sid] = phrase_marks(cleaned)
            if CLAUSES:
                CL[sid] = clause_info(raw, cleaned)
            units.append((sid, rows) + unit_info(raw) + speech_info(raw, cleaned))
    groups, cur = [], []
    for u in units:
        sid, rows, starts_cc, con, overt, ends = u[:6]
        if cur and not cur[-1][5] and (starts_cc or con):
            cur.append(u)
        else:
            if cur:
                groups.append(cur)
            cur = [u]
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        toks, heads_of_units, off, overt_head, prev_head = [], [], 0, None, None
        clauses, extra = [], defaultdict(dict)
        sp_root = sp_overt = None
        for k, (sid, rows, starts_cc, con, overt, ends, is_spe, sp_head, sp_ov) in enumerate(g):
            uroot = None
            for (i, form, upos, xpos, gov, rel_) in rows:
                if gov == 0:
                    uroot = i + off
                toks.append([i + off, form, upos, xpos, (gov + off) if gov else 0, rel_, MARKS.get(sid, {}).get(i)])
            if k == 0:
                root = uroot
            elif rows and rows[0][1].lower() == "for":
                # a "for" clause gives the reason for the clause just before it, not a coordinate of the
                # sentence's first verb ("… concerning him: For some said …", John 7:12)
                t = toks[uroot - 1]
                t[4], t[5] = prev_head, "parataxis"
            elif is_spe and sp_root is not None:
                # inside direct speech a coordinated clause belongs to the speech, not the narrative verb
                # ("His disciples said vnto him, Loe, now speakest thou plainly, and speakest no
                # prouerbe", John 16:29)
                t = toks[uroot - 1]
                t[4], t[5] = (sp_overt if (con and sp_overt) else sp_root), "conj"
            else:
                att = overt_head if (con and overt_head) else root
                t = toks[uroot - 1]
                t[4], t[5] = att, "conj"
            if CLAUSES and CL.get(sid):
                for c in CL[sid][0]:
                    clauses.append(dict(c, **{k: c[k] + off for k in ('head', 'lo', 'hi', 'att') if c.get(k)}))
                for q in range(len(rows)):
                    for nm, arr in zip(('cp', 'ip', 'rrc'), CL[sid][1:]):
                        if arr[q]:
                            extra[q + 1 + off][nm] = arr[q]
            heads_of_units.append({"sid": sid, "head": uroot, "con": con, "overt": overt, "cc": starts_cc})
            if overt or k == 0:
                overt_head = uroot
            prev_head = uroot
            if is_spe:
                if sp_root is None:
                    sp_root = uroot
                if overt or sp_overt is None:
                    sp_overt = uroot
            elif sp_head:
                sp_root = sp_head + off
                sp_overt = sp_head + off if sp_ov else None
            else:
                sp_root = sp_overt = None
            off += len(rows)
        out.append({"rel": rel, "file": psd.stem, "period": period(rel, psd.stem), "genre": genre, "date": date,
                    "units": heads_of_units,
                    "tokens": [dict({"id": t[0], "form": t[1], "norm": stanza_form(t[1]), "upos": t[2], "xpos": t[3],
                                     "head": t[4], "deprel": t[5]}, **({"mark": t[6]} if t[6] else {}), **extra.get(t[0], {})) for t in toks],
                    **({"clauses": clauses} if CLAUSES else {})})
    return out


def calibrate():
    """A known tree must convert as UD reads it (m23): Gen 4:1 in the 1611 AV."""
    f = PPCHE / "PPCEME-RELEASE-4/data/penn1/parsed/authold-1611-e2-p1.psd"
    g = next(x for x in build_file("PPCEME-RELEASE-4", f, "BIBLE", "1611")
             if [t["form"] for t in x["tokens"]][:3] == ["And", "Adam", "knew"])
    by = {t["form"]: t for t in g["tokens"]}
    form = {t["id"]: t["form"] for t in g["tokens"]}
    want = {"Adam": ("knew", "nsubj"), "Eue": ("knew", "obj"), "conceiued": ("knew", "conj"),
            "shee": ("conceiued", "nsubj"), "bare": ("conceiued", "conj"), "Cain": ("bare", "obj"),
            "said": ("conceiued", "conj"), "gotten": ("said", None)}
    for w, (h, r) in want.items():
        t = by[w]
        assert form.get(t["head"]) == h and (r is None or t["deprel"] == r), \
            f"calibration: Gen 4:1 {w} -> {form.get(t['head'])}/{t['deprel']} (want {h}/{r})"
    assert by["Eue"]["norm"] == "Eve" and by["conceiued"]["norm"] == "conceived", (by["Eue"]["norm"], by["conceiued"]["norm"])
    # a coordination heads on its first conjunct, an apposition on the noun it renames (Acts 2:19, 3:24)
    gs = [x for f2 in sorted((PPCHE / "PPCEME-RELEASE-4/data").rglob("auth*-1611-*.psd"))
          for x in build_file("PPCEME-RELEASE-4", f2, "BIBLE", "1611")]
    for start, want2 in ((["And", "I", "wil", "shew", "wonders"],
                          {"wonders": ("shew", "obj"), "signes": ("wonders", "conj"), "blood": ("wonders", "appos"),
                           "fire": ("blood", "conj"), "vapour": ("blood", "conj")}),
                         (["his", "father", "Iacob", "to", "him"], {"kinred": ("father", "conj")}),
                         ([",", "and", "speakest", "no", "prouerbe"], {"speakest": ("speakest", "conj")}),
                         (["I", "wote", "not", "who", "hath"], {"tell": ("wote", "conj")}),
                         (["so", "will", "I", "doe", "to"], {"will": ("doe", "aux")}),
                         (["Behold", ",", "I", "say", "vnto"], {"Behold": ("Lift", "discourse")}),
                         (["When", "the", "people", "therefore", "saw"], {"When": ("saw", "mark")}),
                         (["destroying", "the", "men", ",", "women"], {"women": ("men", "conj"), "children": ("men", "conj")}),
                         (["concerning", "him", ":", "For", "some"], {"said": ("was", "parataxis")}),
                         (["Yea", "and", "all", "the", "Prophets"],
                          {"Prophets": ("foretold", "nsubj"), "those": ("Prophets", "conj"), "follow": ("those", None)})):
        def at(x):
            fs = [t["form"] for t in x["tokens"]]
            return next((k for k in range(len(fs) - 4) if fs[k:k + 5] == start), None)
        g2 = next(x for x in gs if at(x) is not None)
        k0 = at(g2)
        b2 = {}
        for t in g2["tokens"][k0:]:
            b2.setdefault(t["form"], t)
        f2m = {t["id"]: t["form"] for t in g2["tokens"]}
        for w, (h, r) in want2.items():
            t = b2[w]
            assert f2m.get(t["head"]) == h and (r is None or t["deprel"] == r), \
                f"calibration: {' '.join(start)} … {w} -> {f2m.get(t['head'])}/{t['deprel']} (want {h}/{r})"
    print("calibration passed: Gen 4:1 (1611) -", " ".join(t["form"] for t in g["tokens"]))


CLAUSE_FILES = ("authold-", "authnew-", "tyndold-", "tyndnew-", "hayward-1612", "hooker-a-1614", "hooker-b-1614",
                "smith-1591", "stow-1580")      # the OT examples, the NT test, the e2 non-biblical test


def main():
    global OUT, CLAUSES
    if "--clauses" in sys.argv:           # lever-2 C5/C6/C7: a SEPARATE gold folder, the existing gold is not touched
        CLAUSES = True
        OUT = SUB / "ppche-work/gold-clauses"
    calibrate()
    OUT.mkdir(parents=True, exist_ok=True)
    info = info_map()
    tot = {}
    for rel in ("PPCME2-RELEASE-5", "PPCEME-RELEASE-4", "PPCMBE2-RELEASE-2"):
        for psd in sorted((PPCHE / rel / "data").rglob("*.psd")):
            if CLAUSES and "--all" not in sys.argv and not any(x in psd.stem for x in CLAUSE_FILES):
                continue
            genre, date = info.get((rel, key_psd(rel, psd.stem))) or info_fallback(info, rel, psd.stem)
            groups = build_file(rel, psd, genre, date)
            sub = psd.parent.parent.name if rel.startswith("PPCEME") else ""
            name = f"{rel}__{sub + '__' if sub else ''}{psd.stem}.jsonl"
            with open(OUT / name, "w", encoding="utf-8") as fh:
                for g in groups:
                    fh.write(json.dumps(g, ensure_ascii=False) + "\n")
            n = tot.setdefault(rel, [0, 0, 0, 0])
            n[0] += 1; n[1] += len(groups); n[2] += sum(len(g["tokens"]) for g in groups)
            n[3] += genre == "?"
    for rel, (f, s, t, unk) in tot.items():
        print(f"{rel}: {f} files, {s} sentences, {t} tokens, genre unknown for {unk} files")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
