"""Lever-2 trial C5 / C6 / C7 (design: 4-process/design-lever2-c5-c6-c7-trial-2026-12-10.md, build steps 2 and 3).

Detectors on a token view (Stanza's parse for the test, the gold's own for calibration), closed-question
builders, calibration, the reader pass files and the scorer. Reuses lever2_trial.py's text / outcome / STRIP
helpers and its prepare / score shape; ppche_build.py --clauses supplies the gold clause records.

  C5   purpose or complement?            a trailing to-infinitive, or  that ... may / might / should
  C6a  what kind of clause?              relative / complement / free relative / cleft  (cleft reported, not gated)
  C6b  what does a relative attach to?   the nearest noun, a farther noun, or the whole clause (W: reported, not gated)
  C7   -ing clause: describes a noun, or adds a circumstance?   gated per shape; the describes side carries its margin

Nothing here reads or writes the Book of Mormon text or any v4 / v5 file.

    selftest                                     calibration of detectors + scorer (a planted wrong gold label must fail)
    prepare <out> [--classes C5,C6,C7] [--dry]   questions, batches, reader prompts, counts.txt
    launch  <out>                                the reader-pass list (one line per reader x batch)
    score   <out>                                reads <out>/answers/<reader>__<batch>.json
"""
import sys, json, random, re, math, io, contextlib
from collections import defaultdict, Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever2_trial as lt                       # noqa: E402

SUB = lt.SUB
GOLDC = SUB / "gold-clauses"
SEED = 112
STRIP = lt.STRIP
E2_HELD = lt.E2_HELD
PUNCT_UPOS = {"PUNCT", "SYM"}
RELWORDS = {"which", "who", "whom", "whose", "that", "whoso", "whosoever", "whatsoever", "what", "whomsoever"}
CLAUSE_RELS = {"acl:relcl", "acl", "ccomp", "csubj", "csubj:pass", "advcl", "xcomp", "parataxis", "conj", "dep",
               "nsubj", "obj", "obl", "root", "nmod", "appos"}
C6_RELS = {"acl:relcl", "acl", "ccomp", "csubj", "csubj:pass", "advcl", "parataxis", "conj", "xcomp", "root", "dep"}
MODALS = {"may", "might", "should", "mayest", "mightest", "shouldest", "mayst"}
ING_AUX = {"being", "having"}
BUDGET_CALLS = {"C5": 70, "C6": 50, "C7": 50}          # calls per reader as ruled: C5 <= 140 runs, C6 ~100, C7 ~100
PER_CALL, N_CAL = 20, 2
NT_SHARE = 0.75


# ------------------------------------------------------------------ token views
def view_from_gold(g):
    """The gold's own tokens as a view (used for calibration and for the example pool, never for questions)."""
    return [dict(id=t["id"], norm=t["norm"], form=t["form"], head=t["head"], deprel=t["deprel"], upos=t["upos"],
                 xpos=t["xpos"], lemma=t["norm"].lower()) for t in g["tokens"]]


def kids_of(S):
    k = defaultdict(list)
    for t in S:
        k[t["head"]].append(t["id"])
    return k


def subtree(S, i, kids=None):
    kids = kids or kids_of(S)
    out, st = set(), [i]
    while st:
        d = st.pop()
        if d in out:
            continue
        out.add(d)
        st += kids[d]
    return out


def words(S):
    return [STRIP(t["norm"]).lower() for t in S]


def trim_span(S, lo, hi):
    while hi > lo and (S[hi - 1]["upos"] in PUNCT_UPOS or not STRIP(S[hi - 1]["norm"])):
        hi -= 1
    while lo < hi and (S[lo - 1]["upos"] in PUNCT_UPOS or not STRIP(S[lo - 1]["norm"])):
        lo += 1
    return lo, hi


def sp(S, i, kids):
    st = subtree(S, i, kids)
    return trim_span(S, min(st), max(st))


def is_ing(t):
    w = STRIP(t["norm"]).lower()
    return t["upos"] in ("VERB", "AUX") and (t["xpos"] in ("VBG", "VAG", "BAG", "HAG") or (w.endswith("ing") and len(w) > 4)) \
        and t["xpos"] not in ("NN", "NNS", "NPR")


# ------------------------------------------------------------------ detectors
def detect_c6(S):
    """A clause opened by which / who / whom / whose / that / whoso / what. The relativiser (or, after a preposition, the
    word one place on) must sit at the start of the clause's own span; the clause head is where the walk up from it first
    meets a clause relation. -> [{head, rel_word, lo, hi}]"""
    kids = kids_of(S)
    out, seen = [], set()
    W = words(S)
    for r in S:
        i = r["id"]
        if W[i - 1] not in RELWORDS:
            continue
        if W[i - 1] == "that" and r["upos"] not in ("SCONJ", "PRON", "ADV"):
            continue                                    # "that" as a determiner ("that day") is not an opener
        p, n = i, 0
        while p and n < 6 and not (S[p - 1]["deprel"] in C6_RELS and p != i or (S[p - 1]["deprel"] in C6_RELS and S[p - 1]["upos"] in ("VERB", "AUX", "ADJ", "NOUN") and p != i)):
            p = S[p - 1]["head"]; n += 1
        if not p or p == i or n >= 6 or p in seen:
            continue
        if S[p - 1]["upos"] not in ("VERB", "AUX", "ADJ", "NOUN", "PROPN", "PRON", "NUM", "ADV"):
            continue
        lo, hi = sp(S, p, kids)
        # the relativiser opens the clause: it is the first word, or follows one preposition / determiner-like word
        first = [k for k in range(lo, hi + 1) if STRIP(S[k - 1]["norm"])][:2]
        if i not in first:
            continue
        if i == first[-1] and len(first) == 2 and S[first[0] - 1]["upos"] not in ("ADP", "CCONJ", "ADV", "PART", "DET", "NOUN"):
            continue
        seen.add(p)
        out.append({"head": p, "rel": i, "rel_word": W[i - 1], "lo": lo, "hi": hi})
    return out


def detect_c7(S):
    """An -ing verb heading a clause (acl / advcl / xcomp / conj), with the shape it stands in."""
    kids = kids_of(S)
    W = words(S)
    out = []
    for t in S:
        i = t["id"]
        if not is_ing(t) or t["deprel"].split(":")[0] not in ("acl", "advcl", "xcomp", "conj", "parataxis", "dep"):
            continue
        if any(S[k - 1]["deprel"].split(":")[0] in ("cop", "aux") and W[k - 1] in ("is", "was", "are", "were", "be", "been", "am", "art")
               for k in kids[i]):
            continue                                    # a finite progressive (was coming) is not a participial clause
        lo, hi = sp(S, i, kids)
        before = [k for k in range(1, lo) if STRIP(S[k - 1]["norm"]) and S[k - 1]["upos"] not in PUNCT_UPOS]
        near_noun = any(S[k - 1]["upos"] in ("NOUN", "PROPN", "PRON") for k in before[-3:])
        gov = t["head"]
        subj = next((k for k in kids[gov] if S[k - 1]["deprel"].split(":")[0] in ("nsubj", "csubj")), None) if gov else None
        if all(S[k - 1]["upos"] in ("CCONJ", "ADV", "SCONJ", "INTJ") for k in before):
            shape = "fronted"
        elif subj and subj < lo and hi < gov and gov > lo:
            shape = "subject-adjacent"
        elif near_noun:
            shape = "post-noun"
        else:
            shape = "other"
        out.append({"head": i, "lo": lo, "hi": hi, "shape": shape, "gov": gov})
    return out


def detect_c5(S):
    """A trailing to-infinitive after a verb or noun (advcl / xcomp / ccomp / acl), or a that ... may / might / should
    clause after a verb."""
    kids = kids_of(S)
    W = words(S)
    out = []
    for t in S:
        i = t["id"]
        rb = t["deprel"].split(":")[0]
        if rb not in ("advcl", "xcomp", "ccomp", "acl") or not t["head"] or t["head"] > i:
            continue
        gov = S[t["head"] - 1]
        ks = kids[i]
        has_to = any(W[k - 1] == "to" and S[k - 1]["deprel"].split(":")[0] == "mark" for k in ks)
        has_that = any(W[k - 1] == "that" and S[k - 1]["deprel"].split(":")[0] == "mark" for k in ks)
        modal = any(W[k - 1] in MODALS and S[k - 1]["deprel"].split(":")[0] in ("aux", "aux:pass") for k in ks)
        if t["upos"] == "VERB" and has_to and gov["upos"] in ("VERB", "NOUN", "ADJ", "AUX", "PROPN"):
            form = "inf"
        elif has_that and modal and gov["upos"] in ("VERB", "AUX"):
            form = "fin"
        else:
            continue
        lo, hi = sp(S, i, kids)
        out.append({"head": i, "form": form, "gov": t["head"], "lo": lo, "hi": hi})
    return out


# ------------------------------------------------------------------ gold labels (from the clause records)
def _fs(lab):
    return [re.sub(r"=\d+$", "", f) for f in lab.split("-")[1:] if not f.isdigit()]


def gold_c6a(recs, head):
    by = {r["kind"]: r for r in recs if r["head"] == head and r["kind"] in ("REL", "FRL", "CLF", "THT")}
    for k, v in (("REL", "relative"), ("FRL", "free"), ("CLF", "cleft"), ("THT", "complement")):
        if k in by:
            return v, by[k]
    return None, None


def gold_c7(recs, head):
    for r in recs:
        if r["head"] != head:
            continue
        if r["kind"] == "RRC":
            return "describes", r
        if r["kind"] == "PPL":
            fs = set(_fs(r["lab"])) - {"PPL", "SPE", "PRN"}
            par = r["gparent"] if r["parent"] == "CONJP" else r["parent"]
            if fs - {"ABS"}:
                return None, r
            if par in ("NP", "NX", "RRC") and not fs:
                return "describes", r
            if par in ("IP", "CP", "FRAG", "ROOT"):
                return "circumstance", r
            return None, r
    return None, None


def gold_c5(recs, head, form):
    for r in recs:
        if r["head"] != head:
            continue
        fs = set(_fs(r["lab"]))
        if form == "inf" and r["kind"] == "INF":
            if "PRP" in fs:
                return "purpose", r
            if not (fs - {"INF", "SPE"}) or fs & {"SBJ", "OB1", "OB2", "PRD"}:
                return "complement", r
            return None, r
        if form == "fin" and r["kind"] == "ADV":
            return "purpose", r
        if form == "fin" and r["kind"] == "THT":
            return "complement", r
    return None, None


# ------------------------------------------------------------------ questions
SEEN_FAULT = ("ok", "past", "short", "start")


def span_fault(S, d, rec):
    if not rec:
        return None
    if d["lo"] != rec["lo"]:
        return "start"
    return "ok" if d["hi"] == rec["hi"] else ("past" if d["hi"] > rec["hi"] else "short")


def noun_cands(S, lo):
    """The nouns before position lo, nearest first, at most 3 (the nearest and up to two farther)."""
    ns = [t["id"] for t in S if t["id"] < lo and t["upos"] in ("NOUN", "PROPN", "PRON") and STRIP(t["norm"])
          and not (t["upos"] == "PRON" and STRIP(t["norm"]).lower() in ("it", "i", "he", "she", "they", "we", "ye", "thou", "who", "which", "that"))]
    return sorted(ns, reverse=True)[:3]


