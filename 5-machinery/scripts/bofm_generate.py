#!/usr/bin/env python3
"""BoFM pure-method generator — v0 -> UD -> clause-atoms -> surface-order ATU
lines, anchored ENTIRELY on v0 (LDS versification prose). Zero dependence on the
hand-edited v2-mine breaks: stanza parses each verse, bofm_v1_fabric segments by
UD clause structure, and lines render in surface order with exact original
punctuation (char-offset slice of the verse text). This is the initial PURE-
METHOD segmentation the BoFM canon appliers (apply_rule_*) then refine.

Usage (needs atu-method on PYTHONPATH, repo .venv):
  PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/bofm_generate.py 1nephi 1
  (book, chapter; omit chapter for whole book)

  --stage v1   render the framework §3 v1 CLAUSE layer instead: bare clause atoms
               with the binding rules skipped, written to data/text-files/v1-clauses/.
               A parallel view — nothing builds or deploys from it. Default is v2.
"""
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
# ALSO the package parent: parse_repair.py does `import scripts.bofm_generate`,
# which needs the directory CONTAINING `scripts` on the path. That used to be the
# repo root and became 5-machinery/ in the 2026-08-08 move.
sys.path.insert(0, str(REPO / "5-machinery"))
import edition_flags  # noqa: E402  the shipped switches (edition-flags.json) are the defaults; env overrides
edition_flags.apply()
from bofm_v1_fabric import clause_atoms  # noqa: E402  (duck-typed tokens)
import bofm_decisions as _decisions      # noqa: E402  Stan's 2026-11-30 decisions (a1–a23)

V0 = REPO / "legacy-data" / "text-files" / "v0-bofm-original"
BOOKFILE = {
    "1nephi": "1_Nephi.txt", "2nephi": "2_Nephi.txt", "jacob": "Jacob.txt",
    "enos": "Enos.txt", "jarom": "Jarom.txt", "omni": "Omni.txt",
    "words-of-mormon": "Words_of_Mormon.txt", "mosiah": "Mosiah.txt",
    "alma": "Alma.txt", "helaman": "Helaman.txt", "3nephi": "3_Nephi.txt",
    "4nephi": "4_Nephi.txt", "mormon": "Mormon.txt", "ether": "Ether.txt",
    "moroni": "Moroni.txt",
}
_REF = re.compile(r"^(.+?) (\d+):(\d+)$")


class Tok:
    # split_by: set when a decision (bofm_decisions) split this clause off — lets the
    # word-keyed forward-frame backup leave it alone. Not part of the cached parse.
    # register: the verse's register (register_spans.py), stamped at load. Not cached.
    __slots__ = ("id", "head", "deprel", "upos", "lemma", "form", "start", "end", "split_by", "register", "audited")

    def __init__(self, w):
        self.id, self.head = w.id, w.head
        self.deprel, self.upos = w.deprel, w.upos
        self.lemma, self.form = w.lemma, w.text
        self.start, self.end = w.start_char, w.end_char
        self.split_by = None
        self.register = None
        self.audited = False

    @classmethod
    def from_dict(cls, d):
        t = cls.__new__(cls)
        (t.id, t.head, t.deprel, t.upos, t.lemma, t.form, t.start, t.end) = d
        t.split_by = None
        t.register = None
        t.audited = False
        return t

    def as_list(self):
        return [self.id, self.head, self.deprel, self.upos, self.lemma, self.form,
                self.start, self.end]


class Sent:
    def __init__(self, toks):
        self.tokens = toks


_tok = _parse = None


def _pipes():
    """Two stanza pipelines: a tokenizer (with sentence splitting) over the
    ORIGINAL EME text, and a pos/lemma/depparse pipeline run PRE-TOKENIZED over
    the archaic-normalized token stream. Splitting via the original tokenizer
    preserves sentence boundaries; feeding the parser pre-tokenized guarantees a
    1:1 token alignment so the corrected parse maps back onto the original
    surface (see archaic_normalize)."""
    global _tok, _parse
    if _tok is None:
        import stanza
        _tok = stanza.Pipeline("en", processors="tokenize",
                               verbose=False, download_method=None)
        _parse = stanza.Pipeline("en", processors="tokenize,pos,lemma,depparse",
                                 tokenize_pretokenized=True, verbose=False,
                                 download_method=None)
    return _tok, _parse


def _parse_verse(text):
    """Parse one verse -> [[Tok,...sentence...], ...]. Tokenize the original EME
    text, normalize each token's archaic morphology for the parser, parse
    pre-tokenized, then build Tok with the ORIGINAL surface+offsets and the
    corrected upos/deprel/head/lemma."""
    from archaic_normalize import normalize
    tok, parse = _pipes()
    sents = [s.words for s in tok(text).sentences]
    sents = [ws for ws in sents if ws]
    if not sents:
        return []
    normed = [[normalize(w.text) for w in ws] for ws in sents]
    doc = parse(normed)
    out = []
    for ows, psent in zip(sents, doc.sentences):
        toks = []
        for ow, pw in zip(ows, psent.words):
            t = Tok.__new__(Tok)
            t.id, t.head, t.deprel, t.upos = pw.id, pw.head, pw.deprel, pw.upos
            t.lemma, t.form = pw.lemma, ow.text
            t.start, t.end = ow.start_char, ow.end_char
            toks.append(t)
        out.append(toks)
    return out


def _build_parses(verses):
    """Batched parse of every verse in a book. Per-verse tokenize (needed for the
    correct WITHIN-VERSE char offsets the renderer slices on), then ONE
    pre-tokenized parse call over all of the book's sentences (stanza batches the
    neural depparse internally), then redistribute parsed sentences to verses.
    This replaces a full pipeline invocation per verse (6604 calls corpus-wide,
    whose per-call overhead, not the parsing, dominated the ~3.9s/verse cost)."""
    from collections import defaultdict
    from archaic_normalize import normalize
    tok, parse = _pipes()
    keys = sorted(verses)
    vsents, flat_norm, owner = [], [], []
    for ki, key in enumerate(keys):
        sents = [s.words for s in tok(verses[key]).sentences]
        sents = [ws for ws in sents if ws]
        vsents.append(sents)
        for ws in sents:
            flat_norm.append([normalize(w.text) for w in ws])
            owner.append(ki)
    parsed = parse(flat_norm).sentences if flat_norm else []
    by_key = defaultdict(list)
    for oi, psent in zip(owner, parsed):
        by_key[oi].append(psent)
    out = {}
    for ki, key in enumerate(keys):
        sents_out = []
        for ows, psent in zip(vsents[ki], by_key[ki]):
            toks = []
            for ow, pw in zip(ows, psent.words):
                t = Tok.__new__(Tok)
                t.id, t.head, t.deprel, t.upos = pw.id, pw.head, pw.deprel, pw.upos
                t.lemma, t.form = pw.lemma, ow.text
                t.start, t.end = ow.start_char, ow.end_char
                toks.append(t)
            sents_out.append(toks)
        out[key] = sents_out
    return out


_SKOUSEN_PATH = REPO / "legacy-data" / "text-files" / "v0-skousen-restorations.json"
_skousen_cache = None


def _load_skousen_restorations():
    """{(book_slug, chap, verse): [restoration, ...]} from v0-skousen-restorations.json.
    Restorations are token-level insertions/replacements that restore 1830 readings
    where post-1837 deletions obscured the clausal structure. Em-dashes are NOT
    used (punctuation has zero force here); the structural signal is restored by
    the original word(s)."""
    global _skousen_cache
    if _skousen_cache is not None:
        return _skousen_cache
    if not _SKOUSEN_PATH.exists():
        _skousen_cache = {}
        return _skousen_cache
    data = json.loads(_SKOUSEN_PATH.read_text(encoding="utf-8"))
    out = {}
    book_to_slug = {"1 nephi": "1nephi", "2 nephi": "2nephi", "3 nephi": "3nephi",
                    "4 nephi": "4nephi", "words of mormon": "words-of-mormon"}
    for r in data.get("restorations", []):
        ref = r["ref"].lower()
        m = re.match(r"^(.+?)\s+(\d+):(\d+)$", ref)
        if not m: continue
        book = m.group(1).strip()
        book = book_to_slug.get(book, book)
        key = (book, int(m.group(2)), int(m.group(3)))
        out.setdefault(key, []).append(r)
    _skousen_cache = out
    return out


def _apply_skousen_restoration(text, restoration):
    """Apply ONE restoration to a verse's text. Operations:
    - insert_after: anchor + insert (new token after anchor's last occurrence)
    - replace: search + replace (string substring substitution)"""
    op = restoration.get("operation", "insert_after")
    if op == "insert_after":
        anchor = restoration["anchor"]
        insert = restoration["insert"]
        idx = text.find(anchor)
        if idx < 0:
            raise ValueError(f"Skousen anchor not found in verse: anchor={anchor!r}, text={text[:120]!r}")
        end = idx + len(anchor)
        return text[:end] + " " + insert + text[end:]
    if op == "replace":
        search = restoration["search"]
        replace = restoration["replace"]
        if search not in text:
            raise ValueError(f"Skousen search not found in verse: search={search!r}, text={text[:120]!r}")
        return text.replace(search, replace, 1)
    raise ValueError(f"Unknown Skousen restoration op: {op}")


def read_v0(book):
    """{(chap, verse): verse_text} from v0-bofm-original (verse-keyed prose).
    Applies Skousen restorations (token-level insertions per
    data/text-files/v0-skousen-restorations.json) BEFORE Stanza parses. The
    on-disk v0 file is never modified — restorations apply in-memory only.

    v0-bofm-original is gitignored (local reference text). Where it is absent (a clean git archive: m179 (a),
    recompute from tracked files only) the same restored verse texts are rebuilt from the tracked parse cache
    (v0_from_cache); validate_text_integrity asserts the two are identical in every verse while the folder is present."""
    if not V0.is_dir():
        return v0_from_cache(book)
    text = (V0 / BOOKFILE[book]).read_text(encoding="utf-8")
    out, ref = {}, None
    for line in text.splitlines():
        m = _REF.match(line.strip())
        if m:
            ref = (int(m.group(2)), int(m.group(3))); out[ref] = ""
        elif ref is not None and line.strip():
            out[ref] = (out[ref] + " " + line.strip()).strip()
    restorations = _load_skousen_restorations()
    for (ch, v), verse_text in list(out.items()):
        for r in restorations.get((book, ch, v), []):
            verse_text = _apply_skousen_restoration(verse_text, r)
        out[(ch, v)] = verse_text
    return out


