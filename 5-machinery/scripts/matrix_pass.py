"""The boundary matrix's break decision, applied (readers-bofm a56 + atu-nlp-wiki w36 (b)).

ON since 2026-12-02 (Stan, a56: "a56 on"), after the audits framework §2 step 3 requires
(two-lens, self-consistency, grounding; three blind rounds) and Stan's sheet of 15 verses.
BOFM_MATRIX=0 switches it off.

What it does, and only this:
  At a site the rules JOINED although the site is licensed (layer 5a of boundary_matrix: the
  clause opened there has its own subject or opens with a marker, and its own content), the
  matrix score D3 + D4*w + D5 decides. The break is taken when the score reaches the threshold:
    2  - the matrix as drafted (a56);
    1  - inside a line longer than CEILING words (w36 (b), Stan 2026-12-01: length is an
         activating cue, never a decider - it lowers the bar at a licensed site; it never
         licenses a site and never places a break by itself).
  Never at: a site outside the matrix (unlicensed, bare); an EMBEDDED clause (complement or
  restrictive relative - binds by law); a site the matrix routes to review (DOUBT register with
  only a parallel cue); a cut that fails the guard (framework §2.1) as this pass can see it:
    - guard_cuts.cut_at finds a word cut from its own clause's head, or
    - any word on one side depends on a word on the other by a relation that is not a clause
      link (an obl / advmod / obj … hung across the cut: "in the thirteenth year … / when my
      people were watering …, a host came", Mosiah 9:14), or
    - a side has no verb of its own (a stranded "And" / "that" / "yea,"; a verbless frame).

BOFM_MATRIX_SELFCUE=0 (variant B) does not count the cause/purpose cue (D3 c) at a clause that
the cue itself makes a reason or purpose clause - the class the a21-a23 join-defaults name -
so the join-default's own defining word is not evidence against it. Default 0 (variant B): the grounding audit of 2026-12-01 found the self-cue the largest class of ungrounded breaks (26 of 100 sampled); BOFM_MATRIX_SELFCUE=1 restores the draft.
Since w107 D3 (c) (a), boundary_matrix's D3 no longer carries (c) at all (it is kept apart as
D3c), so variant B is the grade itself and SELFCUE=1 adds (c) back.

CEILING is the corpus's calibrated line-length ceiling: the 95th percentile of the witness's
sense-lines (length_scrutiny.py computes it from local Skousen data; only the number is kept).

Pins (overrides.json) are not touched: the matrix decides only where the rules decide.
"""
import os
import re

# ON since 2026-12-02 (Stan, a56: "a56 on"); BOFM_MATRIX=0 switches it off
ON = os.environ.get("BOFM_MATRIX", "1") not in ("", "0")
CEILING = 14            # length_scrutiny.py, 2026-12-01: p95 of the witness's sense-lines
THRESHOLD = 2           # boundary_matrix.decide (5a)
THRESHOLD_LONG = 1      # w36 (b)
W36 = os.environ.get("BOFM_MATRIX_W36", "1") not in ("", "0")
SELFCUE = os.environ.get("BOFM_MATRIX_SELFCUE", "0") not in ("", "0")

# relations that may cross a break: links between clauses that each stand. NOT cc / mark (a
# connective stays with its own clause: "it shall come to pass that / when …", 2 Ne 20:12), NOT
# acl (a relative or content clause stays with its noun: "the promise / that these things should
# come", Ether 12:22; participial asides are m45's, held), NOT ccomp / csubj (a complement binds).
CROSS_OK = {"conj", "parataxis", "advcl", "punct", "discourse", "vocative", "dislocated", "list", "root"}


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _split_at(line, rel):
    """Split `line` at alnum offset `rel` (from the line's start) on a word boundary, or None."""
    words, acc = line.split(" "), 0
    for i, w in enumerate(words[:-1]):
        acc += len(al(w))
        if acc == rel and al(" ".join(words[i + 1:])):
            return " ".join(words[:i + 1]), " ".join(words[i + 1:])
        if acc > rel:
            return None
    return None


SPEECH = {"say", "speak", "tell", "know", "testify", "declare", "write", "think", "suppose", "believe",
          "perceive", "cry", "command", "swear", "answer", "ask", "show", "see", "behold", "hear"}