def noun_ctx(S, k):
    w = [STRIP(x["norm"]) for x in S]
    a = [w[j] for j in range(max(0, k - 3), k - 1) if w[j]]
    return " ".join(a[-2:] + [w[k - 1]])


STANZA_KIND = {"acl:relcl": "relative", "acl": "relative", "ccomp": "complement", "csubj": "complement",
               "csubj:pass": "complement", "xcomp": "complement", "advcl": "complement"}


def build_questions(S, recs, ref, cls, with_gold=True):
    """The questions one sentence gives, built from the view S's OWN tags and heads. recs = the gold clause records
    (None for a no-gold dry run). Each: class, text, values {letter: canonical}, stanza, gold, extras."""
    out = []
    W = words(S)
    kids = kids_of(S)
    if cls == "C6":
        for d in detect_c6(S):
            i = d["head"]
            gl, rec = gold_c6a(recs or [], i) if with_gold else (None, None)
            sk = STANZA_KIND.get(S[i - 1]["deprel"], "complement")
            if S[i - 1]["deprel"] in ("acl:relcl", "acl") or W[d["rel"] - 1] in ("who", "whom", "whose", "which") and S[i - 1]["deprel"] not in ("ccomp", "csubj"):
                sk = "relative"
            q = {"class": "C6a", "ref": ref, "head": i, "mark": [d["rel"]], "rel_word": d["rel_word"], "lo": d["lo"], "hi": d["hi"],
                 "text": lt.text(S, (d["rel"],)), "gold": gl, "stanza": sk,
                 "values": {"A": "relative", "B": "free", "C": "cleft", "D": "complement"},
                 "gold_rec": rec and {k: rec[k] for k in ("lab", "lo", "hi")}, "span": span_fault(S, d, rec),
                 "gov": W[S[i - 1]["head"] - 1] if S[i - 1]["head"] else ""}
            out.append(q)
            # C6b: only when the gold calls it a relative, with 2+ nouns before it
            ns = noun_cands(S, d["lo"])
            shead = S[i - 1]["head"]
            sa = shead if shead and S[shead - 1]["upos"] in ("NOUN", "PROPN", "PRON") and shead < d["lo"] else "W"
            if len(ns) >= 2 and (not with_gold or (gl == "relative" and rec)):
                cands = list(ns)
                if sa != "W" and sa not in cands:
                    cands.append(sa)
                cands = sorted(cands)
                vals = {chr(65 + j): k for j, k in enumerate(cands)}
                vals[chr(65 + len(cands))] = "W"
                g = None
                if with_gold and rec:
                    g = rec.get("att") if rec["att_how"] in ("np", "ich") and rec.get("att") else ("W" if rec["att_how"] == "clause" else None)
                q2 = {"class": "C6b", "ref": ref, "head": i, "mark": [d["rel"]], "rel_word": d["rel_word"], "lo": d["lo"], "hi": d["hi"],
                      "text": lt.text(S, (d["rel"],)), "gold": g, "stanza": sa, "values": vals,
                      "ctx": {k: noun_ctx(S, k) for k in cands}, "forms": [STRIP(t["norm"]) for t in S],
                      "att_how": rec.get("att_how") if rec else None, "span": span_fault(S, d, rec),
                      "nearest": ns[0], "gov": W[S[i - 1]["head"] - 1] if S[i - 1]["head"] else ""}
                out.append(q2)
    elif cls == "C7":
        for d in detect_c7(S):
            i = d["head"]
            gl, rec = gold_c7(recs or [], i) if with_gold else (None, None)
            sk = "describes" if S[i - 1]["deprel"].split(":")[0] == "acl" else "circumstance"
            out.append({"class": "C7", "ref": ref, "head": i, "mark": [i], "shape": d["shape"], "lo": d["lo"], "hi": d["hi"],
                        "text": lt.text(S, (i,)), "gold": gl, "stanza": sk,
                        "values": {"A": "describes", "B": "circumstance"}, "span": span_fault(S, d, rec),
                        "gold_rec": rec and {k: rec[k] for k in ("lab", "lo", "hi")},
                        "gov": W[d["gov"] - 1] if d["gov"] else "", "noun": noun_cands(S, d["lo"])[:1]})
    elif cls == "C5":
        for d in detect_c5(S):
            i = d["head"]
            gl, rec = gold_c5(recs or [], i, d["form"]) if with_gold else (None, None)
            sk = "purpose" if S[i - 1]["deprel"].split(":")[0] == "advcl" else "complement"
            out.append({"class": "C5", "ref": ref, "head": i, "mark": [i], "form": d["form"], "lo": d["lo"], "hi": d["hi"],
                        "text": lt.text(S, (i,)), "gold": gl, "stanza": sk,
                        "values": {"A": "purpose", "B": "complement"}, "span": None,
                        "gold_rec": rec and {k: rec[k] for k in ("lab", "lo", "hi")},
                        "gov": W[d["gov"] - 1] if d["gov"] else "", "gw": W[i - 1]})
    return out


ASK = {
    "C6a": 'The bracketed word opens a clause. What kind of clause is it? (A) a RELATIVE clause: it says which one or what kind of noun is meant, or adds something about a noun it follows; (B) a FREE relative: it stands for a noun of its own with no head noun ("whoso ...", "that which ..."); (C) a CLEFT: "it is X that ..."; (D) a CONTENT clause: what a verb or noun says, thinks, asks or reports.',
    "C6b": "The bracketed word opens a relative clause. Which word does the clause modify, the thing it says more about? Choose the noun, or W if it comments on the whole clause before it.",
    "C7": "The bracketed -ing word heads a clause. Does the clause (A) DESCRIBE a noun, saying which one or what it is doing, or (B) add a CIRCUMSTANCE to its clause: when, how or why the main action happens?",
    "C5": "The bracketed word heads a clause. Is the clause (A) the PURPOSE of what the governing word does: why it is done, \"in order to\"; or (B) a COMPLEMENT: what the governing word itself requires or reports?",
}
NOTE = (' If none of the options is right, answer "N:" followed by the right word itself, exactly as it appears in the sentence '
        '(for example "N:went"). If you cannot tell, answer "unsure".')


def reader_view(q):
    opts = {}
    if q["class"] == "C6b":
        seen = Counter()
        for k, v in q["values"].items():
            if v == "W":
                opts[k] = "W: the whole clause before it"
            else:
                opts[k] = f"{q['ctx'][v]}"
        # repeated words told apart by place
        for k, v in q["values"].items():
            if v != "W":
                w = STRIP(q["forms"][v - 1])
                if sum(1 for x in q["values"].values() if x != "W" and STRIP(q["forms"][x - 1]) == w) > 1:
                    seen[w] += 1
                    opts[k] += f" ({['1st', '2nd', '3rd', '4th'][seen[w] - 1]} '{w}' in the sentence)"
    elif q["class"] == "C6a":
        opts = {"A": "relative clause", "B": "free relative", "C": "cleft", "D": "content clause (what is said, thought or asked)"}
    elif q["class"] == "C7":
        opts = {"A": "describes a noun", "B": "adds a circumstance to its clause"}
    else:
        opts = {"A": "purpose", "B": "complement"}
    opts["N"] = "none of these"
    return {"id": q["id"], "class": q["class"], "sentence": q["text"], "question": ASK[q["class"]] + NOTE, "options": opts,
            "examples": q["examples"]}


def resolve(q, a):
    """A reader's answer as a canonical value: the option's value, an N:<word> naming a token (attachment) or 'N', None = unsure."""
    if isinstance(a, str) and a.strip() in q["values"]:
        return q["values"][a.strip()]
    if isinstance(a, str) and a.strip().upper().startswith("N"):
        if q["class"] == "C6b":
            w = STRIP(a.split(":", 1)[-1].strip()).lower() if ":" in a else ""
            ids = [k for k, f in enumerate(q.get("forms", []), 1) if f.lower() == w]
            before = [k for k in ids if k < q["lo"]]
            return max(before) if before else "N"
        return "N"
    return None


def outcome(q, vals):
    if None in vals or len(set(vals)) != 1:
        return "disagree or unsure"
    v = vals[0]
    if v == q["stanza"]:
        return "agree with Stanza"
    if v == q["gold"]:
        return "fixed"
    return "broke" if q["stanza"] == q["gold"] else "churn"


# ------------------------------------------------------------------ data
def load_clause_gold(pred):
    out = []
    for f in sorted(GOLDC.glob("*.jsonl")):
        if pred(f.name):
            for ln in open(f, encoding="utf-8"):
                g = json.loads(ln)
                g["_f"] = f.stem.split("__")[-1]
                out.append(g)
    return out


def is_ot(n):
    return "authold" in n or "tyndold" in n


def is_nt(n):
    return "authnew" in n or "tyndnew" in n


def is_e2(n):
    return any(s in n for s in E2_HELD)


def family(n):
    return "av" if "auth" in n else "tynd"


def dedupe(gs):
    """The Helsinki (-h) sample and the Penn parts (-p1 / -p2) overlap: one copy of each sentence per translation."""
    seen, out = set(), []
    for g in gs:
        key = (family(g["_f"]) if ("auth" in g["_f"] or "tynd" in g["_f"]) else g["_f"].split("-")[0], " ".join(STRIP(t["norm"]).lower() for t in g["tokens"]))
        if key in seen:
            continue
        seen.add(key)
        out.append(g)
    return out


def sid_of(g):
    return f"{g['_f']}:{g['units'][0]['sid']}"


def gview(g):
    return view_from_gold(g)


# ------------------------------------------------------------------ example pool and calibration items
def example_pool(ot):
    """Worked examples from the OT gold, per class and gold answer: dict[(class, answer)] -> [(ctx dict, sentence, answer text)]."""
    pool = defaultdict(list)
    for g in ot:
        if len(g["tokens"]) > 45:
            continue
        S = gview(g)
        recs = g["clauses"]
        for cls in ("C5", "C6", "C7"):
            for q in build_questions(S, recs, sid_of(g), cls, True):
                if q["gold"] is None or (q["class"] == "C6b" and q["gold"] == "W" and q["att_how"] != "clause"):
                    continue
                q["_S"] = None
                ans = example_answer(S, q)
                pool[(q["class"], q["gold"] if q["class"] != "C6b" else ("W" if q["gold"] == "W" else ("near" if q["gold"] == q["nearest"] else "far")))].append(
                    {"key": q.get("rel_word") or q.get("gw") or q.get("shape", ""), "gov": q.get("gov", ""), "len": q["hi"] - q["lo"] + 1,
                     "sentence": q["text"], "answer": ans, "sid": sid_of(g), "head": q["head"],
                     "fam": family(g["_f"]), "bk": book_chapter(g)})
    return pool


def book_chapter(g):
    """(book code, chapter) from the sentence id, e.g. 'AUTHOLD-1611-E2-H,2,1G.151' -> ('1G', '2'). The id's last number is a
    running sentence count, not a verse, so a verse has no key of its own: the same verse in the AV and in Tyndale is told
    by text (dedupe_pool)."""
    m = re.search(r",(\d+),(\w+)\.\d+$", g["units"][0]["sid"])
    return (m.group(2), m.group(1)) if m else None


# ------------------------------------------------------------------ the pool: one copy of each verse, none of a calibration verse
def _runs(sentence, n=None):
    """The n-word runs (default LEAK_RUN) of a sentence, lower-cased and punctuation-stripped."""
    n = n or LEAK_RUN
    w = _lw(sentence)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def _dup_sig(sentence):
    """What two copies of one verse share: the LEAK_RUN-word windows around the bracketed word; a sentence shorter than that is
    compared whole."""
    g = _grams(sentence)
    if g:
        return g
    w = tuple(_lw(sentence))
    return {w} if w else set()