def v0_from_cache(book):
    """{(chap, verse): verse_text} rebuilt from the tracked parse cache: every token's form placed at its character
    offsets, single spaces between. The cache's words are the restored text (parse_book checks the restored verses), so
    this equals read_v0 with the folder present - asserted, with a planted change, by validate_text_integrity."""
    raw = json.loads((CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))
    out = {}
    for k, sents in raw.items():
        toks = [t for s in sents for t in s]          # cache rows: id, head, deprel, upos, lemma, form, start, end
        buf = [" "] * max(t[7] for t in toks)
        for t in toks:
            buf[t[6]:t[7]] = list(t[5])
        out[tuple(int(x) for x in k.split(":"))] = "".join(buf)
    return out


def _skousen_affected_verses(book):
    """[(ch, v), ...] for verses with Skousen restorations in this book."""
    return [(ch, v) for (b, ch, v) in _load_skousen_restorations() if b == book]


CACHE_DIR = Path(os.environ["BOFM_V0_CACHE_DIR"]) if os.environ.get("BOFM_V0_CACHE_DIR") else REPO / "legacy-data" / "parses" / "v0-cache"


def _cache_words_match(sents, text):
    """every token's word sits at its offsets in the verse, and the tokens cover every non-space character"""
    toks = [t for s in sents for t in s]
    return all(text[t.start:t.end] == t.form for t in toks) and \
        "".join(t.form for t in toks).replace(" ", "") == "".join(text.split())


def parse_book(book):
    """{(chap,verse): [[Tok,...sentence...], ...]} for the whole book — UD parse
    of the v0 (LDS-versification) prose, CACHED to JSON so rule iteration doesn't
    re-run stanza (a full-book parse is minutes; the cache load is instant). The
    cache IS the v1 substrate; ensemble+Claude adjudication is the future quality
    lift that would replace what stanza writes here."""
    cache = CACHE_DIR / f"{book}.json"
    if cache.exists():
        raw = json.loads(cache.read_text(encoding="utf-8"))
        out = {tuple(int(x) for x in k.split(":")): [[Tok.from_dict(d) for d in s]
               for s in sents] for k, sents in raw.items()}
        # a restored verse's parse is in the cache like any other (5-machinery/parse/ledger.jsonl); its words are
        # checked against the restored text. Only an overridden cache (an old backup) is re-parsed here
        affected = _skousen_affected_verses(book)
        if affected:
            v0 = read_v0(book)
            for key in affected:
                if key not in v0 or _cache_words_match(out.get(key, []), v0[key]):
                    continue
                if not os.environ.get("BOFM_V0_CACHE_DIR") and os.environ.get("BOFM_ALLOW_REPARSE") != "1":
                    raise ValueError(f"the parse cache's words for {book} {key} are not the restored text: add its parse "
                                     "to 5-machinery/parse/ledger.jsonl")
                out[key] = _parse_verse(v0[key])
        _apply_parse_repairs(out)
        _apply_audited(book, out)
        _stamp_register(book, out)
        return out
    # a missing cache is an error: re-parsing writes raw parser output where the corrected parse was, and every
    # correction folded into it is gone (atu-method, ledger PARSE_CACHE_PROVENANCE, 2026-12-10)
    if os.environ.get("BOFM_ALLOW_REPARSE") != "1":
        raise FileNotFoundError(f"no parse cache for {book}: {cache}. Restore it (git checkout, or the backup); set "
                                "BOFM_ALLOW_REPARSE=1 only to build a fresh, uncorrected parse on purpose.")
    out = _build_parses(read_v0(book))
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({f"{c}:{v}": [[t.as_list() for t in s] for s in sents]
                                 for (c, v), sents in out.items()}), encoding="utf-8")
    _apply_parse_repairs(out)
    _apply_audited(book, out)
    _stamp_register(book, out)
    return out


_AUDITED = None
_EXCEPTIONS = None             # data/parses/audit-exceptions.json
AUDITED_MISMATCH = []          # (book, c:v, sent, id, audited word, parse word): left alone, listed


def _apply_audited(book, parsed):
    """atu-method's ruling on the parse-audit fold (2026-12-05): a load-time repair steps aside on any token an audited
    entry sets - the audit's value is re-applied after the repairs - and a verse re-parsed live (a Skousen restoration,
    which the cache never reaches) takes its audited corrections here, as a load-time overlay. The list is
    data/parses/audited-tokens.json (audited_tokens.py, calibrated there); a token whose word differs is left alone."""
    global _AUDITED
    # BOFM_AUDITED=0: read the cache without the audited overlay - with BOFM_V0_CACHE_DIR pointing at the pre-fold backup,
    # that is the true pre-fold parse (without it, the overlay re-applies the audit's values to any cache it loads)
    if os.environ.get("BOFM_AUDITED", "1") == "0":
        return
    if _AUDITED is None:
        f = REPO / "legacy-data" / "parses" / "audited-tokens.json"
        _AUDITED = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for cv, rows in _AUDITED.get(book, {}).items():
        sents = parsed.get(tuple(int(x) for x in cv.split(":")))
        if not sents:
            continue
        for sn, i, form, h, r, u in rows:
            if sn >= len(sents):
                continue
            t = next((x for x in sents[sn] if int(x.id) == i), None)
            if t is None or t.form != form:
                AUDITED_MISMATCH.append((book, cv, sn, i, form, t.form if t is not None else None))
                continue
            t.head, t.deprel = h, r
            if u:
                t.upos = u
            t.audited = True
    _apply_audit_exceptions(book, parsed)


def _apply_audit_exceptions(book, parsed):
    """data/parses/audit-exceptions.json (atu-method gates sec. 85): an audited token an engine repair is allowed to
    change loses its protection; a correction to an audited value is applied here and protected like the audit's own."""
    global _EXCEPTIONS
    if _EXCEPTIONS is None:
        f = REPO / "legacy-data" / "parses" / "audit-exceptions.json"
        _EXCEPTIONS = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

    def token(cv, sn, i, form):
        sents = parsed.get(tuple(int(x) for x in cv.split(":")))
        t = next((x for x in sents[sn] if int(x.id) == i), None) if sents and sn < len(sents) else None
        if t is None or t.form != form:
            raise AssertionError(f"audit exception does not match the parse: {book} {cv} s{sn} {i} {form}")
        return t

    for b, cv, sn, i, form in _EXCEPTIONS.get("repair_may_change", []):
        if b == book:
            token(cv, sn, i, form).audited = False
    for b, cv, sn, i, form, h, r, _why in _EXCEPTIONS.get("corrections", []):
        if b == book:
            t = token(cv, sn, i, form)
            t.head, t.deprel, t.audited = h, r, True


def _stamp_register(book, parsed):
    """Every token learns its verse's register (speech span: HEIGHTENED / CONVERSATIONAL /
    NARRATIVE / DOUBT) - read by the a53 class 2 decision. Computed after the repairs,
    as the matrix computes it."""
    from register_spans import stamp
    stamp(read_v0(book), parsed)


def _apply_parse_repairs(parsed):
    """Deterministic attachment repairs for systematic EME mis-parses, applied at
    load-time (idempotent; the cache stores raw stanza output, repairs ride on top).
    Same architectural slot as archaic_normalize, but for ATTACHMENT not morphology."""
    from parse_repair import repair
    repair(parsed)


def _merge_back(segs, i):
    """Merge segment i into the previous segment (surface-contiguous)."""
    segs[i - 1]["hi"] = segs[i]["hi"]
    segs[i - 1]["toks"].extend(segs[i]["toks"])
    del segs[i]


def _merge_forward(segs, i):
    """Merge segment i INTO the following segment i+1 (surface-contiguous): the
    forward-incomplete frame leads its apodosis. The result keeps segment i's
    lo/leading tokens and segment i+1's hi/trailing tokens."""
    segs[i + 1]["lo"] = segs[i]["lo"]
    segs[i + 1]["toks"] = segs[i]["toks"] + segs[i + 1]["toks"]
    del segs[i]


# Subordinating leaders that open a DEPENDENT (forward-governing) clause -- a clause
# that points forward to a main clause / apodosis it cannot stand without. `that`
# (complementizer/result) + the causal/conditional/temporal/concessive subordinators.
# Surface-lexeme keyed (punctuation-invariant; parse-robust -- does NOT depend on the
# advcl head-attachment, which stanza garbles when it mis-roots the apodosis).
_FORWARD_FRAME_LEADERS = {"that", "because", "if", "unless", "when", "whensoever",
                          "while", "whilst", "until", "though", "although", "since",
                          "whereas", "before", "after", "as", "lest", "save",
                          "insomuch", "forasmuch"}


def _seg_independent_predication(seg):
    """Does this segment carry an INDEPENDENT main predication of its OWN -- a clause
    that stands alone (deprel root / conj / parataxis) with its OWN subject, NOT a
    clause subordinated by an in-segment mark/SCONJ? Used to tell a forward-incomplete
    frame ("that because ye were compelled to be humble" -- only subordinate clauses)
    from a self-standing clause ("his faith and hope is vain" -- a copular main clause).
    Parse-robust + handles BOTH verbal and copular main clauses:
      - a VERB whose deprel is root/conj/parataxis, not governed by an in-segment
        subordinator (verbal main clause: "ye were blessed", "he went forth"); OR
      - a COPULAR predicate (ADJ/NOUN/PRON/PROPN with a `cop` child) whose deprel is
        root/conj/parataxis with its OWN subject ("his faith and hope IS vain") --
        the old VERB/AUX-only test skipped `cop` and wrongly called this a frame.
    A clause that is itself subordinated (advcl/acl/ccomp/xcomp/csubj, or governed by an
    in-segment forward-frame mark) does NOT count. Errs toward 'no independent
    predication' only when EVERY clause is subordinate."""
    ids = {str(t.id) for t in seg["toks"]}
    sub_marks = {str(t.id) for t in seg["toks"]
                 if ((t.deprel or "") == "mark" or t.upos == "SCONJ")
                 and (t.form or "").lower() in _FORWARD_FRAME_LEADERS}

    def _has_own_subject(head):
        return any(str(c.head) == str(head.id) and str(c.id) in ids
                   and (c.deprel or "").split(":")[0] in ("nsubj", "csubj")
                   for c in seg["toks"])

    for t in seg["toks"]:
        base = (t.deprel or "").split(":")[0]
        if base not in ("root", "conj", "parataxis"):
            continue                              # not a main-clause head -> skip
        if str(t.head) in sub_marks:
            continue                              # subordinated by an in-seg frame mark
        # verbal main clause
        if t.upos in ("VERB", "AUX") and not (t.form or "").lower().endswith("ing"):
            return True
        # copular main clause: a predicate (ADJ/NOUN/PRON/PROPN/NUM) with a cop child
        # and its own subject ("his faith and hope is vain").
        if t.upos in ("ADJ", "NOUN", "PRON", "PROPN", "NUM"):
            has_cop = any(str(c.head) == str(t.id) and str(c.id) in ids
                          and (c.deprel or "").split(":")[0] == "cop" for c in seg["toks"])
            if has_cop and _has_own_subject(t):
                return True
    return False