def _kids(x, by):
    return [c for c in by.values() if c.head and int(c.head) == int(x.id)]


def _finite(x, by):
    """x heads a finite predication: a verb that is not an -ing participle without an auxiliary,
    not an infinitive, not "behold" (an interjection however tagged), or a copular predicate
    ("this is wherein …") whose copula is finite."""
    ks = _kids(x, by)
    if any((c.deprel or "") == "cop" for c in ks):
        return not any((c.form or "").lower() in ("being", "be", "to") for c in ks if (c.deprel or "") in ("cop", "mark"))
    if x.upos not in ("VERB", "AUX") or (x.lemma or "").lower() == "behold":
        return False
    if any((c.deprel or "") == "mark" and (c.form or "").lower() == "to" for c in ks):
        return False
    aux = [c for c in ks if (c.deprel or "").startswith("aux")]
    f = (x.form or "").lower()
    if f in ("being", "having"):
        return False
    if f.endswith("ing") and not any((c.form or "").lower() not in ("being", "having") for c in aux):
        return False
    if aux and all((c.form or "").lower() in ("being", "having", "to") for c in aux):
        return False
    return True


def _whole(sentences, offsets, a, pos, b):
    """Both sides of a cut at pos inside the line [a, b) keep their words with their heads,
    and each has a finite predication of its own (guard audit 2026-12-01: "and behold," alone,
    "because of their yielding …", "even as it were …" are not lines)."""
    left = right = False
    for s in sentences:
        by = {int(x.id): x for x in s}
        for x in s:
            if not al(x.form or ""):
                continue
            o = offsets[id(x)]
            if not (a <= o < b):
                continue
            if _finite(x, by):
                if o < pos:
                    left = True
                else:
                    right = True
            h = by.get(int(x.head)) if x.head else None
            if h is None or not al(h.form or ""):
                continue
            if (o < pos) == (offsets[id(h)] < pos):
                continue
            rel = (x.deprel or "").split(":")[0]
            # forward-frame bind (canon "Forward-frame bind", Category A): a subordinate clause
            # placed before its main clause is never cut from it here (a27's if-clause split is
            # the rules' to make, not the matrix's)
            if rel == "advcl" and o < pos and offsets[id(h)] >= pos:
                return False
            if rel not in CROSS_OK:
                return False
            if rel in ("punct", "root"):
                continue
            hl = (h.lemma or "").lower()
            # a clause hung on a subordinator piece: "insomuch / that …", "forasmuch / as …"
            if h.upos in ("ADV", "SCONJ", "ADP") and rel in ("advcl", "conj", "parataxis"):
                return False
            # "it came to pass (in that year) / that …": the frame's clause stays with it until its own line
            if hl == "pass" or (hl == "come" and any((c.lemma or "").lower() == "pass" for c in _kids(h, by))):
                return False
            # what a speech or knowing verb says is its complement, whatever the label (a parse that
            # read "I say unto you, there never were …" as parataxis because of the comma - framework §2.1)
            if hl in SPEECH and rel in ("parataxis", "advcl") and offsets[id(x)] > offsets[id(h)] \
                    and not any((c.deprel or "") == "mark" and (c.form or "").lower() in
                                ("for", "because", "when", "if", "until", "lest", "while", "after", "before")
                                for c in _kids(x, by)):
                return False
            # m37 (c): a series under one shared auxiliary stays whole when a member is bare
            if rel == "conj" and h.upos in ("VERB", "AUX") and any((c.deprel or "").startswith("aux") for c in _kids(h, by)) \
                    and not any((c.deprel or "").split(":")[0] in ("nsubj", "aux", "cop") or
                                (c.deprel or "").startswith("aux") for c in _kids(x, by)):
                return False
    return left and right and _left_end_ok(sentences, offsets, a, pos)


DANGLING = {"that", "and", "but", "or", "nor", "for", "yea", "behold", "lest", "because"}
SAY = {"say", "speak", "tell", "cry", "preach", "declare", "testify", "write", "command", "swear", "prophesy"}


