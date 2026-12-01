"""Register v2 (atu-nlp-wiki, 2026-12-01) - shared by the matrix (boundary_matrix.py) and the
rules (bofm_generate.parse_book stamps each token with its verse's register; bofm_decisions
reads it for a53 class 2). Pure: takes the verse texts and the parse, imports nothing of
the pipeline.

Demetrius §§19, 21 (historical / conversational / rhetorical periods): the unit is the
SPEECH SPAN (one speaker's continuous discourse) or a stretch of narration, never a verse.
HEIGHTENED: a speech span of >= MIN_SENT sentences with >= MIN_FEAT of: (i) a plural
vocative of the audience; (ii) a run of >= 2 imperatives / hortatives; (iii) a repeated
subordinator stack; (iv) line-initial repetition across >= 2 members. A bare ye/thou is
not a feature. CONVERSATIONAL: a shorter speech, or one addressed to a single hearer.
NARRATIVE: narration. Anything else: DOUBT (review).
"""
import re
from collections import Counter

FRAME = re.compile(r"\b(saying|said|saith|spake|cried|answered|say)\b[^.?!]{0,60}?:", re.I)
NARR_OPEN = re.compile(r"^\s*(and |but |now )*(it came to pass|now it came to pass)", re.I)
PL_VOC = re.compile(r"\b(my (beloved |dearly beloved )?(brethren|people|sons|children|friends)|o ye\b|ye people|ye children)", re.I)
MIN_SENT, MIN_FEAT = 3, 2


def _al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def sentences(text):
    return max(1, len(re.findall(r"[.?!](\s|$)", text)))


def imperatives(sents):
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


def stack(sents):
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


def spans(v0, parsed):
    """{(c, v): (register, features)} for every verse of one book."""
    keys = sorted(v0)
    kind = {}
    open_speech = False
    for k in keys:
        text = v0[k]
        if NARR_OPEN.search(text) and not FRAME.search(text):
            open_speech = False
        if FRAME.search(text):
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
            if PL_VOC.search(text):
                feats.append("plural-vocative")
            if imperatives(sents) >= 2:
                feats.append("imperative-run")
            if stack(sents):
                feats.append("subordinator-stack")
            starts = Counter()
            for k in span:
                for sent in parsed.get(k, []):
                    w = next(((t.form or "").lower() for t in sent if _al(t.form or "") and (t.form or "").lower() not in ("and", "but", "or")), "")
                    starts[w] += 1
            if any(n >= 2 for w, n in starts.items() if w in ("that", "yea", "for", "behold", "wo", "o", "blessed", "if", "and")):
                feats.append("line-initial-repetition")
            single = not PL_VOC.search(text) and bool({w.lower().strip(".,;:!?") for w in text.split()} & {"thou", "thee", "thy"})
            nsent = sentences(text)
            if nsent >= MIN_SENT and len(feats) >= MIN_FEAT:
                reg = "HEIGHTENED"
            elif nsent < MIN_SENT or single:
                reg = "CONVERSATIONAL"
            else:
                reg = "DOUBT"
            for k in span:
                out[k] = (reg, feats)
        i = j + 1
    return out


def stamp(v0, parsed):
    """Set tok.register on every token of the parse (its verse's register)."""
    for k, (reg, _f) in spans(v0, parsed).items():
        for s in parsed.get(k, []):
            for t in s:
                t.register = reg