def _is_forward_frame(seg):
    """Forward-frame test WITH the 2026-11-30 decisions (a clause a decision split off is
    never pulled forward — see bofm_decisions.is_forward_frame)."""
    return _decisions.is_forward_frame(seg, _is_forward_frame_mech)


def _is_forward_frame_mech(seg):
    """The segment is a forward-incomplete FRAME (framework §2.1 + GNT-R9 forward-frame
    analog): its content is ONLY forward-governing leaders + a DEPENDENT clause, with
    NO independent predication of its own -- so it must bind FORWARD to the following
    segment (its apodosis/matrix). Punctuation-invariant + parse-robust:"""
    # §2.2 parallel-subordinator-stack exemption: a 'that'-led segment that is
    # a member of a sentence-scoped parallel-stack (>=2 'that' members, AICTP-
    # filtered, single-complement-filtered per _detect_stack_leaders) owns its
    # own ATU line — do NOT forward-bind. Sentence-scoped (not per-Stanza-
    # segment), so immune to the punctuation-driven segmentation that killed
    # a28deab's per-segment gate.
    if seg.get("is_stack_member"):
        return False
    # (i) first content token is a forward-frame subordinating leader (that/because/
    # if/when/...) tagged mark/SCONJ; (ii) NOT a relative clause; (iii) no independent
    # main predication.
    content = [t for t in seg["toks"] if (t.form or "").strip(",;:.!?—–’\"()")]
    if not content:
        return False
    first = content[0]
    if (first.form or "").lower() not in _FORWARD_FRAME_LEADERS:
        return False
    # (i) the leader must be a genuine SUBORDINATOR mark/SCONJ -- not a relativizer.
    # stanza tags a complementizer/adverbial `that`/`because`/`if`/`when` as `mark`
    # (or SCONJ); a relative `that` is `nsubj`/`obj`/`mark`-under-relcl. Require the
    # leader to head a NON-relative clause as a subordinator.
    if not ((first.deprel or "") == "mark" or first.upos == "SCONJ"
            or (first.deprel or "").split(":")[0] == "advmod"):
        return False
    # (ii) reject a relative clause outright: a verb whose deprel carries `relcl`
    # ("that oppress thee", "which I make", "who humble themselves") binds BACKWARD to
    # its antecedent, never forward.
    if any("relcl" in (t.deprel or "") for t in seg["toks"]
           if t.upos in ("VERB", "AUX")):
        return False
    # (ii-b) reject a VERBUM-DICENDI frame ("if ye shall SAY ...", "that we SAID unto
    # our brethren ..."): the speech verb's complement is DIRECT SPEECH released onto
    # its own line by the existing verba-dicendi / M2 direct-speech rules. Binding the
    # conditional/complementizer forward would swallow the released quote and create a
    # within-verse inconsistency (2nephi 2:13 split the parallel "And if ye shall say /
    # there is no law", alma 26:23 released "we go up to the land of Nephi"). Defer to
    # the speech rules -- the frame stays as the speech layer renders it. Keyed on the
    # speech-verb lemma (punctuation-invariant), reusing the verba-dicendi registry.
    if any((t.lemma or "").lower() in _VERBA_DICENDI_GEN
           and t.upos in ("VERB", "AUX") for t in seg["toks"]):
        return False
    # must actually contain a (subordinate) verb -- a bare NP fragment is not a frame
    if not any(t.upos in ("VERB", "AUX") for t in content):
        return False
    return not _seg_independent_predication(seg)


_DISCOURSE_LEADERS = {"behold", "lo", "yea", "now", "and", "or", "but", "nor",
                      "wherefore", "therefore", "for"}


def _apodosis_is_coordinated(seg):
    """The candidate apodosis segment OPENS with a coordinating conjunction
    (`and`/`but`/`or`/`nor`, deprel `cc`) -- it is a clause CONJOINED to something
    PRIOR, not the frame's own apodosis. A forward frame must bind to a clause that is
    grammatically ITS completion ("because ye were compelled to be humble" -> "ye were
    blessed", first token a subject pronoun); it must NOT reach forward across a
    coordinator into a coordinate clause whose matrix lies elsewhere ("lest they should
    commit sin" -> "; AND this their great fear came ..." is a new coordinate clause,
    alma 27:23; "because he hath poured out his soul" -> "; AND he was numbered ...",
    the Isaiah-53 parallel cola, mosiah 14:12). Punctuation-invariant: keyed on the
    coordinator lexeme + `cc` deprel, never the preceding semicolon/comma."""
    content = [t for t in seg["toks"] if (t.form or "").strip(",;:.!?—–’\"()")]
    if not content:
        return False
    first = content[0]
    return (first.deprel or "").split(":")[0] == "cc" \
        and (first.form or "").lower() in ("and", "but", "or", "nor")


def _next_is_lone_leader(seg):
    """The candidate apodosis segment is JUST a discourse/coordinating leader
    ("behold", "yea", "now", "and") with no clause of its own (stanza sometimes tags a
    bare "behold" as VERB/root -> a one-word seg). Binding the frame INTO such a seg
    would strand the leader on the frame line ("as ... give way, behold,") instead of
    letting it lead the REAL apodosis that follows it (alma 57:20 / helaman 5:12 /
    ether 8:22). Don't fire across it -- the existing leader-fold pass will chain the
    leader onto its true apodosis, and the frame stays its own line (the deployed,
    no-regression state). Punctuation-invariant: keyed on the leader lexeme."""
    content = [t for t in seg["toks"] if (t.form or "").strip(",;:.!?—–’\"()")]
    if not content:
        return True
    return all((t.form or "").strip(",;:.!?—–’\"()").lower() in _DISCOURSE_LEADERS
               for t in content)


def _forward_frame_bind(segs):
    """Bind every forward-incomplete frame segment FORWARD into the next segment (its
    apodosis). Iterates so a `that` lone-leader seg + a `because ...` frame seg both
    fold onto the apodosis. CAUTION (no over-bind): fires ONLY when the frame seg
    genuinely lacks its own independent predication AND a following segment exists to
    carry the apodosis; never binds the LAST segment (nothing to bind to) and never a
    segment that already contains its own main clause."""
    i = 0
    while i < len(segs) - 1:
        if _is_forward_frame(segs[i]) and not _next_is_lone_leader(segs[i + 1]) \
           and not _apodosis_is_coordinated(segs[i + 1]):
            _merge_forward(segs, i)
            # do not advance: the merged segment now sits at i; re-test it in case it
            # is STILL forward-incomplete (a stacked frame), but guard against a
            # consolidated seg that now has its apodosis (independent predication).
        else:
            i += 1
    return segs


# ---------------------------------------------------------------------------
# BoFM MARKER REGISTRY (framework §2.2 — the explicit-marker break-license).
# This is the corpus's first registered registry instance. Each entry is a single
# discrete author lexeme that opens a sub-clausal amplification/restatement beat
# below the level the bidirectional test (A) would split. A marker LICENSES A
# BREAK on a colon that is ALREADY closure-eligible under (A) — it never certifies
# a fragment as a thought. Conditions enforced by _marker_split (per token):
#   (i)   single discrete author lexeme (matched on surface form);
#   (ii)  the marker-led colon is closure-eligible — propositionally complete minus
#         the marker, OR forward-closed by restoring a GAPPED FINITE VERB from the
#         immediately-prior parallel clause (a shared finite verb ONLY — not a
#         shared subject/object/PP);
#   (iii) the break is not already licensed by (A) (clause-level connectives that
#         head their own finite predication already split upstream in the fabric).
# Registered markers, each with bidirectional-test status + worked example:
#   - "yea"      : asseverative amplifier. Closure via elided matrix finite verb.
#                  Alma 32:16 "...is baptized ..., YEA, without being brought to
#                  know the word..." -> the yea-colon shares matrix "is baptized".
#   - "or rather": self-correction/restatement opener. Alma 32:16 "...without being
#                  compelled to be humble; OR RATHER, ... blessed is he that
#                  believeth..." (here the restated colon has its own copula 'is',
#                  so it is independently closure-eligible).
_MARKER_REGISTRY = {"yea", "or rather"}


_VERBA_DICENDI_GEN = {"say", "speak", "cry", "answer", "command", "declare",
                      "exhort", "ask", "tell", "reply", "utter", "proclaim", "preach"}
_SHORT_ANSWER = {"yea", "nay", "yes", "no"}


def _is_speech_frame_seg(seg):
    """The segment's predication is a verbum-dicendi finite verb ("I say unto you").
    Lemma-keyed (punctuation-invariant)."""
    return any((t.lemma or "").lower() in _VERBA_DICENDI_GEN
               and t.upos in ("VERB", "AUX") for t in seg["toks"])


def _answer_leads_forward(content):
    """The material AFTER a leading short answer (the rest of `content`) is itself a
    distinct forward beat the answer AMPLIFIES, not a beat the answer ANSWERS -- so the
    answer ("Yea") must lead it FORWARD (handled by the §2.2 marker-split), NOT be
    peeled backward onto the prior speech frame. Two configurations (the §7.3 audit's 3
    Alma mis-fires, e.g. 5:10 "...are they saved? Yea, / what grounds had they..."):
      - the post-answer material is itself an INDEPENDENT/PARALLEL QUESTION (a `?` token
        within this segment -- the answer fronts a rhetorical question, not a yes/no
        resolution);
      - the post-answer material is an `and`/`or`-LED PARALLEL clause within this
        segment (a coordinate continuation, not an answer body).
    Punctuation-invariant in DECISION: the `?` is the interrogative mood signal (a
    grammatical feature), and the cc lemma is read as a lexeme -- neither branches on a
    comma."""
    rest = content[1:]
    if any((t.form or "").strip() == "?" for t in rest):
        return True
    nxt = rest[0] if rest else None
    if nxt is not None and (nxt.deprel or "").split(":")[0] == "cc" \
       and (nxt.form or "").lower() in ("and", "or"):
        return True
    return False