def _left_end_ok(sentences, offsets, a, pos):
    """The first line does not end on a word that opens or awaits what follows (guard audit
    round 2, 2026-12-01): a connective or "that" left dangling ("Now I say unto you, that /
    because …", Mosiah 29:16), "behold" ("…visitation - behold, / when the Lord shall come",
    Mormon 9:2), or a speech verb whose content is on the next line ("to cry, / My father …",
    2 Ne 18:4; "I say unto you, / …")."""
    for s in sentences:
        by = {int(x.id): x for x in s}
        left = [x for x in s if al(x.form or "") and a <= offsets[id(x)] < pos]
        if not left or not any(offsets[id(x)] >= pos for x in s if al(x.form or "")):
            continue
        last = left[-1]
        rel = (last.deprel or "").split(":")[0]
        if rel in ("mark", "cc", "discourse") or (last.lemma or "").lower() == "behold" \
                or (last.form or "").lower() in DANGLING:
            return False        # (by the word as well as the tag: Mosiah 29:16's "that" is parsed a pronoun)
        v = last
        if rel in ("obl", "iobj", "obj") and last.upos == "PRON":
            v = by.get(int(last.head)) if last.head else None
        if v is not None and v.upos == "VERB" and (v.lemma or "").lower() in SAY \
                and not any((c.deprel or "").split(":")[0] in ("obj", "ccomp", "xcomp") and offsets[id(c)] < pos
                            for c in _kids(v, by)):
            return False
    return True


def _in_subject(sentences, pos, offsets):
    """The clause opened at pos sits inside a subject whose verb comes after it (m40; 2 Ne 26:8
    "the righteous that hearken …, / but look forward … - behold, they are they")."""
    import boundary_matrix as bm
    t, by = bm.clause_at(sentences, pos, offsets)
    seen = set()
    while t is not None and t.head and int(t.id) not in seen:
        seen.add(int(t.id))
        h = by.get(int(t.head))
        if h is None:
            return False
        if (t.deprel or "").split(":")[0] in ("nsubj", "csubj", "dislocated") and offsets[id(h)] >= pos:
            return True
        t = h
    return False


LIMIT = {"until", "till", "before", "except", "unless", "save"}
NEG = {"not", "never", "no", "nor", "none"}


def _negated_limit(sentences, pos, offsets):
    """An until / before / except clause inside a negation on the line before ("they did not
    head them / until …"): read alone, the first line says the opposite of the sentence. Held -
    in doubt (guard audit 2026-12-01; framework §2.1 defers the related negation case, m36)."""
    toks = [x for s in sentences for x in s]
    i = next((k for k, x in enumerate(toks) if al(x.form or "") and offsets[id(x)] == pos), None)
    if i is None or (toks[i].form or "").lower() not in LIMIT:
        return False
    for j in range(i - 1, -1, -1):
        f = (toks[j].form or "").lower()
        if f in (".", ";", ":", "?", "!"):
            return False        # the negation must be in the same sentence part
        if f in NEG:
            return True
    return False


REL_ADV = {"when", "where", "wherein", "whither", "whence"}


def _relative_adverb(sentences, pos, offsets):
    """when / where right after a noun is a relative adverb on that noun ("a day / when there
    shall be great pollutions", Mormon 8:31) - a relative clause, which binds to its head
    (framework §2.1), however the parse labels it."""
    import boundary_matrix as bm
    toks = [x for s in sentences for x in s if al(x.form or "")]
    i = next((k for k, x in enumerate(toks) if offsets[id(x)] == pos), None)
    if i is None or i == 0 or (toks[i].form or "").lower() not in REL_ADV:
        return False
    if toks[i - 1].upos in ("NOUN", "PROPN"):
        return True
    # extraposed: a time or place noun shortly before, in the same sentence part ("the time
    # cometh, / when the fulness of my gospel shall be preached", 3 Ne 20:30)
    for j in range(i - 1, max(-1, i - 7), -1):
        if (toks[j].form or "").endswith((".", ";", ":")):
            break
        if (toks[j].lemma or toks[j].form or "").lower() in bm.TIME_NOUNS | bm.PLACE_NOUNS and toks[j].upos == "NOUN":
            return True
    return False


REASON_OPEN = {"because", "for", "lest", "that", "insomuch", "wherefore", "therefore", "thereby"}


