#!/usr/bin/env python3
"""Early-Modern-English verb-morphology normalizer for PARSING ONLY.

stanza's POS tagger is trained on modern English and mis-tags EME verb
morphology: 51% of -eth/-est forms (596/1160 corpus-wide) come back as NOUN/ADJ
("liveth", "seeketh", "standeth", "desirest"), which cascades into broken
dependency structure (wrong clause-heads, fractured noun phrases like "good /
works"). This maps each archaic form to a recognizable modern form so the parser
tags it correctly. Applied 1:1 per token (count + order preserved) so the parse
maps back onto the ORIGINAL surface exactly; the rendered edition NEVER shows a
normalized form — normalization touches the parse substrate only.

SINGLE SOURCE OF TRUTH: the archaic->modern mappings are SOURCED FROM the build's
swap lexicon (`build_book.SIMPLE_SWAPS` + `KNOWN_ETH`), the same audit-hardened
table the modern-mode reading toggle uses, so the parse layer and the display
layer cannot drift. We take only single-token->single-token entries (1:1
alignment) and add a productive -eth/-est morphological fallback (mirroring
build_book's eth_replace) for forms the lexicon doesn't enumerate. Spelling need
not be perfect: stanza only needs a recognizable modern verb.

Coverage gaps (corpus -eth/-est forms absent from the lexicon) are reported by
`gaps()` and fed BACK to extend the swap lexicon's modern-mode coverage.
"""
import re
import sys
from pathlib import Path

# build_book.py sits at the repo root (three levels up since the 5-machinery/scripts move;
# parent.parent alone resolved to 5-machinery/ and the import worked only when a caller had
# already put the root on sys.path).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))  # repo root
from build_book import SIMPLE_SWAPS, KNOWN_ETH  # noqa: E402  source of truth

# Single-token grammatical swaps from the source-of-truth lexicon: pronouns
# (thou/thee/thy/ye/mine), auxiliaries/copulas (hath/doth/shalt/art...), and the
# enumerated -eth/-est verbs. Restricted to 1:1 (single-token target) so the
# parse stays index-aligned to the original token stream.
_MAP = {}
for _src, _tgt in SIMPLE_SWAPS:
    if " " not in _src and " " not in _tgt:
        _MAP.setdefault(_src.lower(), _tgt)
for _src, _tgt in KNOWN_ETH.items():
    if " " not in _src and " " not in str(_tgt):
        _MAP.setdefault(_src.lower(), _tgt)

# Irregular EME 2nd-person verb/aux/modal forms that the -eth/-est fallback CANNOT
# reach (no -eth/-est suffix) and that the lexicon under-covers. Audited 2026-05-22:
# stanza mis-tags "art" as NOUN ("Blessed ART thou" -> noun-phrase, no clause; 27x),
# "beholdest" as ADP (3x), "mightest" as ADJ -- each destroying the clause and
# cascading into the binding rules. The rest (dost/wilt/couldst...) usually tag VERB
# but with a wrong lemma, which corrupts lemma-keyed rules (verba dicendi, AICTP);
# normalizing fixes both. Targets are modern finite forms stanza tags VERB/AUX.
_IRREGULAR = {
    "art": "are", "beest": "be",
    "dost": "do", "doest": "do",
    "wilt": "will", "couldst": "could", "wouldst": "would",
    "shouldst": "should", "mayest": "may", "mightest": "might",
    "beholdest": "behold",
}
for _src, _tgt in _IRREGULAR.items():
    _MAP.setdefault(_src, _tgt)

# -eth/-est words that are NOT verbs — never touched by the morphological fallback.
NONVERB = {
    "greatest", "eldest", "highest", "lowest", "utmost", "latest", "nearest",
    "meanest", "honest", "manifest", "earnest", "harvest", "tempest", "request",
    "interest", "conquest", "forest", "modest", "midst", "amidst", "behest",
    "wickedest", "humblest", "holiest", "mightiest", "strongest", "weakest",
    "rest", "priest", "beast", "least", "best", "most", "west", "east",
    "death", "breath", "wreath", "beneath", "underneath", "youth", "truth",
    "faith", "wrath", "mouth", "forth", "north", "south", "earth", "worth",
    "teeth", "cloth", "both", "sabbath", "behemoth", "twelfth",
}


def _morph_eth(w):
    """Productive -eth -> 3sg -s fallback (mirrors build_book.eth_replace)."""
    stem = w[:-3]
    sl = stem.lower()
    if sl.endswith("i"):
        return stem[:-1] + "ies"
    if sl.endswith(("s", "sh", "ch", "x", "z")):
        return stem + "es"
    return stem + "s"


def _case(form, out):
    return out.capitalize() if form[:1].isupper() else out


def normalize(form):
    """Modern parse-surrogate for one token (or the token itself if not archaic).

    The lexicon (_MAP) already enumerates the curated -eth AND -est verbs +
    pronouns/auxiliaries. Beyond it we apply ONLY a productive -eth fallback
    (3sg verbs), guarded against ordinals (-tieth) and proper nouns; there is no
    blind -est fallback because -est is dominated by superlatives ("youngest")
    that a morphological strip would mangle. The few genuinely-uncovered -est
    thou-verbs (mayest/mightest/beholdest...) are reported by gaps() for promotion
    into the lexicon rather than guessed at here."""
    lw = form.lower()
    if lw in _MAP:
        return _case(form, _MAP[lw])
    if (len(lw) >= 5 and lw not in NONVERB and lw.endswith("eth")
            and not lw.endswith("tieth")          # ordinals: thirtieth, fortieth
            and not form[:1].isupper()):           # proper nouns: Nazareth, Japheth
        return _morph_eth(form)
    return form