def _speech_answer_peel(segs):
    """Peel a leading bare short answer ("Yea"/"Nay") off a new-beat segment onto the
    immediately-preceding speech-frame segment (framework §2.1 short-answer bind).
    Fires ONLY when: (i) the prior segment is a verbum-dicendi speech frame; (ii) this
    segment's FIRST content token is a registered short-answer discourse word; (iii)
    something else follows the answer in this segment (a distinct beat) -- if the
    answer is the whole segment it is already adjacent and the leader/render passes
    handle it; (iv) that following material is NOT an independent/parallel question or
    an `and`-led parallel (those mean the answer AMPLIFIES the next beat forward, not
    resolves the prior one -- let marker-split lead it forward instead; the §7.3 audit's
    3 Alma mis-fires). Moves the char boundary so the answer renders on the speech line
    and the trailing beat stays its own line. Punctuation between is carried by the
    backward-punctuation render pass; this never inspects the comma."""
    i = 1
    while i < len(segs):
        toks = segs[i]["toks"]
        content = [t for t in toks if (t.form or "").strip(",;:.!?—–’\"()")]
        if (len(content) >= 2
                and (content[0].form or "").strip(",;:.!?—–’\"()").lower() in _SHORT_ANSWER
                and (content[0].deprel or "").split(":")[0] == "discourse"
                and _is_speech_frame_seg(segs[i - 1])
                and not _answer_leads_forward(content)):
            answer = content[0]
            # move the answer token from seg i into seg i-1; reslice the boundary to
            # the answer's end so the speech line gains "..., Yea" and seg i begins at
            # the next content token.
            nxt = next((t for t in toks if int(t.start) > int(answer.end)), None)
            if nxt is not None:
                # extend the speech line up to the next content token so any
                # punctuation right after the answer ("Yea;") rides on the speech
                # line (it strips to "Yea;"); seg i restarts at the next content token.
                segs[i - 1]["hi"] = nxt.start
                segs[i - 1]["toks"] = segs[i - 1]["toks"] + [answer]
                segs[i]["lo"] = nxt.start
                segs[i]["toks"] = [t for t in toks if t is not answer]
        i += 1
    return segs


def _marker_split(segs):
    """Marker split WITH the 2026-11-30 decisions (a18: an amplifier line closes where the
    main thought resumes — see bofm_decisions.marker_split)."""
    return _decisions.marker_split(segs, _marker_split_mech)


def _marker_split_mech(segs):
    """Framework §2.2 break-license. Within each segment, find a registered marker
    token whose led colon is closure-eligible (i), and SPLIT the segment at the
    marker onto its own line. This is the framework's only break-GENERATING rule;
    it is quarantined to the closed registry + the closure-eligibility test below."""
    out = []
    for seg in segs:
        out.extend(_split_one(seg))
    return out


def _split_one(seg):
    """Split a single segment at EVERY closure-eligible registered marker (a verse
    can stack markers — Alma 32:16 has both 'or rather' and 'yea'). Recurse on the
    tail so a later marker in the same segment also splits."""
    toks = seg["toks"]
    for j, t in enumerate(toks):
        if j == 0:
            continue                           # a segment-leading marker is handled
                                               # by the yea-B / leader passes, not here
        form = (t.form or "").lower()
        two = (form + " " + (toks[j + 1].form or "").lower()) if j + 1 < len(toks) else ""
        registry = _decisions.registry(_MARKER_REGISTRY)    # + even / wo / lo (a2, a4, a1)
        is_marker = form in registry or two in registry
        if not is_marker:
            continue
        if _colon_closure_eligible(toks, j):
            lo_split = toks[j].start
            a = {"aid": seg["aid"], "lo": seg["lo"], "hi": lo_split, "toks": toks[:j]}
            b = {"aid": seg["aid"], "lo": lo_split, "hi": seg["hi"], "toks": toks[j:]}
            return [a] + _split_one(b)
    return [seg]


def _colon_closure_eligible(toks, j):
    """Closure test WITH the 2026-11-30 decisions (a1/a2/a4: an amplifier may start a
    line — see bofm_decisions.colon_eligible)."""
    return _decisions.colon_eligible(toks, j, _colon_closure_eligible_mech)


def _colon_closure_eligible_mech(toks, j):
    """Is the marker-led colon (tokens[j:] within this segment) closure-eligible
    under framework §2.2(ii)? TRUE iff EITHER:
      (a) the colon is propositionally complete minus the marker — it contains its
          OWN finite verb (a tensed VERB/AUX that is not a bare participle/infinitive
          and not merely a subordinate-only predicate); OR
      (b) it is forward-closed by ellipsis-restoring a GAPPED FINITE VERB from the
          immediately-prior parallel clause: the colon's predication is an advcl /
          oblique whose governing matrix verb (a FINITE VERB/AUX) lies in the
          pre-marker tokens — the colon shares that one finite verb. A shared
          subject / object / PP does NOT qualify (that would re-admit parallel-cola
          splitting §2 forbids), so we require a recoverable governing FINITE VERB,
          not just any shared head."""
    colon = toks[j:]
    before = toks[:j]
    colon_ids = {str(t.id) for t in colon}
    before_ids = {str(t.id) for t in before}
    # Shared-ARGUMENT guard (§2.2(ii): a shared subject/object/PP does NOT license a
    # break). If the marker attaches to a NOMINAL (NOUN/PROPN/PRON) -- "yea, the Lord,
    # and the weapons of his indignation..." (2Ne23:5: yea->'Lord', an apposed/
    # coordinated SUBJECT NP) -- the colon is argument-NP amplification, not a
    # predication beat, even if an incidental purpose-infinitive ('to destroy') trails
    # it. Such a colon shares an ARGUMENT, not a gapped finite verb -> NOT eligible.
    marker = toks[j]
    mgov = next((t for t in toks if str(t.id) == str(marker.head)), None)
    if mgov is not None and mgov.upos in ("NOUN", "PROPN", "PRON", "NUM"):
        return False
    # The colon's TOP-LEVEL head clause = the colon verb whose head lies OUTSIDE the
    # colon (a verb governed from `before`, or a root). A verb whose head is itself
    # inside the colon is subordinate WITHIN the colon (e.g. a relative-clause verb)
    # and does NOT make the colon closure-eligible on its own.
    top_verbs = [t for t in colon if t.upos in ("VERB", "AUX")
                 and str(t.head) not in colon_ids]
    if not top_verbs:
        return False                           # no top-level predication -> not eligible
    head_verb = min(top_verbs, key=lambda t: int(t.id))
    # (a) propositionally complete minus the marker: the colon's top-level predication
    # is finite AND carries its OWN subject within the colon (e.g. "yea, IT BEGINNETH
    # to enlighten" -> own nsubj 'it' + finite 'beginneth"). A bare past participle /
    # gerund without its own subject is NOT independently complete.
    own_subj = any(str(c.head) == str(head_verb.id)
                   and (c.deprel or "").split(":")[0] in ("nsubj", "csubj")
                   and str(c.id) in colon_ids for c in colon)
    if own_subj and _is_finite(head_verb, toks):
        return True
    # (b) forward-closed by ellipsis-restoring a GAPPED FINITE VERB from the prior
    # parallel clause: the colon's top predication is a subordinate/oblique
    # (advcl/obl/acl) whose GOVERNING matrix verb is a FINITE VERB/AUX in `before`
    # -- the colon shares that one finite verb (Alma 32:16: yea-colon 'brought' is an
    # advcl under the matrix finite 'is baptized', which sits in `before`). A shared
    # subject/object/PP does NOT qualify: we require the governor to be a finite VERB.
    gov = next((t for t in before if str(t.id) == str(head_verb.head)), None)
    if gov is not None and gov.upos in ("VERB", "AUX") and _is_finite(gov, toks):
        return True
    return False


# Common EME strong/irregular past participles that surface bare (no -ed) — used by
# _is_finite so a relative-clause participle chain ("whom they had cast out, and
# stoned, and slain") is not mistaken for an independent finite predication.
_STRONG_PARTICIPLES = {"slain", "cast", "brought", "begun", "done", "spoken", "given",
                       "taken", "known", "shown", "written", "driven", "smitten",
                       "born", "borne", "chosen", "broken", "fallen", "gone", "seen"}


def _is_finite(t, toks):
    """Is verb-token `t` FINITE (tensed) within `toks`? Finiteness can live on the
    verb itself (a tensed lexical verb: 'beginneth', 'sought', 'know') OR on a
    governing AUX child (periphrastic 'IS baptized', 'HAD cast', 'WILL believe').
    A BARE participle with NO finite aux of its own ('-ing'; a coordinated past
    participle 'stoned'/'slain' that only shares the head conjunct's aux) is
    non-finite -> the colon it heads is not independently closure-eligible. Errs
    toward non-finite (the safe / non-splitting default)."""
    f = (t.form or "").lower()
    if t.upos == "AUX":
        return not f.endswith("ing")           # 'is/are/was/will/hath/had' finite; 'being' not
    if f.endswith("ing"):
        return False
    # a finite aux DIRECTLY governed by this verb supplies tense ("is baptized").
    has_finite_aux = any(str(c.head) == str(t.id)
                         and (c.deprel or "").startswith("aux")
                         and (c.form or "").lower() not in ("being", "having")
                         for c in toks)
    if has_finite_aux:
        return True
    # otherwise the verb must be tensed on its own surface. Bare past participles
    # (-ed / strong participle) without an aux are non-finite.
    if f.endswith("eth") or f.endswith("est"):
        return True                            # archaic 3sg/2sg present -> finite
    if f.endswith("ed") or f in _STRONG_PARTICIPLES:
        return False
    return True                                # default: treat as a tensed finite verb


_PARALLEL_STACK_EXCLUDE_VERBS = _VERBA_DICENDI_GEN | {
    "know", "see", "perceive", "remember", "forget", "think", "suppose",
    "believe", "trust", "judge", "deem", "behold", "learn", "understand",
    "observe", "swear", "vow", "doubt", "marvel", "rejoice", "find",
    "show", "hear", "witness", "promise", "desire", "would", "will",
    "wish", "hope", "fear", "plead", "command", "cause", "suffer",
}


_STACK_MATRIX_DEPRELS = frozenset({"root", "parataxis", "conj", "advcl", "ccomp"})


def _stack_find_matrix_verb(tok, by_id, max_depth=6):
    """Walk up through non-matrix ancestors to find the closest VERB ancestor
    whose deprel is in MATRIX_DEPRELS. Skips intermediate NOUN/ADJ obls/nmods
    that intervene between a 'that'-headed clause and its true matrix."""
    cur = tok
    for _ in range(max_depth):
        if cur is None or int(cur.head) == 0:
            return cur
        d = (cur.deprel or "").split(":")[0]
        if cur.upos == "VERB" and d in _STACK_MATRIX_DEPRELS:
            return cur
        cur = by_id.get(int(cur.head))
    return cur


def _stack_ancestors_of(tok, by_id, max_depth=8):
    out = set()
    cur = tok
    for _ in range(max_depth):
        if cur is None or int(cur.head) == 0:
            break
        cur = by_id.get(int(cur.head))
        if cur is None:
            break
        out.add(int(cur.id))
    return out