def _opens_with_reason(sentences, pos, offsets):
    """The clause after the cut OPENS with its reason / purpose word (after and / but / or /
    yea), so the a21-a23 join-default really holds there - not a "for" deep inside a stretch the
    parse hangs on one head (Ether 13:11). Held in doubt: "for that" (EModE "because", or "look
    for" + its object - Mosiah 8:13 "lest he should look / for that he ought not"), and a reason
    inside a question ("have miracles ceased / because Christ hath ascended …?", Moroni 7:27 -
    the reason is what is asked; framework §2.1 m36 leaves it open)."""
    toks = [x for s in sentences for x in s]
    i = next((k for k, x in enumerate(toks) if al(x.form or "") and offsets[id(x)] == pos), None)
    if i is None:
        return False
    j = i
    while j < len(toks) and ((toks[j].form or "").lower() in ("and", "but", "or", "yea") or not al(toks[j].form or "")):
        j += 1
    if j >= len(toks) or (toks[j].form or "").lower() not in REASON_OPEN:
        return False
    nxt = next((x for x in toks[j + 1:] if al(x.form or "")), None)
    if (toks[j].form or "").lower() == "for" and nxt is not None and (nxt.form or "").lower() == "that":
        return False
    for x in toks[j:]:
        f = x.form or ""
        if f in (".", ";", ":", "!"):
            break
        if f == "?":
            return False
    return True


PERSON12 = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves", "ye", "you",
            "your", "yours", "yourselves", "thou", "thee", "thy", "thine", "thyself"}


def _narrated(sentences):
    """The verse reads as narration: no first- or second-person word, and a main clause in the
    narrative past (did / had / could / would / was + verb, or a past form). Used only as a veto."""
    toks = [t for s in sentences for t in s]
    if not toks or any((t.form or "").lower() in PERSON12 for t in toks):
        return False
    for s in sentences:
        for t in s:
            if (t.deprel or "") != "root" or t.upos not in ("VERB", "AUX"):
                continue
            ks = [x for x in s if x.head == t.id]
            if any((x.deprel or "").startswith("aux") and (x.form or "").lower() in
                   ("did", "had", "could", "would", "might", "was", "were") for x in ks):
                return True
            f, lem = (t.form or "").lower(), (t.lemma or "").lower()
            if not any((x.deprel or "").startswith("aux") for x in ks) and not (
                    f == lem or f.endswith(("eth", "est", "ing")) or (f.endswith("s") and f[:-1] == lem)):
                return True
    return False


FEAR = {"fear", "afraid", "fearful"}


def _content_or_relative_inside(sentences, pos, offsets):
    """The clause opened at pos is the content of a fear word ("began to fear exceedingly, /
    lest there should some evil come upon her", Alma 22:21 - lest = that) or modifies a verb
    inside a relative clause ("they that have died / before Christ came", Mosiah 15:24): it
    binds where it stands."""
    import boundary_matrix as bm
    t, by = bm.clause_at(sentences, pos, offsets)
    if t is None or not t.head:
        return False
    h = by.get(int(t.head))
    if h is None:
        return False
    if "relcl" in (h.deprel or ""):
        return True
    marks = {(c.form or "").lower() for c in _kids(t, by) if (c.deprel or "") == "mark"}
    if "lest" in marks:
        before = [x for x in by.values() if offsets[id(x)] < pos and al(x.form or "")]
        if any((x.lemma or x.form or "").lower() in FEAR for x in before[-8:]):
            return True
    return False


def _self_cue(t, by, pos, offsets):
    """D3 (c) fired because the clause opens with its own reason/purpose word (boundary_matrix.grade)."""
    import boundary_matrix as bm
    ks = bm.kids(t, by)
    ow = {(x.form or "").lower() for x in ks if offsets[id(x)] >= pos and int(x.id) <= int(t.id)
          and (x.deprel or "").split(":")[0] in ("mark", "advmod", "cc")}
    aux = {(x.form or "").lower() for x in ks if (x.deprel or "").startswith("aux")}
    return bool(ow & bm.CAUSE) or ("that" in ow and bool(aux & {"may", "might", "mayest", "mightest"}))