def dedupe_pool(pool):
    """One copy of each verse. The AV and Tyndale give the same verse twice; the sentence ids carry book and chapter but no verse,
    so two pool examples are the same verse when they are of one class and one book and chapter, have the same bracketed word, and share
    a window around it (_dup_sig), one from each translation. The AV copy stays; the Tyndale copy goes. -> (pool, stats)"""
    flat = [(k, e) for k, v in sorted(pool.items()) for e in v]
    groups = defaultdict(list)
    for n, (k, e) in enumerate(flat):
        groups[(k[0], e["bk"], _bracket(e["sentence"]))].append(n)
    drop, differ = set(), 0
    for ids in groups.values():
        av = [n for n in ids if flat[n][1]["fam"] == "av"]
        for n in ids:
            k, e = flat[n]
            if e["fam"] == "av" or e["bk"] is None:
                continue
            sig = _dup_sig(e["sentence"])
            twins = [m for m in av if sig & _dup_sig(flat[m][1]["sentence"])]
            if twins:
                drop.add(n)
                differ += any(example_label(k[0], flat[m][1]["answer"]) != example_label(k[0], e["answer"]) for m in twins)
    out = defaultdict(list)
    for n, (k, e) in enumerate(flat):
        if n not in drop:
            out[k].append(e)
    return out, {"before": len(flat), "dropped": len(drop), "dropped_with_other_answer": differ,
                 "no_book_chapter": sum(1 for k, e in flat if e["bk"] is None)}


def drop_calibration_overlap(pool, cal_texts):
    """No example shares a LEAK_RUN-word run with a calibration sentence (the same verse in the other translation, or a repeated
    passage). -> (pool, number dropped)"""
    cal = set()
    for t in cal_texts:
        cal |= _runs(t)
    out, n = defaultdict(list), 0
    for k, v in pool.items():
        for e in v:
            if _runs(e["sentence"]) & cal:
                n += 1
            else:
                out[k].append(e)
    return out, n


def example_answer(S, q):
    c = q["class"]
    w = lambda k: STRIP(S[k - 1]["norm"])
    if c == "C6a":
        return {"relative": "A, a relative clause: it says more about a noun before it",
                "free": "B, a free relative: it stands for a noun of its own",
                "cleft": "C, a cleft: it is X that ...",
                "complement": "D, a content clause: what a verb or noun says or thinks"}[q["gold"]]
    if c == "C6b":
        return "W, the whole clause before it" if q["gold"] == "W" else f"the noun {w(q['gold'])}" + (" (not the nearest noun)" if q["gold"] != q["nearest"] else " (the nearest noun)")
    if c == "C7":
        return "A, it describes " + (w(q["noun"][0]) if q["noun"] else "a noun") if q["gold"] == "describes" else "B, it adds a circumstance to its clause"
    return "A, the purpose of the governing word" if q["gold"] == "purpose" else "B, a complement: what the governing word requires"


def pick_examples(q, pool, rnd, exclude_sid=()):
    c = q["class"]
    if c == "C6a":
        groups, per = ["relative", "free", "cleft", "complement"], 1
    elif c == "C6b":
        groups, per = ["near", "far", "W"], 1
    elif c == "C7":
        groups, per = ["describes", "circumstance"], 2
    else:
        groups, per = ["purpose", "complement"], 2
    key = q.get("rel_word") or q.get("gw") or q.get("shape", "")
    L = q["hi"] - q["lo"] + 1
    own = _runs(q["text"])
    clean = lambda e: e["sid"] not in exclude_sid and not (_runs(e["sentence"]) & own)   # never an example the reader could copy from
    chosen = []
    for gname in groups:
        cand = [e for e in pool.get((c, gname), []) if clean(e)]
        cand.sort(key=lambda e: -(3 * (e["key"] == key) + 2 * (e["gov"] == q.get("gov")) - abs(e["len"] - L) / 10) + rnd.random() * 0.01)
        take = []
        for e in cand:                                  # best first; never one that contradicts an example already chosen
            if len(take) < per and not any(find_conflicts([(c, e["sentence"], e["answer"]), (c, x["sentence"], x["answer"])]) for x in chosen + take):
                take.append(e)
        chosen += take
    if c == "C6b" and len(chosen) < 4:
        rest = [e for g2 in ("near", "far") for e in pool.get((c, g2), []) if e not in chosen and clean(e)]
        rnd.shuffle(rest)
        for e in rest:
            if len(chosen) < 4 and not any(find_conflicts([(c, e["sentence"], e["answer"]), (c, x["sentence"], x["answer"])]) for x in chosen):
                chosen.append(e)
    rnd.shuffle(chosen)
    return [{"sentence": e["sentence"], "answer": e["answer"]} for e in chosen]


CAL_SPEC = {
    # class -> list of (name, how found, expected canonical answer); each must be present in the OT gold
    "C6a": [("relative", "CP-REL on the nearest noun", "relative"), ("content", "CP-THT complement clause", "complement")],
    "C6b": [("near", "CP-REL on the nearest noun", "near"), ("far", "extraposed CP-REL whose gold head is a farther noun (1 Ne 3:20 shape)", "far"),
            ("clause", "CP-REL on the whole clause (Jacob 2:24 shape)", "W")],
    "C7": [("rrc", "RRC (describes)", "describes"), ("ppl", "IP-PPL adjoined to IP (circumstance)", "circumstance")],
    "C5": [("inf_prp", "Gen 2:15 'to dresse it', gold IP-INF-PRP", "purpose"), ("inf_cmp", "OT 'began to ...' complement", "complement"),
           ("fin_cmp", "command-verb that ... should complement", "complement"), ("fin_prp", "that ... might purpose", "purpose")],
}


def calibration_items(ot):
    """Pick each calibration item from the OT gold by the detector's own question and assert it is there with the expected
    gold answer. Returns {class: [question, ...]}. Calibration tests the reader on the gold's own view of the sentence."""
    byc = defaultdict(list)
    for g in sorted(ot, key=lambda g: (len(g["tokens"]), sid_of(g))):
        if not (6 <= len(g["tokens"]) <= 30):
            continue
        S = gview(g)
        for cls in ("C5", "C6", "C7"):
            for q in build_questions(S, g["clauses"], sid_of(g), cls, True):
                q["_g"] = g["tokens"]
                byc[q["class"]].append(q)
    cmdverbs = {"commanded", "command", "bade", "charged", "commandeth", "commaundeth", "commanding", "commandment", "bid", "bidde"}
    cal = {}

    def first(cls, pred, name):
        r = next((q for q in byc[cls] if pred(q)), None)
        assert r is not None, f"calibration item missing from the OT gold: {cls} {name}"
        return r
    cal["C6a"] = [first("C6a", lambda q: q["gold"] == "relative" and q["stanza"] == "relative", "relative"),
                  first("C6a", lambda q: q["gold"] == "complement", "content")]
    cal["C6b"] = [first("C6b", lambda q: q["gold"] == q["nearest"] and q["att_how"] == "np" and len(q["values"]) >= 4, "near"),
                  first("C6b", lambda q: q["att_how"] == "ich" and q["gold"] not in ("W", q["nearest"]) and q["gold"] in q["values"].values(), "far"),
                  first("C6b", lambda q: q["gold"] == "W", "clause")]
    cal["C7"] = [first("C7", lambda q: q["gold"] == "describes" and q["gold_rec"]["lab"] == "RRC", "rrc"),
                 first("C7", lambda q: q["gold"] == "circumstance", "ppl")]
    gen = next((q for q in byc["C5"] if q["ref"].endswith(".1") is False and q["gw"] in ("dresse", "dress") and q["gold"] == "purpose"
                and "keepe" in q["text"].lower()), None)
    if gen is None:
        gen = next((q for q in byc["C5"] if q["gw"] in ("dress", "dresse") and q["gold"] == "purpose"), None)
    assert gen is not None, "calibration item missing from the OT gold: Gen 2:15 'to dresse it'"
    cal["C5"] = [gen,
                 first("C5", lambda q: q["form"] == "inf" and q["gold"] == "complement" and q["gov"] == "began", "began to"),
                 first("C5", lambda q: q["form"] == "fin" and q["gold"] == "complement" and q["gov"] in cmdverbs, "command that should"),
                 first("C5", lambda q: q["form"] == "fin" and q["gold"] == "purpose", "that might purpose")]
    for cls, qs in cal.items():
        for q in qs:
            q.pop("_g", None)
    return cal


def cal_expect_key(q):
    return f"{q['class']}|{q['ref']}|{q['head']}"


def kind_of_c6b(q):
    return "W" if q["gold"] == "W" else ("near" if q["gold"] == q["nearest"] else "far")


def canon_expected(cls, q):
    return kind_of_c6b(q) if cls == "C6b" else q["gold"]


# ------------------------------------------------------------------ calibration of the detectors
def calibrate_detectors(ot):
    """Known-good each detector must find, known-bad it must not (m23). Refuses to report on a failure."""
    cal = calibration_items(ot)
    expect = {"C6a": ("relative", "complement"), "C6b": ("near", "far", "W"), "C7": ("describes", "circumstance"),
              "C5": ("purpose", "complement", "complement", "purpose")}
    for cls, qs in cal.items():
        got = tuple(canon_expected(cls, q) for q in qs)
        assert got == expect[cls], f"calibration: {cls} detector gave {got}, wanted {expect[cls]}"
    # known-bad: sentences with no relative, -ing clause or to-infinitive / that-modal clause, which must give no detection
    plain = [g for g in ot if [t["norm"] for t in g["tokens"]][:6] == ["In", "the", "beginning", "God", "created", "the"]]
    assert plain, "calibration: Gen 1:1 not in the OT gold"
    S = gview(plain[0])
    assert not detect_c6(S) and not detect_c7(S) and not detect_c5(S), "calibration: a detector fired on Gen 1:1, which has no such clause"
    # the detectors must also fire on hand-built known-good views
    def mk(ws, up, hd, dr, xp=None):
        return [dict(id=i + 1, norm=w, form=w, head=h, deprel=d, upos=u, xpos=(xp or {}).get(i + 1, u), lemma=w) for i, (w, u, h, d) in enumerate(zip(ws, up, hd, dr))]
    s6 = mk(["the", "man", "who", "came", "left"], ["DET", "NOUN", "PRON", "VERB", "VERB"], [2, 5, 4, 2, 0], ["det", "nsubj", "nsubj", "acl:relcl", "root"])
    d6 = detect_c6(s6)
    assert [d["head"] for d in d6] == [4], f"calibration: C6 detector on 'the man who came left' gave {d6}"
    s6b = mk(["that", "day", "came"], ["DET", "NOUN", "VERB"], [2, 3, 0], ["det", "nsubj", "root"])
    assert not detect_c6(s6b), "calibration: C6 fired on 'that day' (a determiner)"
    s7 = mk(["a", "man", "going", "home", "died"], ["DET", "NOUN", "VERB", "ADV", "VERB"], [2, 5, 2, 3, 0], ["det", "nsubj", "acl", "advmod", "root"], {3: "VBG"})
    d7 = detect_c7(s7)
    assert [(d["head"], d["shape"]) for d in d7] == [(3, "post-noun")], f"calibration: C7 detector gave {d7}"
    s7b = mk(["he", "was", "going", "home"], ["PRON", "AUX", "VERB", "ADV"], [3, 3, 0, 3], ["nsubj", "aux", "root", "advmod"], {3: "VBG"})
    assert not detect_c7(s7b), "calibration: C7 fired on a finite progressive"
    s5 = mk(["he", "came", "to", "see", "it"], ["PRON", "VERB", "PART", "VERB", "PRON"], [2, 0, 4, 2, 4], ["nsubj", "root", "mark", "advcl", "obj"])
    assert [d["head"] for d in detect_c5(s5)] == [4], "calibration: C5 detector missed 'came to see it'"
    s5b = mk(["he", "came", "and", "saw"], ["PRON", "VERB", "CCONJ", "VERB"], [2, 0, 4, 2], ["nsubj", "root", "cc", "conj"])
    assert not detect_c5(s5b), "calibration: C5 fired on a plain coordination"
    return cal