# a32 (a): a that-clause conjoined to another is a coordinate series member, not nested in it (False restores the old
# grouping and nesting tests; a calibration plants it). OFF by default: it changes no published layout today (0 of 6,604 verses)
# and has had no lens read of its own (atu-method 2026-12-12: each switch is gated alone); it ships when a verse needs it
A32_CONJ_SERIES = False


def _stack_is_nested(head_a, head_b, by_id):
    """Two 'that'-clauses are nested iff one's head is in the other's ancestor
    chain. Per framework.md:112 'each propositionally complete' — nested
    clauses fail propositional independence and are NOT §2.2 coordinate."""
    if head_a is None or head_b is None:
        return False
    # a32 (a), ledger A32_SERIES_KEYED_ON_DEPREL_LABEL: two conjuncts of one clause are coordinate, not nested
    # ("that he brought ... and that he hath given", the second a conj of the first, 3 Ne 5:20). Complement
    # clauses only: a purpose clause (a21's) keeps the older test
    if _decisions.ACTIVE["on"] and A32_CONJ_SERIES and head_a is not head_b and _decisions._conj_root(head_a, by_id) is _decisions._conj_root(head_b, by_id) \
            and not _decisions.is_purposive(head_a, by_id) and not _decisions.is_purposive(head_b, by_id):
        return False
    a = _stack_ancestors_of(head_a, by_id) | {int(head_a.id)}
    b = _stack_ancestors_of(head_b, by_id) | {int(head_b.id)}
    return int(head_a.id) in b or int(head_b.id) in a


def _detect_stack_leaders(sentences):
    """§2.2 parallel-subordinator-stack detection. Sentence-scoped.

    A 'that'-mark token leads a §2.2 stack-member ATU iff:
      1. >=2 such 'that'-marks in the SAME sentence,
      2. The mark is NOT preceded (within 5 content tokens) by 'to pass' (the
         AICTP discourse-frame),
      3. The mark is NOT immediately preceded (within 3 non-PUNCT tokens) by
         a single-complement-taking verb/aux (verbum-dicendi, cognition,
         volitional, causative).
      4. At least 2 surviving candidates share a matrix-parent (group-by-matrix-
         parent ≥2; framework.md:112 'coordinate'). Each 'that'-mark's head is
         walked up to its matrix VERB ancestor; matrices share a parent iff
         either same node or same head_id.
      5. Within the qualifying group, no candidate is nested in another's
         ancestor chain (framework.md:112 'each propositionally complete').

    Filter B (steps 4+5) was added 2026-06-04 per §7.3 audit findings on the
    prior surface-only detector. Cited verses: 1 Ne 5:8 (coordinate cognition
    stack via matrix-walk); 2 Ne 1:21 (coordinated advcl-purpose
    circumstance-chain, framework.md:63); Alma 33:21, Alma 34:7 (non-coordinate
    — don't fire); 1 Ne 9:3 (nested — don't fire).

    Returns: set of (sent_idx, token_id) pairs that should LEAD a stack-member
    ATU line."""
    from collections import defaultdict
    leaders = set()
    for si, toks in enumerate(sentences):
        by_pos = sorted(toks, key=lambda t: int(t.id))
        by_id = {int(t.id): t for t in by_pos}
        candidates, anchors = [], set()
        for i, t in enumerate(by_pos):
            if (t.form or "").lower() != "that":
                continue
            if (t.deprel or "") != "mark" and t.upos != "SCONJ":
                continue
            content_window = [by_pos[j] for j in range(max(0, i - 5), i)
                              if by_pos[j].upos != "PUNCT"]
            prev_text = " ".join((w.form or "").lower() for w in content_window)
            if "to pass" in prev_text:
                continue
            seen_nonpunct = 0
            single_comp = False
            for j in range(i - 1, -1, -1):
                if by_pos[j].upos == "PUNCT":
                    continue
                if by_pos[j].upos in ("VERB", "AUX"):
                    lemma = (by_pos[j].lemma or "").lower()
                    if lemma in _PARALLEL_STACK_EXCLUDE_VERBS:
                        single_comp = True
                    break
                seen_nonpunct += 1
                if seen_nonpunct >= 3:
                    break
            if single_comp:
                # a32 (decisions on): the first member of a that-series that completes its
                # verb ("commanded them THAT there should be no contention …, but THAT they
                # should look forward …", Mosiah 18:21) counts toward the series - it just
                # never leads a line. Without it the later member stood alone and no series
                # was found.
                if _decisions.ACTIVE["on"]:
                    anchors.add(int(t.id))
                    candidates.append(t)
                continue
            # BOFM-R26, structural (decisions on): a that-clause that is the clausal SUBJECT
            # of its predicate ("it were possible THAT you could have just men", "it is
            # expedient THAT he should be diligent") belongs to that predicate and is
            # never a member of a parallel stack. Mosiah 29:13 and 4:27 were cut here.
            if _decisions.ACTIVE["on"] and _decisions.is_clausal_subject(t, by_id):
                continue
            # a relative "that" ("the very thoughts THAT any soul should endure", Mosiah
            # 28:3) is a pronoun opening a relative clause, not a that-clause - never a
            # stack member
            if _decisions.ACTIVE["on"] and t.head and int(t.head) in by_id and \
               (by_id[int(t.head)].deprel or "").startswith("acl:relcl"):
                continue
            candidates.append(t)
        if len(candidates) < 2:
            continue
        # Filter B: group-by-matrix-parent + nesting check
        pairs = [(t, by_id.get(int(t.head))) for t in candidates
                 if t.head and int(t.head) != 0]
        pairs = [(t, h) for t, h in pairs if h is not None]
        if len(pairs) < 2:
            continue
        groups = defaultdict(list)
        for t, h in pairs:
            m = _stack_find_matrix_verb(h, by_id)
            if m is None:
                continue
            parent = int(m.head) if int(m.head) != 0 else 0
            # a32 (a): a that-clause hung as a conjunct of ANOTHER candidate's clause stands in that clause's group
            # (the 334 fold hangs "that he hath given" on "brought", 3 Ne 5:20); complement clauses only
            if _decisions.ACTIVE["on"] and A32_CONJ_SERIES and (m.deprel or "").split(":")[0] == "conj" and not _decisions.is_purposive(m, by_id):
                cur_, seen_ = m, set()
                while (cur_.deprel or "").split(":")[0] == "conj" and int(cur_.id) not in seen_ and by_id.get(int(cur_.head)) is not None \
                        and any(int(c_[1].id) == int(cur_.head) for c_ in pairs):
                    seen_.add(int(cur_.id))
                    cur_ = by_id[int(cur_.head)]
                    mm_ = _stack_find_matrix_verb(cur_, by_id)
                    parent = int(mm_.head) if mm_ is not None and int(mm_.head) != 0 else 0
            groups[parent].append((t, h))
        for parent_id, all_members in groups.items():
            # a32 anchors count toward a series but take no part in the nesting test: the
            # genuine members are judged among themselves, as before (Moroni 10:19 lost its
            # series when the anchor "that ye remember" joined it); an anchor only supplies
            # the missing first member when ONE genuine member is left (Mosiah 18:21)
            members = [(t, h) for t, h in all_members if int(t.id) not in anchors]
            anchor_m = [(t, h) for t, h in all_members if int(t.id) in anchors]
            if len(members) == 1 and anchor_m:
                t1, h1 = members[0]

                def _owed(ta):
                    # a verb of knowing / saying with no complement of its own standing
                    # between the two: the later that-clause is ITS complement, mis-hung by
                    # the parser ("it has been made known unto you, … that he cannot walk",
                    # Alma 7:20; "go and declare unto this people, that thus saith the Lord",
                    # Helaman 10:11) - not a second member of the series
                    for v in by_pos:
                        if int(ta.id) < int(v.id) < int(t1.id) and v.upos == "VERB" and \
                           (v.lemma or "").lower() in _PARALLEL_STACK_EXCLUDE_VERBS and \
                           not any(int(c.head) == int(v.id) and (c.deprel or "").split(":")[0]
                                   in ("ccomp", "obj", "xcomp", "csubj") for c in by_pos if c.head):
                            return True
                    return False
                def _across_sentence(ta):
                    # a full stop between them: the parser fused two sentences, and a series
                    # never runs across one ("I desire that ye shall plant this word … And then
                    # may God grant unto you that your burdens may be light", Alma 33:23)
                    return any(int(ta.id) < int(x.id) < int(t1.id) and (x.form or "") in (".", "?", "!")
                               for x in by_pos)
                prev = next((x for x in reversed(by_pos) if int(x.id) < int(t1.id) and x.upos != "PUNCT"), None)
                if prev is not None and (prev.form or "").lower() in _decisions.NON_COMPLEMENT_THAT_PREV:
                    continue        # "insomuch that …" is a result, not a series member (1 Ne 18:20)
                def _resumes(ta):
                    # "thou seest THAT after the book hath gone forth …, THAT there are many
                    # plain and precious things taken away" (1 Ne 13:28): a frame opens right
                    # after the first "that", and the second resumes it - one complement
                    nxt = next((x for x in by_pos if int(x.id) > int(ta.id) and x.upos != "PUNCT"), None)
                    return nxt is not None and (nxt.form or "").lower() in (
                        "after", "when", "if", "as", "while", "before", "until", "since", "inasmuch", "because")
                if any(int(ta.id) < int(t1.id) and not _stack_is_nested(h1, ha, by_id)
                       and not _stack_is_nested(ha, h1, by_id) and not _owed(ta)
                       and not _across_sentence(ta) and not _resumes(ta)
                       for ta, ha in anchor_m):
                    leaders.add((si, t1.id))
                continue
            if len(members) < 2:
                continue
            qualifying = []
            for i, (t_i, h_i) in enumerate(members):
                nested = False
                for j, (_, h_j) in enumerate(members):
                    if i == j:
                        continue
                    if _stack_is_nested(h_i, h_j, by_id):
                        nested = True
                        break
                if not nested:
                    qualifying.append(t_i)
            if len(qualifying) >= 2:
                qualifying = sorted(qualifying, key=lambda x: int(x.id))
                first = qualifying[0]
                fh = by_id.get(int(first.head)) if first.head else None
                # …unless an earlier that-clause already completes the same word (the
                # older filter keeps "declare unto them that …" joined and drops it from
                # the candidates - then `first` is really the SECOND member; Alma 21:21)
                if fh is not None and any(
                        (x.form or "").lower() == "that" and (x.deprel or "") == "mark"
                        and int(x.id) < int(first.id) and by_id.get(int(x.head)) is not None
                        and by_id[int(x.head)].head == fh.head
                        for x in by_pos):
                    fh = None
                for t in qualifying:
                    # a32 (decisions on): the FIRST member of a that-series that completes
                    # a word ("a witness before him that ye have entered …", "acknowledge …
                    # that all his judgments are just") stays with that word; later
                    # members take their own lines. Purpose stacks (advcl) are a21's.
                    # Read by structure (is_first_that_member: a that-mark whose sibling or conjunct carries the
                    # same complementizer), not by the governor's deprel label (ledger A32_SERIES_KEYED_ON_DEPREL_LABEL)
                    if _decisions.ACTIVE["on"] and t is first and fh is not None and \
                       _decisions.is_first_that_member(t, by_id, series=qualifying):
                        continue
                    leaders.add((si, t.id))
    return leaders