def sites_to_break(lines, verse_text, sentences, book, cv):
    """[(pos, score, threshold, line_words)] - the 5a sites the matrix would break."""
    import boundary_matrix as bm   # late: boundary_matrix imports bofm_generate
    import guard_cuts as gc
    if not sentences or len(lines) == 0:
        return []
    sites, _reg, _f = bm.analyse(verse_text, sentences, lines, book, cv)
    _c, _rb, offsets, _t = bm.verse_sites(verse_text, sentences, lines)
    spans, pos = [], 0
    for ln in lines:
        spans.append((pos, pos + len(al(ln)), len(ln.split()))); pos += len(al(ln))
    out = []
    for s in sites:
        if s["layer"] != "5a" or s["rules"] or s["review"] or s["cat"] == "EMBEDDED":
            continue
        D = s["D"]
        score = D["D3"] + D["D4"] * s["w"] + D["D5"]
        t0, by0 = bm.clause_at(sentences, s["pos"], offsets)
        ratified = t0 is not None and _self_cue(t0, by0, s["pos"], offsets) \
            and _opens_with_reason(sentences, s["pos"], offsets)                # a21-a23: reason / purpose
        if not ratified:
            # framework §2 step 3 (and the wiki's matrix): join-default scoring applies only where a
            # RATIFIED join-default holds. Any other join the rules make is owed a break by default
            # (tail signs aside) - that is decision a58's class, not this pass's (grounding audit
            # round 2, 2026-12-01: 18 trailing time clauses and 6 contrastive "while" scored here)
            continue
        if SELFCUE:
            # the draft (variant A) counted the self-cue; D3 no longer carries (c) (w107 D3 (c) (a)),
            # so the draft adds it back. Variant B, the default, is now the grade itself.
            score += min(3, D["D3"] + D.get("D3c", 0)) - D["D3"]
        if D["D4"] and s["w"] and _narrated(sentences):
            # wiki c21e823: "Narration is never part of [a speech span] … ('For he had said unto
            # him …', Ether 3:26, is narration)". Register v2 cannot yet tell a narrated verse
            # inside an open speech span (a verse-level test was ~50% precise and is not used
            # for grading); here it only VETOES the heightened weight, which can only keep a join.
            score -= D["D4"] * s["w"]
        line = next(((a, b, n) for a, b, n in spans if a < s["pos"] < b), None)
        if line is None:
            continue
        a, b, nw = line
        # w36 (b), framework §2 as amended (atu-method 4af2c0d): the lowered threshold applies only
        # where a RATIFIED join-default holds - here the reason/purpose join-defaults a21-a23
        thr = THRESHOLD_LONG if (W36 and nw > CEILING and ratified) else THRESHOLD
        if score < thr:
            continue
        if gc.cut_at(sentences, s["pos"]) is not None or _in_subject(sentences, s["pos"], offsets) \
                or _relative_adverb(sentences, s["pos"], offsets) or _negated_limit(sentences, s["pos"], offsets) \
                or _content_or_relative_inside(sentences, s["pos"], offsets):
            continue
        t, by = bm.clause_at(sentences, s["pos"], offsets)
        if t is None or not _finite(t, by):
            continue            # the clause opened here has no finite predication of its own
        sub = bm.subtree_ids(t, by)
        if any(int(x.id) not in sub for x in by.values()
               if al(x.form or "") and s["pos"] <= offsets[id(x)] <= offsets[id(t)]):
            continue            # the clause does not run unbroken from the cut to its head (a stray
                                # "and" hung on a later clause, 3 Ne 19:23)
        out.append((s["pos"], score, thr, nw, a, b))
    # each cut is judged on the piece the previous accepted cut in its line left
    kept, seg = [], {}
    for p, score, thr, nw, a, b in sorted(out):
        start = seg.get((a, b), a)
        if _whole(sentences, offsets, start, p, b):
            kept.append((p, score, thr, nw)); seg[(a, b)] = p
    return kept


MUST_BREAK = [("alma", (52, 9), "lest the lamanites should obtain"),   # w36 (b): ratified purpose join-default, new subject, long line
              ("mosiah", (15, 27), "for he cannot deny justice")]       # a56: heightened parallel "for … / for …" (grounding audit T041)
MUST_NOT_GROUNDING = [("alma", (36, 7), "for the fear of the lord came"),  # abstract subject is no participant (T003)
                      ("2nephi", (26, 9), "until three generations"),      # no ratified join-default (T002) - a58's
                      ("helaman", (6, 34), "while the lamanites began"),   # contrastive while, unratified (T004)
                      ("mosiah", (8, 13), "for that he ought not"),        # "for that": in doubt
                      ("moroni", (7, 27), "because christ hath ascended"), # a reason inside a question (m36)
                      ("ether", (13, 11), "and the inhabitants thereof"),  # the "for" does not open the clause
                      ("ether", (3, 26), "for he knew that the lord"),     # narration: no heightened weight (wiki c21e823)
                      ("1nephi", (13, 41), "for there is one god")]        # existential "there": no participant takes over (round 3, R16)
