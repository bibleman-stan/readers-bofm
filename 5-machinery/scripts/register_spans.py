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


END = re.compile(r"\b(thus ended|thus endeth|made an end of (speaking|saying|these sayings|his sayings)|"
                 r"had (said|spoken|made an end of)( all)? these (words|things|sayings)|"
                 r"had (finished|ended) (these|his) (words|sayings))\b", re.I)
PERSON12 = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves", "ye", "you",
            "your", "yours", "yourselves", "thou", "thee", "thy", "thine", "thyself"}
PERSON2 = {"ye", "you", "your", "yours", "yourselves", "thou", "thee", "thy", "thine", "thyself"}
SPEECH_VERBS = {"say", "speak", "cry", "answer", "saith", "spake", "command", "proclaim", "declare", "write"}


def _speakers(sents):
    """The speaker(s) a quotative frame names: the subject of its speech verb (or of the verb a
    "saying" hangs on), as lemmas of nouns and names - a pronoun names no one."""
    last = None
    for s in sents:
        by = {int(t.id): t for t in s}
        for t in s:
            if (t.lemma or "").lower() not in SPEECH_VERBS and (t.form or "").lower() not in ("saying", "said", "saith", "spake"):
                continue
            v = t
            if (t.form or "").lower() == "saying" and t.head and int(t.head) in by:
                v = by[int(t.head)]
            last = (s, v)        # the LAST speech verb's speaker is the one whose words follow
    if last is None:
        return set()
    s, v = last
    return {(x.lemma or x.form or "").lower() for x in s
            if x.head == v.id and (x.deprel or "").startswith("nsubj") and x.upos in ("NOUN", "PROPN")}


def _narrator_names(sents, speakers):
    """The narrator names a speaker in the third person as the subject of a narrative-past verb
    ("And when the Lord had said these words, he showed …", Ether 3:25)."""
    if not speakers:
        return False
    # the narrator's voice has no first or second person of its own; a verse that has them is the
    # speaker's ("I would cite your minds forward to the time the Lord God gave these commandments",
    # Alma 13:1 - a speaker naming a quoted speaker; Niccacci §74: in narrative discourse "verbal
    # forms in the first and second person predominate")
    if any((t.form or "").lower() in PERSON12 for s in sents for t in s):
        return False
    for s in sents:
        by = {int(t.id): t for t in s}
        for x in s:
            if (x.deprel or "").startswith("nsubj") and (x.lemma or x.form or "").lower() in speakers \
                    and x.head and int(x.head) in by:
                v = by[int(x.head)]
                ks = [c for c in s if c.head == v.id]
                f, lem = (v.form or "").lower(), (v.lemma or "").lower()
                if any((c.deprel or "").startswith("aux") and (c.form or "").lower() in ("did", "had") for c in ks) or (
                        v.upos == "VERB" and not any((c.deprel or "").startswith("aux") for c in ks)
                        and not (f == lem or f.endswith(("eth", "est", "ing")) or (f.endswith("s") and f[:-1] == lem))):
                    return True
    return False


def spans(v0, parsed):
    """{(c, v): (register, features)} for every verse of one book.

    The speech span is fixed by its EDGES (atu-nlp-wiki 54abd42, fn m68; Niccacci 1990 §§28, 74):
    it opens at a quotative frame and closes when the narrator's voice returns - a new speaker's
    frame, an end-of-speech formula ("And thus ended the words of …"), or the narrator naming the
    speaker in the third person as subject of a narrative verb. A third-person past verse inside
    the span is still speech (a speaker recounting: Alma 13:17); "it came to pass" alone does not
    close a span (it occurs inside reported narrative too)."""
    keys = sorted(v0)
    kind = {}
    open_speech, speakers = False, set()
    for k in keys:
        text, sents = v0[k], parsed.get(k, [])
        if FRAME.search(text):
            kind[k] = "S"
            if not open_speech:
                # only a frame that opens a speech FROM NARRATION names the speaker the span
                # closes on; a frame inside an open speech is a quotation or a turn of dialogue
                # ("the Spirit of the Lord doth say unto me: …", Alma 39:12 - inside Alma's)
                speakers = _speakers(sents)
            open_speech = True
        elif open_speech and END.search(text):
            # an end-of-speech formula closes the span. In the verse's first sentence it opens
            # narration ("And it came to pass that when Alma had said these words, the people
            # were wroth", Alma 9:31) - the verse is narration. Later in the verse it follows the
            # speech's last words ("O God, … And when the king had said these words, he was
            # struck", Alma 22:18) - the verse is still speech, and the span closes after it.
            first = re.split(r"[.?!:;](\s|$)", text, maxsplit=1)[0]
            kind[k] = "N" if END.search(first) else "S"
            open_speech, speakers = False, set()
        elif open_speech and (_narrator_names(sents, speakers) or (
                NARR_OPEN.search(text) and not any((t.form or "").lower() in PERSON2 for s in sents for t in s))):
            # "it came to pass" closes the span unless the verse addresses someone (ye / thou):
            # a speaker recounting to an audience keeps the speech open (Niccacci §28: the
            # narrative macro-sign occurs in reported narrative too); the narrators' own "I"
            # (Nephi, Mormon, Moroni) does not keep it open. Measured 2026-12-01: without this
            # edge 1,210 narrated verses were graded as speech (3 Ne 11:1, 20:3).
            kind[k] = "N"
            open_speech, speakers = False, set()
        elif open_speech:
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


# m23 calibration: verses whose register the speech-span edges must get right (atu-nlp-wiki
# c21e823 / 54abd42 fn m68). `load(book)` -> (v0, parsed); kept pure by taking the loader.
CAL = [("ether", (3, 25), "NARRATIVE"),      # "when the Lord had said these words, he showed …"
       ("ether", (3, 26), "NARRATIVE"),      # "For he had said unto him …" - the wiki's own example
       ("alma", (9, 31), "NARRATIVE"),       # "when I, Alma, had spoken these words, … the people were wroth"
       ("alma", (13, 17), "HEIGHTENED"),     # a speaker recounting in the third-person past (Niccacci §74)
       ("1nephi", (13, 27), "HEIGHTENED"),   # the angel's prophecy in the perfect
       ("mosiah", (15, 27), "HEIGHTENED"),   # Abinadi
       ("3nephi", (11, 1), "NARRATIVE")]     # "And now it came to pass that there were a great multitude …"


def calibrate(load):
    cache = {}
    for book, k, want in CAL:
        if book not in cache:
            v0, parsed = load(book)
            cache[book] = spans(v0, parsed)
        got = cache[book][k][0]
        assert got == want, f"calibration: {book} {k[0]}:{k[1]} graded {got}, expected {want}"
    return True