def _mark_stack_members(segs, stack_leaders):
    """Tag each segment that contains a stack-leader 'that' token. These
    segments are exempt from _forward_frame_bind (they own their own line)."""
    leader_ids_by_sent = {}
    for si, tid in stack_leaders:
        leader_ids_by_sent.setdefault(si, set()).add(tid)
    for seg in segs:
        si = seg.get("sent_idx")
        if si is None:
            continue
        leaders_in_sent = leader_ids_by_sent.get(si, set())
        if any(t.id in leaders_in_sent for t in seg["toks"]):
            seg["is_stack_member"] = True


def _split_at_stack_leaders(segs, stack_leaders):
    """§2.2 break-generating pass: SPLIT a segment at each stack-leader 'that'
    token. The leader's clause becomes its own segment. Subsequent stack-leaders
    in the same original segment each get their own split-out segment.

    Operates on the segment list in place. Each resulting stack-led segment is
    tagged is_stack_member=True so _forward_frame_bind leaves it alone."""
    leader_ids_by_sent = {}
    for si, tid in stack_leaders:
        leader_ids_by_sent.setdefault(si, set()).add(tid)
    out = []
    for seg in segs:
        si = seg.get("sent_idx")
        leaders_in_sent = leader_ids_by_sent.get(si, set()) if si is not None else set()
        if not leaders_in_sent:
            out.append(seg); continue
        toks = seg["toks"]
        raw_positions = [pi for pi, t in enumerate(toks) if t.id in leaders_in_sent]
        if not raw_positions:
            out.append(seg); continue
        split_positions = []
        for sp in raw_positions:
            actual = sp
            j = sp - 1
            while j >= 0 and toks[j].upos == "PUNCT":
                j -= 1
            # decisions on: "and also that …" - the connective is "and also" (Alma 30:39,
            # Helaman 2:8 left "and also" alone on a line)
            if _decisions.ACTIVE["on"] and j >= 1 and (toks[j].form or "").lower() == "also":
                k = j - 1
                while k >= 0 and toks[k].upos == "PUNCT":
                    k -= 1
                if k >= 0 and toks[k].upos == "CCONJ":
                    j = k
            if j >= 0 and toks[j].upos == "CCONJ" \
               and (toks[j].form or "").lower() in ("and", "or", "but", "nor"):
                actual = j
            split_positions.append(actual)
        prev_end = 0
        for sp in split_positions:
            if sp > prev_end:
                head_toks = toks[prev_end:sp]
                if head_toks:
                    head_seg = {"aid": seg["aid"], "sent_idx": si,
                                "lo": head_toks[0].start, "hi": head_toks[-1].end,
                                "toks": head_toks}
                    if prev_end > 0:
                        head_seg["is_stack_member"] = True
                    out.append(head_seg)
            prev_end = sp
        tail = toks[prev_end:]
        if tail:
            tail_seg = {"aid": seg["aid"], "sent_idx": si,
                        "lo": tail[0].start, "hi": tail[-1].end,
                        "toks": tail, "is_stack_member": True}
            out.append(tail_seg)
    segs[:] = out


def _rule_passes(segs, sentences=None):
    """UD-aware canon binding rules, applied as segment merges on the pure-method
    segmentation (ported into the generator — operates ONLY on pure-method data,
    never the hand-edits; validated against the canon detectors via run_all)."""
    if sentences is not None:
        stack_leaders = _detect_stack_leaders(sentences)
        _split_at_stack_leaders(segs, stack_leaders)
        _mark_stack_members(segs, stack_leaders)
    # BOFM-R29 (bare infinitival orphan integrity): an infinitive segment opening with
    # "to <VERB|AUX>" is not its own thought — it binds to its governor in the
    # prior segment ("I ordain you to be a teacher) / to preach repentance").
    i = 1
    while i < len(segs):
        toks = segs[i]["toks"]
        if len(toks) >= 2 and toks[0].form.lower() == "to" and toks[1].upos in ("VERB", "AUX"):
            _merge_back(segs, i)
        else:
            i += 1
    # yea-B (interjection consistency): a "yea"-led segment that carries NO
    # independent predication is an epexegetical amplifier ("yea, even in a dream";
    # "yea, concerning that which was to come"; "yea, which the Lord had shown") --
    # a sub-clausal restatement, not its own thought -> merge back into what it
    # amplifies. A "yea" leading a complete clause ("Yea, I make a record"; "yea,
    # even he can slay fifty") has a root/conj/parataxis verb and stays its own ATU.
    # Independent predication = a VERB/AUX whose clause relation stands alone
    # (root/conj/parataxis); relative (acl:relcl) and bare phrases do not qualify.
    i = 1
    while i < len(segs):
        toks = segs[i]["toks"]
        first = next((t for t in toks if (t.form or "").strip()), None)
        is_yea = first is not None and (first.form or "").lower() == "yea"
        has_indep = any(t.upos in ("VERB", "AUX")
                        and (t.deprel or "").split(":")[0] in ("root", "conj", "parataxis")
                        for t in toks)
        if is_yea and not has_indep:
            _merge_back(segs, i)
        else:
            i += 1
    # AICTP frame binds FORWARD (Hebrew B5): a segment whose only verbs are the
    # empty frame "came to pass" is not a thought on its own (fails the
    # bidirectional test) -> merge into the clause it introduces.
    def _bare_aictp(seg):
        verbs = [t for t in seg["toks"] if t.upos in ("VERB", "AUX")]
        return bool(verbs) and {(t.lemma or "").lower() for t in verbs} <= {"come", "pass"}
    out, carry = [], None
    for seg in segs:
        if carry is not None:
            seg = {"aid": seg["aid"], "lo": carry["lo"], "hi": seg["hi"],
                   "toks": carry["toks"] + seg["toks"]}
            carry = None
        if _bare_aictp(seg):
            carry = seg
        else:
            out.append(seg)
    if carry is not None:
        out.append(carry)
    # Verbum-dicendi short-answer bind (framework §2.1, companion to the fabric's
    # reported-proposition parataxis bind). A bare short answer ("Yea"/"Nay"/"Yes"/
    # "No") is the reported PROPOSITION of the preceding "I say unto you" -- it begs
    # nothing and IS the content of the saying. stanza tags the answer `discourse`
    # and (when a distinct beat follows) attaches it to that following beat's verb,
    # so it lands at the HEAD of the new-beat segment ("Yea; nevertheless it hath not
    # grown...", Alma 32:29; "Yea; for every seed bringeth forth...", 32:31) instead
    # of on the "I say" line. Peel the leading answer token onto the speech-frame
    # segment; the nevertheless-/for-beat stands as its own line. Keyed on the answer
    # LEMMA + the prior segment being a speech frame -- never on the comma (the comma
    # rides backward in rendering). When the answer's beat-clause is the whole segment
    # tail it is left intact (only the bare answer word moves).
    out = _speech_answer_peel(out)
    # Forward-frame bind (framework §2.1 forward-incompleteness; BoFM analog of GNT-R9
    # forward-frame + "no line is only a forward-governing leader"). A segment that is
    # ONLY forward-governing leaders + a dependent clause, with NO independent
    # predication of its own ("that because ye were compelled to be humble" -- Alma
    # 32:14), binds FORWARD to the next segment (its apodosis "ye were blessed"). Keyed
    # on surface forward-incompleteness (leader lexeme + all-verbs-subordinate), NOT on
    # the advcl head-attachment (stanza garbles that here -- it spuriously rooted
    # "blessed" + hung the because-advcl on the later "suppose"), so it is parse-robust.
    out = _forward_frame_bind(out)
    # MARKER REGISTRY break-license (framework §2.2) runs LAST, after all merges:
    # it splits a consolidated segment at a registered marker ("yea", "or rather")
    # when the marker-led colon is closure-eligible. This is break-GENERATING, so it
    # must see the post-merge segment shape (the yea-colon may sit MID-segment, e.g.
    # Alma 32:16's "...is baptized ..., yea, without being brought...").
    out = _marker_split(out)
    return out


def verse_atu_lines(verse_text, sentences, stage="v2"):
    """ATU lines for one verse WITH Stan's 2026-11-30 decisions (bofm-decision-log a1–a23).

    Runs the mechanical pipeline twice — decisions off (the baseline) and on — and hands
    both to bofm_decisions.post, whose final passes (a17 speech frames, stranded words,
    the a12 interim length test, the 3-word floor for decision-made lines) need to know
    which breaks the decisions created. stage="v1" and decisions-off return the mechanical
    lines unchanged (`_verse_atu_lines_mech`)."""
    if stage == "v1" or not _decisions.ACTIVE["on"]:
        return _verse_atu_lines_mech(verse_text, sentences, stage)
    with _decisions.off():
        base = _verse_atu_lines_mech(verse_text, sentences, stage)
    lines = _verse_atu_lines_mech(verse_text, sentences, stage)
    out = _decisions.post(base, lines, verse_text)
    # a36 (a): a sentence-initial "For" is judged by its job, not by the full stop. Retired by m124 (Stan 2026-12-03,
    # "m124 - a"): a sentence-initial reason "For" follows m119 and splits by default - behind SEAM_M119
    if False:
        out = _decisions.for_job_join(out, verse_text, sentences,
                                      lambda toks: len(clause_atoms(Sent(toks))))
    # guard: a subject is never cut from its own predicate
    out = _decisions.remnant_join(out, verse_text, sentences)
    out = _decisions.subject_reunion(out, verse_text, sentences)
    # a51: the AICTP frame-marker on its own line (off unless BOFM_A51)
    return _decisions.aictp_frame(out, verse_text, sentences)