# ------------------------------------------------------------------ dry run counts and question assembly
def stanza_views(gs, parse_live, tags="stanza"):
    """tags="gold": a PROVISIONAL dry-run fallback for when Stanza cannot run (the machine was too loaded, 2026-12-11): the
    stored Stanza heads and labels with the GOLD's own upos / xpos. Not the m115 format; counts only, never for questions to readers.
    Stanza's own tags (and parse) on the gold tokens, as lever2_trial feeds them: pre-tokenised, spelling standardised."""
    parses = {}
    for ln in open(SUB / "eval/stanza-parses.jsonl", encoding="utf-8"):
        d = json.loads(ln)
        parses[(d["file"], d["sid"])] = d
    if tags == "gold":
        res = {}
        for g in gs:
            p = parses.get((g["file"], g["units"][0]["sid"]))
            if p and len(p["head"]) == len(g["tokens"]):
                res[sid_of(g)] = [dict(id=i + 1, norm=t["norm"], form=t["form"], head=p["head"][i], deprel=p["deprel"][i], upos=t["upos"],
                                       xpos=t["xpos"], lemma=t["norm"].lower()) for i, t in enumerate(g["tokens"])]
        print(f"PROVISIONAL tags from the gold (Stanza not run): {len(res)} of {len(gs)} sentences have a stored Stanza parse", flush=True)
        return res
    raise SystemExit("tags=stanza reads checkpointed shards: use load_views(); run the shard command first")


CHUNK = 50


def plan_chunks(gs):
    """Deterministic chunks of CHUNK sentences, numbered globally, so any shard count (and a rerun) maps onto the same files:
    'tag' chunks (a stored Stanza parse exists: Stanza supplies only tags and lemmas) then 'live' chunks (Stanza parses)."""
    parses = {}
    for ln in open(SUB / "eval/stanza-parses.jsonl", encoding="utf-8"):
        d = json.loads(ln)
        parses[(d["file"], d["sid"])] = d
    tag_items, live_items = [], []
    for g in sorted(gs, key=sid_of):
        p = parses.get((g["file"], g["units"][0]["sid"]))
        if p and len(p["head"]) == len(g["tokens"]):
            tag_items.append((g, p))
        else:
            live_items.append((g, None))
    chunks = []
    for kind, items in (("tag", tag_items), ("live", live_items)):
        for k in range(0, len(items), CHUNK):
            chunks.append((f"{kind}-c{k // CHUNK:04d}", kind, items[k:k + CHUNK]))
    return chunks


def run_chunk(path, fn):
    """Checkpoint: a finished chunk file is never redone; the file appears whole or not at all (write, then rename)."""
    if path.exists():
        return False
    data = fn()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
    return True


def _view_row(g, i, w, head, deprel):
    return dict(id=i + 1, norm=g["tokens"][i]["norm"], form=g["tokens"][i]["form"], head=head, deprel=deprel,
                upos=w.upos, xpos=w.xpos, lemma=w.lemma)


def run_shard(out, shard, of):
    """Process this shard's unfinished chunks (chunk number % of == shard), tag chunks first, so the tagging model is dropped
    before the parsing model is loaded (memory). Resumable: kill it at any time and run it again."""
    import time, gc
    nt = dedupe(load_clause_gold(is_nt))
    e2 = load_clause_gold(is_e2)
    chunks = plan_chunks(nt + e2)
    vdir = out / "views"
    vdir.mkdir(parents=True, exist_ok=True)
    mine = [c for n, c in enumerate(chunks) if n % of == shard and not (vdir / f"{c[0]}.json").exists()]
    print(f"shard {shard} of {of}: {len(mine)} unfinished chunks of {sum(1 for n in range(len(chunks)) if n % of == shard)}", flush=True)
    import stanza
    pipe, kind_loaded = None, None
    done_s, t0 = 0, time.time()
    for name, kind, items in mine:
        if kind_loaded != kind:
            pipe = None
            gc.collect()
            procs = "tokenize,pos,lemma" if kind == "tag" else "tokenize,pos,lemma,depparse"
            pipe = stanza.Pipeline("en", processors=procs, tokenize_pretokenized=True, verbose=False, download_method=None)
            kind_loaded = kind

        def work(items=items, pipe=pipe, kind=kind):
            doc = pipe([[t["norm"] for t in g["tokens"]] for g, _ in items])
            res = {}
            for (g, p), s in zip(items, doc.sentences):
                if len(s.words) != len(g["tokens"]):
                    continue
                if kind == "tag":
                    res[sid_of(g)] = [_view_row(g, i, w, p["head"][i], p["deprel"][i]) for i, w in enumerate(s.words)]
                else:
                    res[sid_of(g)] = [_view_row(g, i, w, int(w.head), w.deprel) for i, w in enumerate(s.words)]
            return res
        t1 = time.time()
        run_chunk(vdir / f"{name}.json", work)
        done_s += len(items)
        print(f"shard {shard} {name}: {len(items)} sentences in {time.time() - t1:.0f}s; running rate {done_s / (time.time() - t0):.2f} sentences/s", flush=True)
    print(f"shard {shard} finished: {done_s} sentences in {time.time() - t0:.0f}s = {done_s / max(1e-9, time.time() - t0):.2f} sentences/s", flush=True)


def load_views(vdir, gs):
    """Merge the checkpointed chunks. Refuses if any chunk is missing (a partial run is never reported as a result)."""
    chunks = plan_chunks(gs)
    missing = [c[0] for c in chunks if not (vdir / f"{c[0]}.json").exists()]
    if missing:
        raise SystemExit(f"{len(missing)} of {len(chunks)} view chunks are not finished (first: {missing[0]}): run the shard command again")
    res = {}
    for c in chunks:
        res.update(json.loads((vdir / f"{c[0]}.json").read_text(encoding="utf-8")))
    return res