# ── lemma of the token's OWN word (for the CoNLL-U export; VALIDATOR_READS_STALE_PARSE) ──
# The parser lemmatizes the SUBSTITUTE, so a word swap leaves a lemma that names another word
# ("wherefore" -> "so", "tarry" -> "stay"), while an inflection swap leaves the right one
# ("saith" -> "says" -> "say"). own_lemma() tells them apart from this table alone:
#   1. the form is an archaic inflection of its substitute or of the lemma (EModE verb endings
#      -eth/-est/-th/-st/-t on a shared stem: hath/has, hast/have, art/are, saith/says) -> same
#      word, keep the parser's lemma;
#   2. the table maps the form straight onto the lemma (wherefore -> so, yea -> yes, ye -> you,
#      tarry -> stay) -> the form is the base of its own word -> the form;
#   3. else the table's archaic source of the lemma, when exactly one non-inflected source shares
#      a stem with the form (smitten/smote -> struck, lemma strike -> smite; tarried -> tarry);
#   4. else keep the parser's lemma (no archaic base in the table: spake -> speak).
_ENDINGS = ("eth", "est", "th", "st", "t")


def _inflects(x, y):
    """x is y, or y's stem plus an EModE verb ending (hath~has, beest~be, hearkenest~hearken;
    the stem may double its last consonant: abhorreth~abhor)."""
    if x == y:
        return True
    for e in _ENDINGS:
        stem = x[:-len(e)]
        if x.endswith(e) and len(stem) >= 2 and _common_prefix(stem, y) >= max(2, len(stem) - 1):
            return True
    return False


def _common_prefix(a, b):
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n


_INV = None


def own_lemma(form, parser_lemma):
    """The lemma of `form`'s own word, given the lemma the parser gave its substitute."""
    return own_lemma_rule(form, parser_lemma)[0]


def own_lemma_rule(form, parser_lemma):
    """(lemma, rule): rule 0 = not swapped, 1-4 as in the comment above, '2s' = the plural
    variant of rule 2 (afflictions -> hardships, lemma hardship -> affliction)."""
    global _INV
    f, b = form.lower(), (parser_lemma or "").lower()
    s = normalize(form).lower()
    if s == f:
        return parser_lemma, 0                   # not swapped: the parser saw the word itself
    if _inflects(f, s) or _inflects(f, b):
        return parser_lemma, 1                   # 1. inflection swap
    if s == b:
        return f, 2                              # 2. the form is its word's base
    if s == b + "s" and f.endswith("s") and len(f) > 3:
        return f[:-1], "2s"                      # 2s. same, inflected for number on both sides
    if _INV is None:
        _INV = {}
        for k in _MAP:
            _INV.setdefault(normalize(k).lower(), set()).add(k)
    cands = {x for x in _INV.get(b, ()) if not _inflects(x, b)}
    cands = {x for x in cands if not any(y != x and _inflects(x, y) for y in cands)}
    cands = {x for x in cands if _common_prefix(x, f) >= 2}
    if len(cands) == 1:
        return cands.pop(), 3                    # 3. the table's archaic base
    return parser_lemma, 4                       # 4.


# Calibration (m23): must-find word swaps get their own word; must-not: inflection swaps and
# untouched forms keep the parser's lemma. Asserted by calibrate_own_lemma() (write_conllu runs it).
OWN_LEMMA_CASES = [
    ("wherefore", "so", "wherefore"), ("Yea", "yes", "yea"), ("notwithstanding", "despite", "notwithstanding"),
    ("howbeit", "however", "howbeit"), ("tarry", "stay", "tarry"), ("tarried", "stay", "tarry"),
    ("smote", "strike", "smite"), ("afflictions", "hardship", "affliction"), ("abhorreth", "abhor", "abhor"),
    ("saith", "say", "say"), ("hath", "have", "have"), ("hast", "have", "have"), ("art", "be", "be"),
    ("spake", "speak", "speak"), ("came", "come", "come"), ("liveth", "live", "live"),
]


def calibrate_own_lemma():
    bad = [(f, l, want, own_lemma(f, l)) for f, l, want in OWN_LEMMA_CASES if own_lemma(f, l) != want]
    if bad:
        raise AssertionError(f"own_lemma calibration failed (form, parser lemma, want, got): {bad}")
    return len(OWN_LEMMA_CASES)


_ARCH = re.compile(r"(eth|est)$", re.I)


def gaps(words):
    """Given an iterable of corpus word-forms, return the -eth/-est forms that the
    lexicon does NOT cover (handled only by the morphological fallback) — the
    feedback list for extending the swap lexicon's modern-mode coverage."""
    out = {}
    for w in words:
        lw = w.lower()
        if (len(lw) >= 5 and lw not in NONVERB and _ARCH.search(lw)
                and lw not in _MAP):
            out[lw] = out.get(lw, 0) + 1
    return out