def _verse_atu_lines_mech(verse_text, sentences, stage="v2"):
    """Pure-method ATU lines for one verse: surface-order display segments, each
    sliced verbatim from verse_text (exact punctuation/spacing preserved).
    `sentences` is the pre-parsed UD (list of per-sentence Tok lists).

    `stage` selects how far down framework §3's pipeline to run:

      "v2" (default, DEPLOYED) — clause atoms + the full `_rule_passes` binding
            layer (BOFM-R29, yea-B, AICTP, short-answer peel, forward-frame bind, §2.2
            marker split). This is what ships; every existing caller gets it.
      "v1" (PARALLEL VIEW, ships nothing) — the bare `bofm_v1_fabric.clause_atoms`
            segmentation with `_rule_passes` SKIPPED. framework §3's v1 stage:
            parse-derived clauses before any ATU binding merges them.

    What v1 still runs, and why (these are RENDERING, not binding — none of them
    merges two clause atoms into one ATU on grammatical grounds):
      - line-final-CCONJ travel: moves a trailing "and"/"or" onto the next line so
        the coordinator leads its conjunct. Same line count either way; this pass
        exists *for* fabric-level conj splits, so v1 needs it more than v2 does.
      - backward punctuation attachment (Stan's convention; punctuation has zero
        force per framework §2.1, so this can never be an ATU boundary).
      - lone-leader carry and the no-alnum-content sweep: a line that is ONLY
        "and" / "that" / "--" is not a clause at all, so leaving it standing would
        put non-clauses into a clause-level view and corrupt any length statistic
        taken over it. Both are degenerate-line guards, not clause merges.
    """
    # Build surface-contiguous display SEGMENTS that keep their tokens, so the
    # UD-aware binding rule-passes can operate before we render to text.
    spans = []                       # (start, end, atom_id, sent_idx, Tok)
    aid = 0
    for si, toks in enumerate(sentences):
        for atom in clause_atoms(Sent(toks)):
            for t in atom:
                spans.append((t.start, t.end, aid, si, t))
            aid += 1
    spans.sort(key=lambda s: s[0])
    segs = []                        # each: {'lo','hi','aid','sent_idx','toks'}
    for start, end, a, si, t in spans:
        if segs and a == segs[-1]["aid"]:
            segs[-1]["hi"] = end; segs[-1]["toks"].append(t)
        else:
            segs.append({"aid": a, "sent_idx": si, "lo": start, "hi": end, "toks": [t]})
    if stage != "v1":
        segs = _rule_passes(segs, sentences)
    # Generic line-final-CCONJ travel: when a segment ends with a coordinator
    # ("and"/"or"/"but"/"nor"), move it to the start of the next segment so
    # "and"/"but" travels with its conjunct rather than hanging at line end.
    # Fabric-level conj-VERB splits (Alma 33:22/23 class) need this.
    for i in range(len(segs) - 1):
        cur = segs[i]
        nxt = segs[i + 1]
        trailing = None
        for t in reversed(cur["toks"]):
            if t.upos == "PUNCT":
                continue
            if t.upos == "CCONJ" and (t.form or "").lower() in ("and", "or", "but", "nor"):
                trailing = t
            break
        if trailing is None:
            continue
        idx = cur["toks"].index(trailing)
        tail_after = cur["toks"][idx + 1:]      # only punctuation (the loop above skipped it)
        # The transferred CCONJ must leave cur's char-range too, and so must the punctuation after
        # it ("But," / "And,"): left behind, a comma kept cur's range over the CCONJ while nxt now
        # starts at it, so the word was sliced twice - "But, But, as the Lord liveth" (Alma 54:10),
        # "And, And, supposing" (Hel 1:24), "But, But, wo, wo" (Jacob 3:3); caught by
        # 5-machinery/validators/text_integrity.py, 2026-12-03. The punctuation travels with its word.
        cur["toks"] = cur["toks"][:idx]
        cur["hi"] = cur["toks"][-1].end if cur["toks"] else trailing.start
        nxt["toks"] = [trailing] + tail_after + nxt["toks"]
        nxt["lo"] = trailing.start
    lines = [verse_text[s["lo"]:s["hi"]].strip() for s in segs]
    lines = [ln for ln in lines if ln]
    # Punctuation attaches BACKWARD (Stan's convention: a line ends with its
    # punctuation, never opens with it). Move any leading ,;:.!?)— onto the
    # previous line; this is a rendering concern, distinct from the canon's
    # rule-level merges (BOFM-R9 cc-forward, etc.) applied downstream.
    fixed = []
    for ln in lines:
        m = re.match(r"^([,;:.!?)—–’\"]+)\s*(.*)$", ln)
        if m and fixed:
            fixed[-1] = fixed[-1] + m.group(1)
            rest = m.group(2).strip()
            if rest:
                fixed.append(rest)
        else:
            fixed.append(ln)
    # the mirror: an opening bracket attaches FORWARD, never ends a line (Moroni 3:3, "(or if he be a teacher,")
    for i in range(len(fixed) - 1):
        m = re.search(r"\s*([(\[]+)$", fixed[i])
        if m:
            fixed[i] = fixed[i][:m.start()]
            fixed[i + 1] = m.group(1) + fixed[i + 1]
    fixed = [ln for ln in fixed if ln]
    # BOFM-R9 + opener-integrity: a line that is ONLY a leader word (coordinating
    # conjunction or a subordinate/relative opener) never stands alone — it LEADS
    # its content, so merge it forward into the clause it introduces.
    _LEADERS = {"and", "or", "but", "nor", "yet", "yea",     # coordinators / launchers (BOFM-R9, M3)
                "that", "which", "who", "whom", "whose",     # relativizers / complementizer
                "when", "where", "while", "if", "because",   # subordinate openers
                "behold", "lo", "wherefore", "now", "for"}   # discourse launchers — lead, never alone
    _SPEECH_FRAME = {"saying", "saith"}                      # speech-frame -> binds BACKWARD to its verb

    def _all_leaders(s):
        words = [w.strip(",;:.!?—–’\"()").lower() for w in s.split()]
        words = [w for w in words if w]
        return bool(words) and all(w in _LEADERS for w in words)

    # Each join below restores the verse's own spacing between the two pieces (bofm_decisions._seam), not an
    # always-" ": atu-method 2026-12-17 (ledger LEVER2_INPUT_BREAKS_STALE, after cb0f39a): "Leader-carry joins
    # (l.1371, 1375, 1381) and the cross-verse merge (l.1517): yes, give them the same _seam treatment, and do it
    # now, inside the regeneration commit rather than later. line_cut_check gates every future regeneration, so a
    # latent space-adder there would eventually refuse a regeneration instead of being fixed."
    # seam(j) = what stands between fixed[j - 1] and fixed[j] in the text; a joined piece always starts at a fixed
    # line (first / carry_first) and ends at the one before the next piece, so every join is at one such junction.
    def seam(j):
        return _decisions._seam_after(fixed, j - 1, verse_text) if j > 0 else " "

    out = []
    carry, carry_first = "", None
    for j, ln in enumerate(fixed):
        first = j
        if carry:
            ln = (carry + seam(j) + ln).strip()
            first = carry_first
        carry, carry_first = "", None
        bare = ln.strip().lower().rstrip(",;:.!?")
        if bare in _SPEECH_FRAME and out:   # lone "saying"/"saith" binds backward to the speech verb
            out[-1] = out[-1].rstrip() + seam(first) + ln.strip()
        elif _all_leaders(ln):              # content-less launcher ("yea, and", "and behold") leads forward
            carry, carry_first = ln, first
        else:
            out.append(ln)
    if carry:
        (out.append(carry) if not out else out.__setitem__(-1, out[-1] + seam(carry_first) + carry))
    # A line with no alphanumeric content (a lone "--" / stray punctuation) is not
    # an idea-unit; the glyph rides backward onto the previous line (punctuation
    # has no force, so this is pure rendering, never an ATU boundary).
    cleaned = []
    for ln in out:
        if not re.search(r"[0-9A-Za-z]", ln):
            if cleaned:
                # punctuation attaches with no space, as in the text ("fruit--", never
                # "fruit- -" - 11 lines rendered that way before this fix)
                cleaned[-1] = (cleaned[-1].rstrip() + ln.strip()).rstrip()
        else:
            cleaned.append(ln)
    return cleaned


ADJUDICATED = REPO / "legacy-data" / "text-files" / "v4-editorial" / "overrides.json"
_OVERRIDES = None


def _overrides():
    """v2 LLM-adjudication layer (pipeline spec): hand-/LLM-corrected ATU line-breaks
    for the residual verses whose PARSE is too garbled for the mechanical rules
    (subject-fractures, verbless quotes). Keyed 'book c:v' -> [lines]."""
    global _OVERRIDES
    if os.environ.get("BOFM_BYPASS_OVERRIDES"):
        return {}
    if _OVERRIDES is None:
        _OVERRIDES = json.loads(ADJUDICATED.read_text(encoding="utf-8")) if ADJUDICATED.exists() else {}
    return _OVERRIDES


def _alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _apply_override(verse_text, ref):
    """Return adjudicated lines IFF they re-segment ONLY (token-exact: the lines must
    reassemble to the verse alnum-for-alnum). An override can move line breaks, never
    change a word -- a mismatch is rejected and the mechanical pipeline runs."""
    ov = _overrides().get(ref)
    if not ov:
        return None
    if _alnum(" ".join(ov)) != _alnum(verse_text):
        print(f"  !! adjudication override REJECTED (text mismatch): {ref}", file=sys.stderr, flush=True)
        return None
    # a17 (ii) / a33 hold inside pins too: a pin made before them must not freeze a
    # quotation onto its frame (Alma 11:22). Only these splits; every other pinned break stays.
    return _decisions.quote_splits(ov) if _decisions.ACTIVE["on"] else ov


def deployed_atu_lines(book, c, v, verse_text, sentences):
    """The DEPLOYED ATU lines for a verse: the adjudication override if present (and
    token-exact), else the mechanical pipeline. Gate + detectors call this so they
    measure what actually ships, not the bare mechanical substrate."""
    ov = _apply_override(verse_text, f"{book} {c}:{v}")
    return ov if ov is not None else _matrix(verse_atu_lines(verse_text, sentences), verse_text, sentences, book, (c, v))


def _matrix(lines, verse_text, sentences, book, cv):
    """a56 / w36 (b): the boundary matrix's break at licensed join-default sites (off unless BOFM_MATRIX)."""
    import matrix_pass
    return matrix_pass.apply(lines, verse_text, sentences, book, cv) if matrix_pass.ON else lines


_CROSS_VERSE_PATH = REPO / "legacy-data" / "text-files" / "v4-editorial" / "cross-verse-merges.json"
_cross_verse_cache = None


def _load_cross_verse_merges():
    """Cross-verse continuity merges per atu-method framework.md §v1.6 (Tanakh
    Rule H10 analog). Returns {first_ref_str: merge_dict} keyed by 'book ch:v'."""
    global _cross_verse_cache
    if _cross_verse_cache is not None:
        return _cross_verse_cache
    out = {}
    if _CROSS_VERSE_PATH.exists():
        data = json.loads(_CROSS_VERSE_PATH.read_text(encoding="utf-8"))
        for m in data.get("merges", []):
            out[m["first_ref"].lower()] = m
    _cross_verse_cache = out
    return out