def stratified(qs, cap, key, rnd):
    """Up to cap questions, shared as evenly as possible over the strata (so each option keeps at least 30 where it can)."""
    by = defaultdict(list)
    for q in qs:
        by[key(q)].append(q)
    for v in by.values():
        rnd.shuffle(v)
    take = {k: 0 for k in by}
    left = cap
    while left > 0 and any(take[k] < len(by[k]) for k in by):
        open_ = [k for k in by if take[k] < len(by[k])]
        step = max(1, left // len(open_))
        for k in open_:
            n = min(step, len(by[k]) - take[k], left)
            take[k] += n; left -= n
            if left <= 0:
                break
    out = []
    for k, v in by.items():
        out += v[:take[k]]
    return out


def stratum_key(q):
    c = q["class"]
    if c == "C7":
        return (q["gold"], q["shape"])
    if c == "C6b":
        return kind_of_c6b(q)
    return q["gold"]


def prepare(out, classes, dry, parse_live=True, tags="stanza", views_dir=None):
    ot = dedupe(load_clause_gold(lambda n: is_ot(n)))
    cal = calibrate_detectors(ot)
    print("detector calibration passed; calibration items:", {c: len(v) for c, v in cal.items()})
    nt = dedupe(load_clause_gold(lambda n: is_nt(n)))
    e2 = load_clause_gold(lambda n: is_e2(n))
    test_sids = {sid_of(g) for g in nt + e2}
    cal_sids = {q["ref"] for qs in cal.values() for q in qs}
    assert not cal_sids & test_sids, "calibration: a calibration sentence is in the test set"
    dedupe_calibrate()
    pool = example_pool([g for g in ot if sid_of(g) not in cal_sids])
    pool, pst = dedupe_pool(pool)
    pool, ncal = drop_calibration_overlap(pool, [q["text"] for qs in cal.values() for q in qs])
    print(f"example pool: {pst['before']} examples; one copy of each verse: {pst['dropped']} Tyndale twins dropped ({pst['dropped_with_other_answer']} with another answer than the AV's); "
          f"{ncal} dropped for sharing a {LEAK_RUN}-word run with a calibration sentence; {sum(len(v) for v in pool.values())} left")
    rnd = random.Random(SEED)
    print("example pool (class, answer): " + ", ".join(f"{k[0]}/{k[1]} {len(v)}" for k, v in sorted(pool.items())))
    views = stanza_views(nt + e2, parse_live, tags) if tags == "gold" else load_views(views_dir or (out / "views"), nt + e2)
    lines = []
    allq, report = [], {}
    for cls in classes:
        qs = []
        for setname, gs in (("nt", nt), ("e2", e2)):
            for g in gs:
                S = views.get(sid_of(g))
                if not S:
                    continue
                for q in build_questions(S, g["clauses"], sid_of(g), cls, True):
                    q["set"] = setname
                    qs.append(q)
        for sub in sorted({q["class"] for q in qs}):
            sq = [q for q in qs if q["class"] == sub]
            has = [q for q in sq if q["gold"] is not None]
            off = [q for q in has if q["gold"] in q["values"].values()] if sub == "C6b" else has
            report[sub] = (sq, has, off)
        calls = BUDGET_CALLS[cls]
        subs = sorted({q["class"] for q in qs})
        per_sub = calls * (PER_CALL - N_CAL) // len(subs)
        for sub in subs:
            sq, has, off = report[sub]
            ntq = [q for q in has if q["set"] == "nt"]
            e2q = [q for q in has if q["set"] == "e2"]
            sel = stratified(ntq, int(per_sub * NT_SHARE), stratum_key, rnd) + stratified(e2q, per_sub - int(per_sub * NT_SHARE), stratum_key, rnd)
            for q in sel:
                q["offered"] = q["gold"] in q["values"].values()
            q_ = sel
            for q in q_:
                q["examples"] = pick_examples(q, pool, rnd)
            allq += q_
    # counts report
    L = [f"lever2 C5/C6/C7 dry run, seed {SEED}; test = NT (AV + Tyndale, h/p copies deduplicated) {len(nt)} sentences, e2 non-biblical {len(e2)} sentences",
         f"Stanza views built for {len(views)} of {len(nt) + len(e2)} sentences", ""]
    for sub, (sq, has, off) in sorted(report.items()):
        L.append(f"## {sub}: detector fired {len(sq)} times; a gold clause answers it on {len(has)} (no gold clause at that token: {len(sq) - len(has)})")
        for st in ("nt", "e2"):
            c = Counter(kind_of_c6b(q) if sub == "C6b" else q["gold"] for q in has if q["set"] == st)
            sw = sum(1 for q in has if q["set"] == st and q["stanza"] != q["gold"])
            L.append(f"   {st}: gold answers {dict(c)}; Stanza wrong on {sw} of {sum(c.values())}")
        if sub == "C7":
            L.append("   shapes (gold present): " + str(dict(Counter((q["shape"], q["gold"]) for q in has))))
            L.append("   shapes (all detections): " + str(dict(Counter(q["shape"] for q in sq))))
        if sub == "C5":
            L.append("   forms: " + str(dict(Counter((q["form"], q["gold"]) for q in has))))
        if sub in ("C6a", "C6b"):
            L.append("   span / head check (Stanza clause span against the gold clause): " + str(dict(Counter(q["span"] for q in has))))
        if sub == "C6b":
            L.append(f"   gold head offered among the options: {len(off)} of {len(has)}; gold = whole clause {sum(1 for q in has if q['gold'] == 'W')}")
            hf = sum(1 for q in has if q["stanza"] != q["gold"])
            L.append(f"   Stanza's head differs from the gold's on {hf} of {len(has)}")
        zero = " (a ZERO: the detector passed calibration, so this is a claim)" if not sq else ""
        L.append(f"   questions drawn within the budget: {sum(1 for q in allq if q['class'] == sub)}{zero}")
    text = "\n".join(L)
    print(text)
    out.mkdir(parents=True, exist_ok=True)
    (out / ("counts-PROVISIONAL-gold-tags.txt" if tags == "gold" else "counts.txt")).write_text(text, encoding="utf-8")
    if dry:
        print(leak_gate(allq, out.name))
        print(conflict_gate(allq, pool, out))
        return
    final, launch, pending = [], [], []
    for cls in classes:
        subs = sorted({q["class"] for q in allq if q["class"].startswith(cls)})
        for sub in subs:
            sq = [q for q in allq if q["class"] == sub]
            rnd.shuffle(sq)
            n = PER_CALL - N_CAL
            for b in range(0, len(sq), n):
                bid = f"{sub}-b{b // n + 1:03d}"
                chunk = sq[b:b + n]
                bno = b // n
                cq = cal[sub]
                if sub == "C5":                           # one purpose and one complement item, alternating the two shapes by call
                    cq = [cal["C5"][0], cal["C5"][1]] if bno % 2 == 0 else [cal["C5"][3], cal["C5"][2]]
                elif sub == "C6b":
                    cq = [cal["C6b"][bno % 3], cal["C6b"][(bno + 1) % 3]]
                for j, c in enumerate(cq):
                    k = dict(c, id=f"K{bid}{'ab'[j]}", set="cal", examples=pick_examples(c, pool, rnd, {c["ref"]}))
                    k["cal_expect"] = canon_expected(sub, c)
                    chunk = chunk + [k]; final.append(k)
                for q in sq[b:b + n]:
                    q["id"] = f"{sub}{len(final) + 1:05d}"; final.append(q)
                rnd.shuffle(chunk)
                for q in chunk:
                    q["batch"] = bid
                pending.append((bid, json.dumps([reader_view(q) for q in chunk], indent=1, ensure_ascii=False)))
                for r in ("R1", "R2"):
                    launch.append(f"{r} {bid}")
    print(leak_gate(final, out.name))            # fails the build before any file is written
    print(conflict_gate(final, pool, out))
    (out / "batches").mkdir(exist_ok=True); (out / "answers").mkdir(exist_ok=True); (out / "prompts").mkdir(exist_ok=True)
    for bid, body in pending:
        (out / "batches" / f"{bid}.json").write_text(body, encoding="utf-8")
        for r in ("R1", "R2"):
            write_prompt(out, r, bid)
    for q in final:
        q.pop("_S", None)
        if tags == "gold":
            q["provisional"] = True            # tags from the gold, not Stanza: the files exercise the harness, they are not for readers
    (out / "questions.json").write_text(json.dumps(final, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "launch-list.txt").write_text("\n".join(launch), encoding="utf-8")
    print(f"wrote {len(final)} questions, {len(launch) // 2} batches, {len(launch)} reader prompts -> {out}")


READER_PROMPT = """You are one of two independent readers for a closed-question reading test on early modern English (1500s-1600s prose, spelling already standardised, punctuation removed).
Work alone. Do not read any file other than the one named below, do not run any program, and do not look anything up. Answer from the sentence and the worked examples only.

Read this file, a JSON list of questions: {batch}
Each question has a sentence with one word in [square brackets], a question about it, options with letters (A, B, ...) and worked examples (a sentence with its answer). Choose ONE answer per question.
- Answer with the option letter, e.g. "B".
- If none of the options is right, answer "N:" followed by the right word exactly as it appears in the sentence (for example "N:went"), except that for a kind question a bare "N" is enough.
- If you cannot tell, answer "unsure".
Do not guess a pattern across questions; each stands alone. Do not mention that any question is a check.

Then write a JSON list, one object per question, to this file: {answers}
Each object: {{"id": "<the question id>", "answer": "<letter or N:word or unsure>", "why": "<one short sentence>"}}.
Answer every question in the file. Reply "done" when the file is written.
"""


def write_prompt(out, reader, bid):
    (out / "prompts" / f"{reader}__{bid}.txt").write_text(
        READER_PROMPT.format(batch=(out / "batches" / f"{bid}.json").as_posix(), answers=(out / "answers" / f"{reader}__{bid}.json").as_posix()), encoding="utf-8")


def launch(out):
    if any(q.get("provisional") for q in json.loads((out / "questions.json").read_text(encoding="utf-8"))):
        raise SystemExit("these questions were built with PROVISIONAL gold tags (Stanza did not run): not for readers; rerun prepare with --tags stanza")
    for ln in (out / "launch-list.txt").read_text(encoding="utf-8").splitlines():
        r, b = ln.split()
        print(f"{r} {b}: Read and follow {(out / 'prompts' / f'{r}__{b}.txt').as_posix()}")


# ------------------------------------------------------------------ scoring
class CalibrationError(Exception):
    pass


LEAK_RUN = 6


def _lw(t):
    return [w for w in (STRIP(x).lower() for x in t.split()) if w]


def leak_check(q):
    """atu-method's overlap check: True when a run of LEAK_RUN words of the question's sentence is also in one of its own
    worked examples (the reader could copy the answer). Fails closed: a question without its text or examples stops scoring."""
    if not isinstance(q.get("text"), str) or not isinstance(q.get("examples"), list):
        raise CalibrationError(f"question {q.get('id')} has no sentence or no examples: the overlap check cannot run; refusing to score")
    grams = _runs(q["text"])
    return any(_runs(e["sentence"]) & grams for e in q["examples"])


def leak_calibrate():
    """Known-good the check must flag (Gen 2:15 'to dress it', shared run in its own example) and known-bad it must not
    (a 5-word overlap; no overlap)."""
    base = "and the LORD God took the man and put him into the garden of Eden to [dress] it and to keep it"
    hit = {"id": "x", "text": base, "examples": [{"sentence": "and put him into the garden of Eden to [keep] it", "answer": "A"}]}
    near = {"id": "y", "text": base, "examples": [{"sentence": "him into the garden of Rome", "answer": "A"}]}
    none = {"id": "z", "text": base, "examples": [{"sentence": "then began men to [call] upon the name of the Lord", "answer": "B"}]}
    assert leak_check(hit), "calibration: the overlap check missed a shared 6-word run (Gen 2:15 shape)"
    assert not leak_check(near), "calibration: the overlap check flagged a 5-word overlap"
    assert not leak_check(none), "calibration: the overlap check flagged a question with no overlap"
    try:
        leak_check({"id": "w", "text": "a b c"})
    except CalibrationError:
        pass
    else:
        raise AssertionError("calibration: the overlap check did not fail closed on a question with no examples")


def wilson_low(k, n, z=1.0):
    if not n:
        return 0.0
    p = k / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def score(out, verbose=True, calib_ok=None, exclude=(), save="score.md", cal_ignore=()):
    """Reads <out>/questions.json and <out>/answers. Calibration is checked first: a calibration item whose stored gold
    differs from what its recorded expectation says (a planted wrong label) stops the scoring."""
    qs = {q["id"]: q for q in json.loads((out / "questions.json").read_text(encoding="utf-8"))}
    for k, q in qs.items():
        if q["set"] == "cal":
            want = q["cal_expect"]
            have = kind_of_c6b(q) if q["class"] == "C6b" else q["gold"]
            if have != want:
                raise CalibrationError(f"calibration item {k}: its gold label {have!r} is not the recorded expectation {want!r}; refusing to score")
    excl = sorted(set(exclude))
    bad = [k for k in excl if k not in qs or qs[k]["set"] == "cal"]
    if bad:
        raise CalibrationError(f"--exclude names ids that are not real items of this run: {bad}; refusing to score")
    ans = defaultdict(dict)
    for f in (out / "answers").glob("*.json"):
        for a in json.loads(f.read_text(encoding="utf-8")):
            ans[f.stem.split("__")[0]][a["id"]] = a.get("answer")
    R = sorted(ans)
    if len(R) != 2:
        raise CalibrationError(f"two independent readers needed, found {R}")
    all_batch = {k: q["batch"] for k, q in qs.items()}
    leak_calibrate()
    leaks = {k for k, q in qs.items() if leak_check(q)}
    if "KC5-b001a" in qs and "KC5-b001a" not in leaks:
        raise CalibrationError("calibration: the known case KC5-b001a (Gen 2:15 'to dress it') was not flagged by the overlap check; refusing to score")
    real_leaks = sorted(k for k in leaks if qs[k]["set"] != "cal")
    cal_leaks = sorted(k for k in leaks if qs[k]["set"] == "cal")
    dropped = defaultdict(set)
    batches = {q["batch"] for q in qs.values()}
    ign = {k for k, q in qs.items() if q["set"] == "cal" and q["cal_expect"] in set(cal_ignore)}
    clean_cal = {b: [k for k, q in qs.items() if q["set"] == "cal" and q["batch"] == b and k not in leaks and k not in ign] for b in batches}
    unverified = sorted(b for b in batches if not clean_cal[b])          # every calibration item of the call leaks: not counted
    cal_fig = {}
    ign_fig = {r: [0, 0] for r in R}
    for r in R:
        ok_all = n_all = ok_cl = n_cl = 0
        for k, q in qs.items():
            if q["set"] == "cal" and k in ans[r]:
                hit = resolve(q, ans[r][k]) == q["gold"]
                n_all += 1; ok_all += hit
                if k in ign:
                    ign_fig[r][0] += hit; ign_fig[r][1] += 1
                if k not in leaks and k not in ign:
                    n_cl += 1; ok_cl += hit
                    if not hit:
                        dropped[r].add(q["batch"])
        dropped[r] |= set(unverified)
        cal_fig[r] = (ok_cl, n_cl, ok_all, n_all)
        if verbose and ign:
            print(f"{r}: calibration items ignored for the drop rule ({sorted(set(cal_ignore))}; gold not calibrated): hit {ign_fig[r][0]} of {ign_fig[r][1]}")
        if verbose:
            print(f"{r}: calibration on NON-leaking items {ok_cl} of {n_cl}; all items {ok_all} of {n_all} (inflated by the leaking ones); "
                  f"{len(dropped[r])} of {len(batches)} calls not counted ({len(unverified)} with no clean calibration item)")
        if len(dropped[r]) > 0.25 * len(batches):
            raise CalibrationError(f"{r} missed calibration in {len(dropped[r])} of {len(batches)} calls: reader or gold label wrong; refusing to score")
    qs = {k: q for k, q in qs.items() if k not in real_leaks and k not in excl}   # a leaked or example-conflicted real item enters no gate table
    cols = ["agree with Stanza", "fixed", "broke", "churn", "disagree or unsure"]
    res = {}
    CLS = tuple(c for c in ("C5", "C6a", "C6b", "C7") if any(q["class"] == c for q in qs.values()))
    lines = []
    lines.append(f"Overlap check (a {LEAK_RUN}-word run of the sentence is in one of its own worked examples): {len(real_leaks)} real item(s) leaked and excluded from every table: "
                 + (", ".join(f"{k} (batch {all_batch[k]})" for k in real_leaks) or "none") + f"; {len(cal_leaks)} calibration item(s) leak.")
    if ign:
        lines.append(f"Calibration items with expected answer {sorted(set(cal_ignore))} are IGNORED for the drop rule (their gold is not calibrated): "
                     + "; ".join(f"{r} hit {ign_fig[r][0]} of {ign_fig[r][1]}" for r in R) + f"; calls left with no clean calibration item are not counted ({len(unverified)}).")
    if excl:
        lines.append("Example-conflicted, excluded (named with --exclude; out of every table): " + ", ".join(f"{k} ({all_batch[k]})" for k in excl))
    for r in R:
        o1, n1, o2, n2 = cal_fig[r]
        lines.append(f"- {r}: calibration accuracy on non-leaking items {o1} of {n1}; all items {o2} of {n2} (inflated); calls with no clean calibration item, not counted: {len(unverified)}")
    lines.append("")

    def tally(sel):
        c = Counter()
        for q in sel:
            if all(q["id"] in ans[r] and q["batch"] not in dropped[r] for r in R):
                c[outcome(q, [resolve(q, ans[r][q["id"]]) for r in R])] += 1
        return c

    def row(label, c):
        n = sum(c.values())
        return f"| {label} | {n} | " + " | ".join(str(c[x]) for x in cols) + f" | {c['fixed']} : {c['broke'] + c['churn']} |"

    lines.append("| group | questions | " + " | ".join(cols) + " | fixed : (broke + churn) |")
    lines.append("|---|---|" + "---|" * len(cols) + "---|")
    for cls in CLS:
        for st in ("nt", "e2"):
            sel = [q for q in qs.values() if q["class"] == cls and q["set"] == st and q["offered"]]
            gated = [q for q in sel if not (cls == "C6a" and q["gold"] == "cleft") and not (cls == "C6b" and q["gold"] == "W")]
            res[(cls, st)] = tally(gated)
            lines.append(row(f"{cls} {st} (gated)", res[(cls, st)]))
        for st in ("nt", "e2"):
            for name, pred in (("not offered", lambda q: not q["offered"]), ("cleft (not gated)", lambda q: cls == "C6a" and q["gold"] == "cleft" and q["offered"]),
                               ("whole clause W (not gated)", lambda q: cls == "C6b" and q["gold"] == "W" and q["offered"])):
                sel = [q for q in qs.values() if q["class"] == cls and q["set"] == st and pred(q)]
                if sel:
                    lines.append(row(f"{cls} {st} {name}", tally(sel)))
    lines.append("")
    lines.append("Coverage of ALL Stanza errors beside fixed:broke (NT, offered): fixed / Stanza wrong")
    for cls in CLS:
        sel = [q for q in qs.values() if q["class"] == cls and q["set"] == "nt" and q["offered"]]
        sw = sum(1 for q in sel if q["stanza"] != q["gold"])
        fx = res[(cls, "nt")]["fixed"]
        lines.append(f"- {cls}: {fx} fixed of {sw} Stanza errors ({100 * fx / max(1, sw):.0f}%); Stanza right on {len(sel) - sw} of {len(sel)}")
    lines.append("")
    lines.append("Span and head check (relative clauses; faults reported apart, per m111 amendment of 2026-12-10): outcome by Stanza's clause span against the gold's")
    for cls in [c for c in ("C6a", "C6b") if c in CLS]:
        for f in SEEN_FAULT:
            sel = [q for q in qs.values() if q["class"] == cls and q["set"] == "nt" and q["offered"] and q.get("span") == f]
            if sel:
                lines.append(row(f"{cls} span {f}", tally(sel)))
    lines.append("")
    lines.append("C7 by shape (NT):")
    for shape in ("post-noun", "fronted", "subject-adjacent", "other"):
        for g in ("describes", "circumstance"):
            sel = [q for q in qs.values() if q["class"] == "C7" and q["set"] == "nt" and q["shape"] == shape and q["gold"] == g]
            if sel:
                lines.append(row(f"C7 {shape} / gold {g}", tally(sel)))
    lines.append("")
    lines.append("Gate per class (fixed >= 3 x (broke + churn); agreement >= 85%; e2 fixed >= broke + churn; cleft and W left out):")
    verdict = {}
    for cls in CLS:
        c, e = res[(cls, "nt")], res[(cls, "e2")]
        n = sum(c.values())
        agree = n - c["disagree or unsure"]
        bc = c["broke"] + c["churn"]
        ok = n > 0 and c["fixed"] >= 3 * bc and agree >= 0.85 * n and e["fixed"] >= e["broke"] + e["churn"]
        note = ""
        if cls == "C7":
            d = tally([q for q in qs.values() if q["class"] == "C7" and q["set"] == "nt" and q["offered"] and q["gold"] == "describes"])
            fx, bcd = d["fixed"], d["broke"] + d["churn"]
            margin_ok = (fx - math.sqrt(fx)) >= 3 * (bcd + math.sqrt(bcd))
            note = f"; describes side: n={sum(d.values())}, fixed {fx}, broke+churn {bcd}, margin (+-1 sqrt count) {'holds' if margin_ok else 'does NOT hold: counts as not passed'}"
            ok = ok and margin_ok
        verdict[cls] = ok
        lines.append(f"- {cls}: {'PASS' if ok else 'FAIL'} (NT {c['fixed']} : {bc}, agreement {100 * agree / max(1, n):.0f}% of {n}; e2 {e['fixed']} : {e['broke'] + e['churn']}){note}")
    lines.append("- C6 as a whole passes per part: kind (C6a) and attachment (C6b) are gated apart.")
    text = "\n".join(lines)
    if verbose:
        print(text)
    (out / save).write_text(text, encoding="utf-8")
    return verdict


def leaks_report(out):
    qs = json.loads((out / "questions.json").read_text(encoding="utf-8"))
    leak_calibrate()
    fl = {q["id"] for q in qs if leak_check(q)}
    cal = [q for q in qs if q["set"] == "cal"]
    real = [q for q in qs if q["set"] != "cal"]
    print(f"overlap check on {out.name}: calibration items {sum(q['id'] in fl for q in cal)} of {len(cal)} leak; "
          f"real items {sum(q['id'] in fl for q in real)} of {len(real)} leak: " + (", ".join(f"{q['id']} (batch {q['batch']})" for q in real if q["id"] in fl) or "none"))
    both = sorted({q["batch"] for q in cal if all(c["id"] in fl for c in cal if c["batch"] == q["batch"])})
    print(f"calls whose every calibration item leaks (not counted by score): {len(both)}" + (": " + ", ".join(both) if both else ""))
    if any(q["id"] == "KC5-b001a" for q in qs):
        assert "KC5-b001a" in fl, "known case KC5-b001a not flagged"
        print("known case KC5-b001a flagged")


# ------------------------------------------------------------------ conflicting worked examples (read-only report)
ANS_LABEL = {"C5": {"A": "purpose", "B": "complement"}, "C6a": {"A": "relative", "B": "free", "C": "cleft", "D": "complement"},
             "C7": {"A": "describes", "B": "circumstance"}}


def _bracket(sentence):
    m = re.findall(r"\[([^\]]+)\]", sentence)
    return STRIP(m[0]).lower() if m else ""


def _grams(sentence):
    """The 6-word windows that contain the bracketed word: two sentences share one only when they share the same stretch of
    text around the same clause (a long sentence with two clauses, each bracketed in its own example, is not a conflict)."""
    toks = [(STRIP(x).lower(), "[" in x) for x in sentence.split()]
    toks = [(w, b) for w, b in toks if w]
    w = [t[0] for t in toks]
    at = next((i for i, t in enumerate(toks) if t[1]), None)
    return {tuple(w[i:i + LEAK_RUN]) for i in range(len(w) - LEAK_RUN + 1) if at is None or i <= at < i + LEAK_RUN}


def example_label(cls, answer):
    """The canonical answer an example's answer text stands for."""
    if cls == "C6b":
        return "W" if answer.startswith("W,") else ("near" if "(the nearest noun)" in answer else "far")
    return ANS_LABEL[cls][answer.split(",")[0].strip()]


def find_conflicts(exs):
    """exs: [(class, sentence, answer text)] (duplicates allowed). Returns the conflicting pairs: same bracketed word, a 6-word run
    in common, different canonical answers. An identical sentence with an identical answer is not a conflict."""
    uniq = sorted({(c, sen, ans) for c, sen, ans in exs})
    by_gram = defaultdict(list)
    for i, (c, sen, ans) in enumerate(uniq):
        for g in _grams(sen):
            by_gram[(c, g)].append(i)
    pairs = set()
    for ids in by_gram.values():
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                pairs.add((ids[x], ids[y]))
    out = []
    for i, j in sorted(pairs):
        (c, s1, a1), (_, s2, a2) = uniq[i], uniq[j]
        if _bracket(s1) == _bracket(s2) and example_label(c, a1) != example_label(c, a2):
            out.append((c, s1, a1, s2, a2))
    return out


def conflicts_calibrate():
    av = "and the LORD God took the man and put him into the garden of Eden to [dress] it and to keep it"
    ty = "and the LORD God took the man and put him in the garden of Eden to [dress] it and to keep it"
    pa, pb = "A, the purpose of the governing word", "B, a complement: what the governing word requires"
    assert len(find_conflicts([("C5", av, pa), ("C5", ty, pb)])) == 1, "calibration: the Gen 2:15 pair (two translations, two answers) was not found"
    assert not find_conflicts([("C5", av, pa), ("C5", av, pa), ("C5", ty, pa)]), "calibration: an identical sentence with an identical answer was flagged"
    assert not find_conflicts([("C5", av, pa), ("C5", av.replace("[dress]", "dress").replace("keep", "[keep]"), pb)]), "calibration: a different bracketed word was flagged"
    two = "and God saw [that] it was good and God made the beast and every thing that creeps upon the earth after his kind"
    two2 = "and God saw that it was good and God made the beast and every thing [that] creeps upon the earth after his kind"
    assert not find_conflicts([("C6a", two, "D, a content clause"), ("C6a", two2, "A, a relative clause")]), "calibration: two clauses of one sentence, each bracketed in its own example, were flagged"
    assert not find_conflicts([("C5", "then began men to [call] upon the name of the Lord", pb), ("C5", av, pa)]), "calibration: unrelated sentences were flagged"


# ------------------------------------------------------------------ the build's own checks: dedupe, leaks (fail), conflicts (flag)
class BuildError(Exception):
    pass


def _iid(q):
    return q.get("id") or f"{q.get('ref')}|{q.get('head')}"


_AV = "and the LORD God took the man and put him into the garden of Eden to [dress] it and to keep it"
_TY = "and the Lord God took Adam and put him in the garden of Eden to [dress] it and to keep it"
_PA, _PB = "A, the purpose of the governing word", "B, a complement: what the governing word requires"


def _pe(sentence, answer, fam, bk=("1G", "2")):
    return {"sentence": sentence, "answer": answer, "fam": fam, "bk": bk, "sid": f"{fam}:{sentence[:12]}", "key": "to", "gov": "", "len": 3, "head": 1}


def dedupe_calibrate():
    """Known-good: the same verse in the AV and in Tyndale (Gen 2:15, with a different answer on each) leaves one copy, the AV's.
    Known-bad, must stay: a Tyndale example with no AV twin; the same text in another chapter; another bracketed word; two examples of one
    translation; an example of another class."""
    pool = defaultdict(list, {("C5", "purpose"): [_pe(_AV, _PA, "av")], ("C5", "complement"): [_pe(_TY, _PB, "tynd")]})
    out, st = dedupe_pool(pool)
    kept = [(k, e["fam"]) for k, v in out.items() for e in v]
    assert kept == [(("C5", "purpose"), "av")] and st["dropped"] == 1 and st["dropped_with_other_answer"] == 1, f"calibration: the Gen 2:15 AV / Tyndale pair was not reduced to the AV copy: {kept} {st}"
    lone = defaultdict(list, {("C5", "purpose"): [_pe(_TY, _PA, "tynd")]})
    assert dedupe_pool(lone)[1]["dropped"] == 0, "calibration: a Tyndale example with no AV twin was dropped"
    other_ch = defaultdict(list, {("C5", "purpose"): [_pe(_AV, _PA, "av")], ("C5", "complement"): [_pe(_TY, _PA, "tynd", ("1G", "3"))]})
    assert dedupe_pool(other_ch)[1]["dropped"] == 0, "calibration: the same text in another chapter was merged"
    other_w = defaultdict(list, {("C5", "purpose"): [_pe(_AV, _PA, "av")], ("C5", "complement"): [_pe(_TY.replace("[dress]", "dress").replace("keep", "[keep]"), _PA, "tynd")]})
    assert dedupe_pool(other_w)[1]["dropped"] == 0, "calibration: a different bracketed word was merged"
    same_tr = defaultdict(list, {("C5", "purpose"): [_pe(_AV, _PA, "av"), _pe(_AV.replace("into", "in"), _PA, "av")]})
    assert dedupe_pool(same_tr)[1]["dropped"] == 0, "calibration: two examples of one translation were merged"
    other_c = defaultdict(list, {("C5", "purpose"): [_pe(_AV, _PA, "av")], ("C7", "describes"): [_pe(_TY, "A, it describes", "tynd")]})
    assert dedupe_pool(other_c)[1]["dropped"] == 0, "calibration: examples of two classes were merged"
    # the calibration-verse filter: the Tyndale twin of a calibration sentence goes; an unrelated example stays
    p2 = defaultdict(list, {("C5", "purpose"): [_pe(_TY, _PA, "tynd"), _pe("then began men to [call] upon the name of the Lord", _PB, "av", ("1G", "4"))]})
    out2, n2 = drop_calibration_overlap(p2, [_AV])
    assert n2 == 1 and [e["fam"] for v in out2.values() for e in v] == ["av"], "calibration: the calibration verse's other-translation twin was not dropped alone"


_PLANT_LEAK = {"id": "PLANTED-LEAK", "ref": "x", "head": 1, "set": "cal", "text": _AV,
               "examples": [{"sentence": _TY, "answer": _PA}, {"sentence": "then began men to [call] upon the name of the Lord", "answer": _PB}]}
_PLANT_CONFLICT = {"id": "PLANTED-CONFLICT", "ref": "x", "head": 2, "set": "nt", "class": "C5", "text": "nothing in common here at all",
                   "examples": [{"sentence": _AV, "answer": _PA}, {"sentence": _TY, "answer": _PB}]}


def leak_gate(items, label):
    """FAILS THE BUILD (BuildError) if any item's own sentence shares a LEAK_RUN-word run with one of its worked examples; a
    calibration item is named as such. A checker that fails its calibration refuses to report. A zero is only reported after the check
    has found a planted leak in the same call."""
    leak_calibrate()
    flagged = {_iid(q) for q in list(items) + [_PLANT_LEAK] if leak_check(q)}
    if "PLANTED-LEAK" not in flagged:
        raise BuildError("leak check: the planted leak was not found; refusing to report")
    bad = [q for q in items if _iid(q) in flagged]
    if bad:
        raise BuildError(f"LEAK CHECK FAILED on {label}: {sum(q['set'] == 'cal' for q in bad)} calibration and {sum(q['set'] != 'cal' for q in bad)} real "
                         f"item(s) share a {LEAK_RUN}-word run with a worked example: " + ", ".join(_iid(q) for q in bad))
    return f"leak check on {label}: 0 of {len(items)} items share a {LEAK_RUN}-word run with a worked example (planted leak found in the same run)"


def item_conflicts(items):
    """The items whose own worked examples hold a conflicting pair (same bracketed word, shared window, different answers)."""
    return [q for q in items if find_conflicts([(q["class"], e["sentence"], e["answer"]) for e in q["examples"]])]


def conflict_gate(items, pool, out=None):
    """FLAGS (does not fail): conflicting pairs inside the pool, and the items whose own examples hold one. Calibrated first; a
    zero is reported only after the planted conflicting item was found in the same call. Writes example-checks.txt to out."""
    conflicts_calibrate()
    if _iid(_PLANT_CONFLICT) not in {_iid(q) for q in item_conflicts(list(items) + [_PLANT_CONFLICT])}:
        raise BuildError("conflict check: the planted conflicting item was not found; refusing to report")
    pp = find_conflicts([(k[0], e["sentence"], e["answer"]) for k, v in pool.items() for e in v])
    held = item_conflicts(items)
    msg = (f"conflict check: {len(pp)} conflicting pairs in the pool; {len(held)} of {len(items)} items hold such a pair "
           f"({sum(q['set'] == 'cal' for q in held)} calibration, {sum(q['set'] != 'cal' for q in held)} real)" + (" (planted conflict found in the same run)" if not held else ""))
    if out is not None:
        L = [msg, "", "items: " + (", ".join(_iid(q) for q in held) or "none"), "", "pool pairs:"]
        for c, s1, a1, s2, a2 in pp:
            L += [f"- {c}: `{s1}` -> {a1.split(',')[0]}", f"  vs `{s2}` -> {a2.split(',')[0]}"]
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "example-checks.txt").write_text("\n".join(L), encoding="utf-8")
    return msg


def conflicts_report(runs):
    """Read-only. For each run folder: every pair of worked examples shipped to readers that conflict, every question whose own
    examples hold such a pair, and every question whose sentence overlaps an example with a different answer. Writes <run>/conflicts.md."""
    conflicts_calibrate()
    for out in runs:
        qs = json.loads((out / "questions.json").read_text(encoding="utf-8"))
        exs = [(q["class"], e["sentence"], e["answer"]) for q in qs for e in q["examples"]]
        conf = find_conflicts(exs)
        cset = {(c, s1, a1, s2, a2) for c, s1, a1, s2, a2 in conf}
        pairkey = {}
        for c, s1, a1, s2, a2 in conf:
            pairkey[(c, s1, a1)] = pairkey.get((c, s1, a1), []) + [(s2, a2)]
            pairkey[(c, s2, a2)] = pairkey.get((c, s2, a2), []) + [(s1, a1)]
        inside, overlap = {}, {}
        for q in qs:
            cls = q["class"]
            held = [(cls, e["sentence"], e["answer"]) for e in q["examples"]]
            hit = [k for k in held if k in pairkey and any((cls, o[0], o[1]) in held for o in pairkey[k])]
            if hit:
                inside[q["id"]] = q
            qg = _grams(q["text"])
            gold = kind_of_c6b(q) if cls == "C6b" else q["gold"]
            for e in q["examples"]:
                if _bracket(e["sentence"]) == _bracket(q["text"]) and qg & _grams(e["sentence"]) and example_label(cls, e["answer"]) != gold:
                    overlap[q["id"]] = (q, e)
        if any(q["id"] == "KC5-b001a" for q in qs):
            assert "KC5-b001a" in overlap, "known case: the Gen 2:15 calibration question and its example of a different answer (same verse, other translation) not found"
        by = Counter(c[0] for c in conf)
        L = [f"# Conflicting worked examples: {out.name}", "",
             f"{len(set((c, a, b) for c, a, b, d, e in conf))} distinct conflicting pairs ({dict(by)}); {len(inside)} questions hold such a pair "
             f"({sum(q['set'] == 'cal' for q in inside.values())} calibration, {sum(q['set'] != 'cal' for q in inside.values())} real); "
             f"{len(overlap)} questions overlap an example with a different answer "
             f"({sum(v[0]['set'] == 'cal' for v in overlap.values())} calibration, {sum(v[0]['set'] != 'cal' for v in overlap.values())} real).", "",
             "Real questions affected (own examples conflict): " + (", ".join(f"{k} ({q['batch']})" for k, q in sorted(inside.items()) if q["set"] != "cal") or "none"),
             "", "Real questions whose sentence overlaps an example with a different answer: "
             + (", ".join(f"{k} ({v[0]['batch']})" for k, v in sorted(overlap.items()) if v[0]["set"] != "cal") or "none"),
             "", "Calibration questions affected: " + (", ".join(sorted(set([k for k, q in inside.items() if q["set"] == "cal"] + [k for k, v in overlap.items() if v[0]["set"] == "cal"]))) or "none"),
             "", "## Conflicting pairs", ""]
        for c, s1, a1, s2, a2 in conf:
            L += [f"- {c}: `{s1}` -> {a1.split(',')[0]}", f"  vs `{s2}` -> {a2.split(',')[0]}"]
        text = "\n".join(L)
        (out / "conflicts.md").write_text(text, encoding="utf-8")
        print(f"{out.name}: {len(conf)} conflicting example pairs {dict(by)}; own-examples-conflict {len(inside)} questions "
              f"({sum(q['set'] != 'cal' for q in inside.values())} real); sentence-overlaps-differing-example {len(overlap)} "
              f"({sum(v[0]['set'] != 'cal' for v in overlap.values())} real) -> {out / 'conflicts.md'}")
        print("  real, own examples conflict: " + (", ".join(f"{k}({q['batch']})" for k, q in sorted(inside.items()) if q["set"] != "cal") or "none"))
        print("  real, overlaps differing example: " + (", ".join(f"{k}({v[0]['batch']})" for k, v in sorted(overlap.items()) if v[0]["set"] != "cal") or "none"))


# ------------------------------------------------------------------ selftest: the scorer must refuse a planted wrong gold label
def selftest():
    import tempfile
    ot = dedupe(load_clause_gold(lambda n: is_ot(n)))
    calibrate_detectors(ot)
    print("detectors: known-good found, known-bad not found (C5, C6, C7)")
    tmp = Path(tempfile.mkdtemp(prefix="l2c567-selftest-"))
    (tmp / "answers").mkdir()

    def Q(i, cls, setn, gold, stanza, batch, off=True, **k):
        return dict({"id": i, "class": cls, "set": setn, "gold": gold, "stanza": stanza, "batch": batch, "offered": off,
                     "values": {"A": "purpose", "B": "complement"}, "ref": "x", "head": 1,
                     "text": f"sentence number {i} has its own words alone", "examples": [{"sentence": "nothing in common here at all", "answer": "A"}]}, **k)
    GEN = "and the LORD God took the man and put him into the garden of Eden to [dress] it and to keep it"
    LEAKY = [{"sentence": "and put him into the garden of Eden to [keep] it", "answer": "A, the purpose"}]
    qs = [Q("Ka", "C5", "cal", "purpose", "purpose", "b1", cal_expect="purpose"), Q("Kb", "C5", "cal", "complement", "complement", "b1", cal_expect="complement"),
          Q("t1", "C5", "nt", "purpose", "complement", "b1"),            # Stanza wrong: both readers say purpose -> fixed
          Q("t2", "C5", "nt", "complement", "complement", "b1"),         # Stanza right, readers agree -> agree with Stanza
          Q("t3", "C5", "e2", "purpose", "purpose", "b1")]
    (tmp / "questions.json").write_text(json.dumps(qs), encoding="utf-8")
    good = [{"id": "Ka", "answer": "A"}, {"id": "Kb", "answer": "B"}, {"id": "t1", "answer": "A"}, {"id": "t2", "answer": "B"}, {"id": "t3", "answer": "A"}]
    for r in ("R1", "R2"):
        (tmp / "answers" / f"{r}__b1.json").write_text(json.dumps(good), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        score(tmp, verbose=True)
    s = (tmp / "score.md").read_text(encoding="utf-8")
    assert "| C5 nt (gated) | 2 | 1 | 1 | 0 | 0 | 0 | 1 : 0 |" in s, "selftest: the scorer miscounted a scripted fixed / agree case:\n" + s
    print("scorer: scripted fixed and agree cases counted right")
    # the overlap check: a leaked real item is listed and left out of every table; leaking calibration items do not count
    leak_calibrate()
    print("overlap check: Gen 2:15 shape flagged, 5-word overlap and no overlap not flagged, fails closed")
    qs2 = [dict(q) for q in qs] + [
        Q("KC5-b001a", "C5", "cal", "purpose", "purpose", "C5-b001", cal_expect="purpose", text=GEN, examples=LEAKY),
        Q("KC5-b001b", "C5", "cal", "complement", "complement", "C5-b001", cal_expect="complement"),
        Q("t4", "C5", "nt", "purpose", "complement", "C5-b001", text=GEN, examples=LEAKY),     # leaked real item: out of the tables
        Q("t5", "C5", "nt", "purpose", "complement", "C5-b001")]
    (tmp / "questions.json").write_text(json.dumps(qs2), encoding="utf-8")
    for r in ("R1", "R2"):
        (tmp / "answers" / f"{r}__b1.json").write_text(json.dumps(good), encoding="utf-8")
        (tmp / "answers" / f"{r}__C5-b001.json").write_text(json.dumps([
            {"id": "KC5-b001a", "answer": "B"},                     # misses the LEAKING calibration item: must not drop the call
            {"id": "KC5-b001b", "answer": "B"}, {"id": "t4", "answer": "A"}, {"id": "t5", "answer": "A"}]), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        score(tmp, verbose=True)
    s2 = (tmp / "score.md").read_text(encoding="utf-8")
    assert "t4 (batch C5-b001)" in s2 and "1 real item(s) leaked" in s2, "selftest: the leaked real item was not listed:\n" + s2
    assert "| C5 nt (gated) | 3 | 1 | 2 | 0 | 0 | 0 | 2 : 0 |" in s2, "selftest: the leaked item entered a gate table or t5 was lost:\n" + s2
    assert "non-leaking items 3 of 3; all items 3 of 4" in s2, "selftest: calibration figures wrong:\n" + s2
    print("scorer: a leaked real item is listed and excluded; calibration is read on non-leaking items only")
    # --exclude: an excluded item is in no table, the total drops by exactly the number excluded, an unknown id refuses
    with contextlib.redirect_stdout(io.StringIO()):
        score(tmp, verbose=True, save="score-x.md")
        score(tmp, verbose=True, exclude=["t5"], save="score-y.md")
    sx, sy = (tmp / "score-x.md").read_text(encoding="utf-8"), (tmp / "score-y.md").read_text(encoding="utf-8")
    assert "| C5 nt (gated) | 3 | 1 | 2 | 0 | 0 | 0 | 2 : 0 |" in sx and "| C5 nt (gated) | 2 | 1 | 1 | 0 | 0 | 0 | 1 : 0 |" in sy, "selftest: --exclude did not drop the total by exactly one:\n" + sy
    assert "Example-conflicted, excluded" in sy and "t5 (C5-b001)" in sy and "Example-conflicted" not in sx, "selftest: the excluded item is not listed"
    for bad_id in ("nope", "Ka"):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                score(tmp, verbose=True, exclude=[bad_id], save="score-z.md")
        except CalibrationError:
            pass
        else:
            raise AssertionError(f"selftest FAILED: --exclude {bad_id} (not a real item) did not refuse")
    qs4 = [dict(q) for q in qs2]
    for q in qs4:
        if q["id"] == "KC5-b001b":
            q["cal_expect"], q["gold"] = "W", "W"
            q["values"] = {"A": "purpose", "B": "complement", "C": "W"}
    qs4.append(Q("KC5-b001c", "C5", "cal", "purpose", "purpose", "C5-b001", cal_expect="purpose"))
    (tmp / "questions.json").write_text(json.dumps(qs4), encoding="utf-8")
    for r in ("R1", "R2"):
        (tmp / "answers" / f"{r}__C5-b001.json").write_text(json.dumps([
            {"id": "KC5-b001a", "answer": "B"}, {"id": "KC5-b001b", "answer": "A"}, {"id": "KC5-b001c", "answer": "A"}, {"id": "t4", "answer": "A"}, {"id": "t5", "answer": "A"}]), encoding="utf-8")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            score(tmp, verbose=True, save="score-w.md")
        refused = False
    except CalibrationError:
        refused = True
    with contextlib.redirect_stdout(io.StringIO()):
        score(tmp, verbose=True, save="score-w.md", cal_ignore=["W"])
    sw = (tmp / "score-w.md").read_text(encoding="utf-8")
    assert "IGNORED for the drop rule" in sw and "hit 0 of 1" in sw, "selftest: an ignored calibration kind is not labelled:\n" + sw
    for r in ("R1", "R2"):
        (tmp / "answers" / f"{r}__C5-b001.json").unlink(missing_ok=True)
    (tmp / "questions.json").write_text(json.dumps(qs), encoding="utf-8")
    print("--cal-ignore: an ignored calibration kind is labelled with the readers' hit rate on it (default behaviour refused: %s)" % refused)
    print("--exclude: an excluded item leaves every table, the total drops by exactly one, an unknown or calibration id refuses")
    # the known case must be flagged: remove its overlap and the scorer must refuse
    qs3 = [dict(q, examples=[{"sentence": "nothing in common here at all", "answer": "A"}]) if q["id"] == "KC5-b001a" else q for q in qs2]
    (tmp / "questions.json").write_text(json.dumps(qs3), encoding="utf-8")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            score(tmp, verbose=True)
    except CalibrationError as e:
        print("the known case KC5-b001a not flagged -> score() refused")
    else:
        raise AssertionError("selftest FAILED: score() ran although the known leak case was not flagged")
    for r in ("R1", "R2"):
        (tmp / "answers" / f"{r}__C5-b001.json").unlink(missing_ok=True)
    (tmp / "questions.json").write_text(json.dumps([q for q in qs]), encoding="utf-8")
    # planted wrong gold label on a calibration item: the scorer must refuse
    bad = json.loads((tmp / "questions.json").read_text(encoding="utf-8"))
    bad[0]["gold"] = "complement"
    (tmp / "questions.json").write_text(json.dumps(bad), encoding="utf-8")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            score(tmp, verbose=True)
    except CalibrationError as e:
        print("planted wrong calibration gold label -> score() refused:", e)
    else:
        raise AssertionError("selftest FAILED: a planted wrong gold label on a calibration item did not stop score()")
    # a reader who misses calibration in every call: refuse
    bad[0]["gold"] = "purpose"
    (tmp / "questions.json").write_text(json.dumps(bad), encoding="utf-8")
    flip = [dict(a, answer={"A": "B", "B": "A"}.get(a["answer"], a["answer"])) if a["id"] in ("Ka", "Kb") else a for a in good]
    (tmp / "answers" / "R2__b1.json").write_text(json.dumps(flip), encoding="utf-8")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            score(tmp, verbose=True)
    except CalibrationError as e:
        print("a reader who misses every calibration item -> score() refused:", e)
    else:
        raise AssertionError("selftest FAILED: a reader missing all calibration did not stop score()")
    # checkpoint: a finished chunk is skipped on a rerun, a chunk file appears whole, and a partial set is refused
    calls = []
    cp = tmp / "chunk.json"
    assert run_chunk(cp, lambda: calls.append(1) or {"a": 1}) and not run_chunk(cp, lambda: calls.append(1) or {"a": 2})
    assert len(calls) == 1 and json.loads(cp.read_text(encoding="utf-8")) == {"a": 1} and not cp.with_suffix(".tmp").exists(), "selftest: checkpoint resume failed"
    print("checkpoint: a finished chunk is not redone")
    gs_t = [{"file": "f", "units": [{"sid": f"s{i}"}], "tokens": [{"id": 1}], "_f": "f"} for i in range(3)]
    try:
        load_views(tmp / "nothere", gs_t)
    except SystemExit as e:
        print("a partial set of chunks is refused:", e)
    else:
        raise AssertionError("selftest FAILED: load_views accepted missing chunks")
    dedupe_calibrate()
    print("example pool: the Gen 2:15 AV / Tyndale pair reduced to the AV copy; twin-less, other-chapter, other-word, same-translation, other-class and calibration-unrelated examples kept")
    try:
        leak_gate([dict(_PLANT_LEAK)], "selftest")
    except BuildError:
        print("leak gate: a planted calibration leak FAILS the build")
    else:
        raise AssertionError("selftest FAILED: the leak gate passed a planted leak")
    print(leak_gate([dict(q, id=f"ok{i}") for i, q in enumerate([_PLANT_CONFLICT])], "selftest clean item"))
    conflicts_calibrate()
    print("conflicting examples: the Gen 2:15 pair found, identical sentence with identical answer not flagged")
    print("selftest passed")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    else:
        out = Path(sys.argv[2].split(',')[0])
        if cmd == "prepare":
            cl = sys.argv[sys.argv.index("--classes") + 1].split(",") if "--classes" in sys.argv else ["C5", "C6", "C7"]
            tg = sys.argv[sys.argv.index("--tags") + 1] if "--tags" in sys.argv else "stanza"
            vd = Path(sys.argv[sys.argv.index("--views") + 1]) if "--views" in sys.argv else None
            prepare(out, cl, "--dry" in sys.argv, parse_live=tg != "gold", tags=tg, views_dir=vd)
        elif cmd == "shard":
            run_shard(out, int(sys.argv[sys.argv.index("--shard") + 1]), int(sys.argv[sys.argv.index("--of") + 1]))
        elif cmd == "launch":
            launch(out)
        elif cmd == "conflicts":             # read-only: out = one or more run folders, comma-separated
            conflicts_report([Path(x) for x in sys.argv[2].split(",")])
        elif cmd == "leaks":                 # read-only: the overlap check on a prepared run, no answers needed
            leaks_report(out)
        elif cmd == "score":
            score(out, exclude=[x for x in sys.argv[sys.argv.index("--exclude") + 1].split(",") if x] if "--exclude" in sys.argv else (),
                  save=sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv else "score.md",
                  cal_ignore=[x for x in sys.argv[sys.argv.index("--cal-ignore") + 1].split(",") if x] if "--cal-ignore" in sys.argv else ())