MUST_NOT = [("mosiah", (9, 14), "when my people were watering"),        # verbless frame cut from its verb
            ("mosiah", (9, 18), "even until we had driven"),           # wiki c5dc643: "even" is not a BoFM marker
            # guard audit round 2 (T014, T032, T040, T086, T061, T020)
            ("mosiah", (29, 16), "because all men are not just"),      # "I say unto you, that /" dangling
            ("3nephi", (20, 30), "when the fulness of my gospel"),     # "the time cometh, / when …"
            ("alma", (22, 21), "lest there should some evil"),         # the content of "fear"
            ("mosiah", (15, 24), "before christ came"),                # inside "they that have died …"
            ("mormon", (9, 2), "when the lord shall come"),            # "behold," left at the line end
            ("2nephi", (18, 4), "my father and my mother"),            # "to cry, / My father …"
            ("2nephi", (20, 12), "when the lord hath performed"),       # "that" left dangling
            ("ether", (12, 22), "that these things should come"),       # content clause on "promise"
            ("mormon", (8, 31), "when there shall be great"),           # relative adverb on "a day"
            ("2nephi", (26, 8), "but look forward"),                    # inside a subject before its verb
            # guard audit 2026-12-01 (S098, S084, S054, S001, S090, S081, S023, S073)
            ("mormon", (1, 18), "that the inhabitants thereof"),        # "insomuch / that"
            ("helaman", (7, 1), "that nephi the son of helaman returned"),  # AICTP cut from its clause
            ("alma", (61, 6), "they are flocking"),                     # "and behold," alone
            ("alma", (26, 35), "there never were men"),                 # "I say unto you, / there …"
            ("jacob", (5, 11), "and nourished saying"),                 # m37 (c) shared-auxiliary series
            ("3nephi", (19, 23), "and also for all those"),             # a single remnant
            ("alma", (12, 27), "even that same judgment"),              # no finite verb of its own
            ("helaman", (3, 35), "because of their yielding")]          # no finite verb of its own


def calibrate():
    """m23: the pass must break what it is built to break and must not cut what it must not."""
    import io, contextlib
    import bofm_generate as g
    import boundary_matrix as bm, register_spans as rs

    def _load(b):
        with contextlib.redirect_stderr(io.StringIO()):
            return g.read_v0(b), g.parse_book(b)
    rs.calibrate(_load)                 # the register the heightened weight rests on
    for book, cv, phrase, want in [(b, c, p, True) for b, c, p in MUST_BREAK] + [(b, c, p, False) for b, c, p in MUST_NOT + MUST_NOT_GROUNDING]:
        with contextlib.redirect_stderr(io.StringIO()):
            v0, parsed = g.read_v0(book), g.parse_book(book)
            bm._SPAN_CACHE.setdefault(book, rs.spans(v0, parsed))
        text, sents = v0[cv], parsed[cv]
        at = al(text).index(al(phrase))
        lines = g.verse_atu_lines(text, sents)
        got = at in {p for p, *_ in sites_to_break(lines, text, sents, book, cv)}
        assert got == want, f"calibration: {book} {cv[0]}:{cv[1]} '{phrase}' break={got}, expected {want}"
    return True


def apply(lines, verse_text, sentences, book, cv):
    """The lines with the matrix's breaks taken. Unchanged unless BOFM_MATRIX is on."""
    if not ON:
        return lines
    cut = {p for p, *_ in sites_to_break(lines, verse_text, sentences, book, cv)}
    if not cut:
        return lines
    out, pos = [], 0
    for ln in lines:
        a, b = pos, pos + len(al(ln)); pos = b
        inner = sorted(p for p in cut if a < p < b)
        cur, base = ln, a
        for p in inner:
            sp = _split_at(cur, p - base)
            if sp is None:
                continue
            out.append(sp[0]); cur = sp[1]; base = p
        out.append(cur)
    return out