def generate(book, chap=None, stage="v2"):
    """Render a book (or one chapter) as verse-marker + one line per unit.

    stage="v1" renders the framework §3 v1 clause layer as a PARALLEL view. It
    also drops the two v2-only judgment layers, which have no meaning below the
    binding stage: `overrides.json` (LLM-adjudicated ATU residuals, keyed to v2
    line shapes) and `cross-verse-merges.json` (an editorial Layer-3 override
    that additionally inserts a superscript marker char, so carrying it would
    break v1's character-parity with v0)."""
    verses = read_v0(book)
    parsed = parse_book(book)
    if os.environ.get("BOFM_MATRIX", "") not in ("", "0"):
        import boundary_matrix as _bm, register_spans as _rs   # the matrix reads register v2 spans
        _bm._SPAN_CACHE.setdefault(book, _rs.spans(verses, parsed))
    cross_verse = {} if stage == "v1" else _load_cross_verse_merges()
    out = []
    sorted_keys = sorted(verses)
    skip_next_atu = {}  # {(c, v): N} — number of ATUs to skip from start of verse (already merged into prior)
    for ki, (c, v) in enumerate(sorted_keys):
        if chap is not None and c != chap:
            continue
        ref_str = f"{book} {c}:{v}"
        out.append(f"{c}:{v}")
        ov = None if stage == "v1" else _apply_override(verses[(c, v)], ref_str)
        if ov is not None:
            # a55: the frame split is a ruling that postdates the pins - it applies to them too
            ov = _decisions.aictp_frame(ov, verses[(c, v)], parsed.get((c, v), []))
        atu_lines = ov if ov is not None else verse_atu_lines(verses[(c, v)], parsed.get((c, v), []), stage)
        if ov is None and stage != "v1":
            atu_lines = _matrix(atu_lines, verses[(c, v)], parsed.get((c, v), []), book, (c, v))

        # Skip ATUs that were merged into the prior verse's last ATU
        if (c, v) in skip_next_atu:
            atu_lines = atu_lines[skip_next_atu[(c, v)]:]

        # If THIS verse is the first in a cross-verse merge, append the next
        # verse's leading ATU(s) onto this verse's last ATU, with inline marker
        merge = cross_verse.get(ref_str.lower())
        if merge and ki + 1 < len(sorted_keys):
            next_c, next_v = sorted_keys[ki + 1]
            next_ref_str = f"{book} {next_c}:{next_v}"
            if f"{next_c}:{next_v}" == merge["second_ref"].rsplit(" ", 1)[1]:
                next_ov = _apply_override(verses[(next_c, next_v)], next_ref_str)
                next_atu_lines = next_ov if next_ov is not None else _matrix(
                    verse_atu_lines(verses[(next_c, next_v)], parsed.get((next_c, next_v), [])),
                    verses[(next_c, next_v)], parsed.get((next_c, next_v), []), book, (next_c, next_v))
                take_n = merge.get("second_atu_count_from_start", 1)
                drop_n = merge.get("first_atu_count_from_end", 1)
                marker = merge.get("marker_char", "")
                if atu_lines and next_atu_lines and take_n <= len(next_atu_lines) and drop_n <= len(atu_lines):
                    head_to_merge = atu_lines[-drop_n:]
                    tail_to_merge = next_atu_lines[:take_n]
                    # inside each verse the lines join with the verse's own spacing (_seam_after; atu-method
                    # 2026-12-17, quoted at the leader-carry joins in _verse_atu_lines_mech); across the verse
                    # boundary a space and the marker, as line_cut_check reads a merge (the two verses joined by a space)
                    def _own(L, lo, verse_text):
                        s = L[lo]
                        for i in range(lo, len(L) - 1):
                            s = s + _decisions._seam_after(L, i, verse_text) + L[i + 1]
                        return s
                    merged_line = (_own(atu_lines, len(atu_lines) - drop_n, verses[(c, v)]) + " " + marker
                                   + _own(next_atu_lines[:take_n], 0, verses[(next_c, next_v)]))
                    atu_lines = atu_lines[:-drop_n] + [merged_line]
                    skip_next_atu[(next_c, next_v)] = take_n

        out.extend(atu_lines)
        out.append("")
    return out


V1_OUT_DIR = REPO / "legacy-data" / "text-files" / "v1-clauses"
# Since the w37 simulation shipped (Stan 2026-12-03, "ship the preview version; it's an improvement"), this
# generator's output is the simulation's BASE, not the edition: it is written to v4-assembled/ (binding
# rules + the v4 editorial pins, assembled), and publish_edition.py lays it out with seam_sim.py into
# v5-pregold/ (the validators read it) and v5-published/ (the build reads it). Writing here never touches the published text.
ASSEMBLED_DIR = Path(os.environ["BOFM_ASSEMBLED_DIR"]) if os.environ.get("BOFM_ASSEMBLED_DIR") else REPO / "legacy-data" / "text-files" / "v4-assembled"   # tooling: regenerate into scratch to measure a generator change


def _published_target(book):
    """The deployed v2 source path for a book, read from booklist.txt (the
    canonical book_id -> file map the build + validators use). The pipeline
    writes directly here, so the v2 source IS the pipeline output (no draft)."""
    for ln in (REPO / "booklist.txt").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        bid, path = ln.split(None, 1)
        if bid == book:
            return REPO / path.strip()
    raise KeyError(f"{book} not in booklist.txt")


_v2_target = _published_target   # m42: old name kept as an alias


def _pregold_target(book):
    """The pre-gold edition's file for a book (data/text-files/v5-pregold, same name as booklist's): what every reader that
    measures, gates, calibrates or feeds the engine reads (publication (b); booklist.txt names the reader's edition)."""
    return REPO / "legacy-data" / "text-files" / "v5-pregold" / _published_target(book).name

def _stage_target(book, stage):
    """Where a stage's render is written. v2 -> the deployed booklist path; v1 ->
    the same basename under data/text-files/v1-clauses/, a PARALLEL layer nothing
    builds or deploys from (build_book.py + the validators read booklist.txt, so
    they never see this directory)."""
    name = _published_target(book).name
    return ASSEMBLED_DIR / name if stage != "v1" else V1_OUT_DIR / name


CONLLU_OUT = REPO / "legacy-data" / "parses" / "v0-cache-conllu"


def write_conllu(book):
    """Emit the cached v0 parse as standard CoNLL-U keyed to match the pure-method
    v-file (so the canon validators can score the pure-method edition via the
    BOFM_CONLLU_DIR override). # text = the verbatim verse-text span so
    line_mapping's char-anchor locks onto the v-file content.

    LEMMA: the parser lemmatized the archaic normalizer's SUBSTITUTE, so a word swap left a
    lemma naming another word (wherefore -> "so"). The export writes the lemma of the token's
    own word instead (archaic_normalize.own_lemma, derived from the normalizer's own table;
    inflection swaps like saith -> "say" keep the parser's). The cache (v0-cache) and the
    engine are untouched: this is the validators' view only. Calibrated on every call."""
    from archaic_normalize import own_lemma, calibrate_own_lemma
    calibrate_own_lemma()
    sys.path.insert(0, str(REPO / "5-machinery" / "parse"))
    from lemma_table import lookup
    verses = read_v0(book)
    parsed = parse_book(book)
    out, sid = [], 0
    for (c, v) in sorted(verses):
        vtext = verses[(c, v)]
        for sn, sent in enumerate(parsed.get((c, v), [])):
            if not sent:
                continue
            lo, hi = min(t.start for t in sent), max(t.end for t in sent)
            out.append(f"# sent_id = {sid}")
            out.append(f"# text = {vtext[lo:hi]}")
            for t in sent:
                lemma = lookup(book, f"{c}:{v}", sn, int(t.id), t.form, t.upos, t.lemma) or own_lemma(t.form, t.lemma)
                out.append("\t".join([str(t.id), t.form, lemma, t.upos, "_", "_",
                                       str(t.head), t.deprel, "_", "_"]))
            out.append("")
            sid += 1
    CONLLU_OUT.mkdir(parents=True, exist_ok=True)
    p = CONLLU_OUT / f"{book}.conllu"
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return p


def write_book(book, stage="v2"):
    """Generate the whole book and write a pure-method v-file (v2-mine format:
    verse marker + one ATU per line). Draft layer, parallel to v2-mine — the
    systematic PRE-applier segmentation the canon appliers refine next."""
    lines = generate(book, stage=stage)
    path = _stage_target(book, stage)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def build_all(stage="v2"):
    """One-command pure-method build: for every book, parse (cached; archaic-
    normalized, batched) -> regenerate the v2-puremethod-draft v-file -> emit the
    aligned CoNLL-U. Run `5-machinery/scripts/bofm_bidir_gate.py` after to measure. This is
    the repeatable pipeline (v0 -> v1 parse cache -> v2 draft); the canon appliers
    and build_book.py HTML build consume the draft downstream.

    Under --stage v1 the CoNLL-U emit is SKIPPED: v0-cache-conllu is the deployed
    v2 substrate the validators score against, and a parallel view must not
    rewrite it."""
    for b in BOOKFILE:
        parse_book(b)            # cache hit unless data/parses/v0-cache cleared
        write_book(b, stage)
        if stage != "v1":
            write_conllu(b)
        print(f"built {b}", flush=True)
    print(f"DONE: {len(BOOKFILE)} books -> "
          f"{V1_OUT_DIR if stage == 'v1' else ASSEMBLED_DIR} (publish with 5-machinery/scripts/publish_edition.py)")


def _pop_stage(argv):
    """Pull `--stage v1` / `--stage=v1` out of argv (default v2) so the positional
    book/chapter parsing below is unchanged for every existing caller."""
    stage = "v2"
    for i, a in enumerate(argv):
        if a == "--stage" and i + 1 < len(argv):
            stage = argv[i + 1]; del argv[i:i + 2]; break
        if a.startswith("--stage="):
            stage = a.split("=", 1)[1]; del argv[i]; break
    if stage not in ("v1", "v2"):
        sys.exit(f"--stage must be v1 or v2, got {stage!r}")
    return stage


def main():
    argv = sys.argv[1:]
    stage = _pop_stage(argv)
    if "--all" in argv:
        build_all(stage)
        return
    if "--write" in argv:
        argv.remove("--write")
        book = argv[0]
        print(f"wrote {write_book(book, stage)}")
        return
    book = argv[0] if argv else "1nephi"
    chap = int(argv[1]) if len(argv) > 1 else None
    print("\n".join(generate(book, chap, stage)))


if __name__ == "__main__":
    main()
