"""The frame join for the checkers: the outer bound and the fronted-frame classes, mirrored from the engine.

Canon (atu-method 1-method/framework.md), quoted verbatim:
  - w101 (a), FW-KEEP-JD: "A fronted conditional, causal, concessive or proportional clause joins its main
    clause by default, as a temporal one does" ... "No content release applies, and below the outer bound
    length never releases it; past the bound, w103 (d) keeps the frame with its main clause, so protasis and
    apodosis are never split."
  - w100 (a): "after BoFM's *And it came to pass*, or its future form *And it shall come to pass* (...), the
    formula keeps its clause on its line (a73) and any circumstance, phrase or clause, joins the main clause it
    introduces by default"
  - w106 (f): "(1) **every fronted temporal clause joins its main clause below the outer bound, given or new**,
    a join-default"
  - w139 (a), FW-KEEP-JD: "**A fronted purpose clause joins its main clause too**"

The checkers' rule (validate_rule_06_ud, validate_rule_28_ud, validate_rule_28_speech_act_after_frame): below
the outer bound, a fronted frame - or a circumstance after the formula - JOINED to its main clause on one line
is not a violation; a frame left alone on its line, where the joined line would be within the bound, is one
(the join-default it breaks). Past the bound each validator keeps its existing behaviour.

The bound is the engine's, mirrored EXACTLY from 5-machinery/scripts/seam_sim.py (not imported: that module
is the whole engine and loads data at import), as validate_rule_17_ud mirrors SPEECH_VERBS: within_bound,
line_syllables, frame_words, frame_len, syllables, _syl_fallback, W102_SYL and _FRAME_LEAD. `engine_check()`
reads seam_sim.py's source and fails if any of them drifts (function bodies compared as ASTs, docstrings
left out). frame_len's FRAME_FUTURE test (`_future_on()`) is read as on: seam_sim.py holds the retired switch
as FRAME_FUTURE = True and the published band is the read-aloud ("oral") band, which FRAME_FUTURE_HELD (all
"silent") never holds; engine_check() asserts all three.

Syllables need the CMU dictionary (`pronouncing`, as the engine). It lives in the repo's .venv; under `py -3`
(the pre-commit hook) the nearest ancestor .venv's site-packages is appended to sys.path (after the system
packages, so nothing else is shadowed). Without it engine_check() fails and the checkers print no count (no
silent fallback count).
"""
from __future__ import annotations

import ast
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve()
ENGINE = _HERE.parents[2] / "scripts" / "seam_sim.py"
EDITION_FLAGS = _HERE.parents[2] / "scripts" / "edition-flags.json"


def _pronouncing_path():
    """Make `import pronouncing` work under `py -3`: append the nearest ancestor .venv's site-packages if needed.
    Returns whether it is importable (syllables() raises ImportError otherwise - no silent fallback count)."""
    try:
        import pronouncing  # noqa: F401
        return True
    except ImportError:
        pass
    for p in _HERE.parents:
        sp = p / ".venv" / "Lib" / "site-packages"
        if (sp / "pronouncing").is_dir():
            sys.path.append(str(sp))
            try:
                import pronouncing  # noqa: F401,F811
                return True
            except ImportError:
                return False
    return False


PRONOUNCING_OK = _pronouncing_path()


# ---------------------------------------------------------------------------------------------------------------
# Mirrored EXACTLY from seam_sim.py (engine_check compares each)
# ---------------------------------------------------------------------------------------------------------------
_FRAME_LEAD = ("and", "but", "now", "thus")
W102_SYL = int(os.environ.get("SEAM_W102_SYL", "35"))
W102_FALLBACK = Counter()
W102_MULTI = {}           # words the CMU lists with more than one syllable count (first-listed taken)
_SYL_CACHE = {}


def _future_on():
    """seam_sim's SEAM_FRAME_FUTURE test, for the published (oral) band: on (engine_check asserts why)."""
    return True


def frame_len(ws):
    if ws[:4] == ["it", "came", "to", "pass"]:
        return 4
    if _future_on() and len(ws) >= 5 and ws[0] == "it" and ws[1] in ("shall", "will") and ws[2:5] == ["come", "to", "pass"]:
        return 5
    return 0


def _syl_fallback(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 0
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee", "ye")) and n > 1:
        n -= 1                                     # silent final e ("wherefore")
    if w.endswith("ed") and not w.endswith(("ted", "ded")) and n > 1:
        n -= 1                                     # -ed after a non-t/d ("called")
    if re.match(r"(where|there|here)[a-z]", w):
        n -= 1                                     # the silent e of where- / there- / here- compounds
    if re.search(r"[aeiouy](eth|est)$", w):
        n += 1                                     # a vowel + -eth / -est is its own syllable
    elif w.endswith("es") and not re.search(r"(s|x|z|ch|sh|ce|ge)es$", w) and n > 1:
        n -= 1
    return max(n, 1)


def syllables(word):
    w = re.sub(r"[^A-Za-z']", "", word).lower().strip("'")
    if not w:
        return 0
    if w in _SYL_CACHE:
        return _SYL_CACHE[w]
    import pronouncing
    ph = pronouncing.phones_for_word(w)
    if ph:
        n = pronouncing.syllable_count(ph[0])
        alt = {pronouncing.syllable_count(x) for x in ph}
        if len(alt) > 1:
            W102_MULTI[w] = sorted(alt)
    else:
        n = _syl_fallback(w); W102_FALLBACK[w] += 1
    _SYL_CACHE[w] = n
    return n


def line_syllables(words):
    words = [w for w in words if re.sub(r"[^A-Za-z]", "", w)]
    k = frame_words(words)
    return sum(syllables(w) for x in words[k:] for w in re.split(r"[-–—]+", x) if w)


def frame_words(words):
    k = 0
    while k < len(words) and words[k].lower() in _FRAME_LEAD:
        k += 1
    m = frame_len([w.lower() for w in words[k:k + 5]])
    if m:
        return k + m
    return 0


def within_bound(words):
    return line_syllables([x for x in words if re.sub(r"[^A-Za-z]", "", x)]) <= W102_SYL


_MIRRORED = ("frame_len", "_syl_fallback", "syllables", "line_syllables", "frame_words", "within_bound")


# ---------------------------------------------------------------------------------------------------------------
# The fronted-frame classes the canon joins (ours: the subordinator lists; engine_check holds them to the
# engine's own _FJ_MARK / _FJ_NOT, so a checker never exempts a frame the engine does not join)
# ---------------------------------------------------------------------------------------------------------------
# temporal (w106 (f)), conditional / causal / concessive (w101 (a)), purpose (w139 (a)); "as" as the engine reads
# it (_FJ_MARK "as": a fronted as-clause is temporal, w106 (f), a reason, a15, or the proportional as ... so,
# w101 (a); 120e969's engine joins it - Alma 10:7 "As I was journeying ..., behold an angel ... said:")
JOIN_MARKS = {"when": "temporal", "whenever": "temporal", "whensoever": "temporal", "while": "temporal",
              "whilst": "temporal", "after": "temporal", "before": "temporal", "until": "temporal", "till": "temporal",
              "ere": "temporal", "if": "conditional", "inasmuch": "conditional", "because": "causal",
              "though": "concessive", "although": "concessive", "notwithstanding": "concessive", "lest": "purpose",
              "as": "as"}
# not ruled (FW-KEEP-JD: "Other fronted clause types (*where*, *save*, *since*) are not ruled") - never exempt,
# except after the formula (w100 (a): any circumstance)
NOT_RULED = {"since", "except", "save", "where", "whereas", "unless"}


# seam_sim.py's subordinator lists, mirrored EXACTLY (engine_check): frame_kind reads a frame's LEFTMOST
# mark / advmod dependent found in either ("as though" is "as", "for because" is "for")
_FJ_MARK = {"when": "temporal", "whenever": "temporal", "whensoever": "temporal", "while": "temporal", "whilst": "temporal",
            "after": "temporal", "before": "temporal", "until": "temporal", "till": "temporal", "ere": "temporal",
            "as": "as", "if": "conditional", "inasmuch": "conditional", "because": "causal",
            "though": "concessive", "although": "concessive", "notwithstanding": "concessive", "albeit": "concessive",
            "whether": "whether", "lest": "purpose", "to": "purpose"}
_FJ_NOT = {"since", "where", "whereas", "wheresoever", "whither", "whithersoever", "save", "except", "unless", "insomuch",
           "for", "by", "without", "instead", "that"}


def join_kind(mark_lemma):
    """The frame type a fronted clause with this subordinator joins under, else None."""
    return JOIN_MARKS.get((mark_lemma or "").lower())


def frame_join_kind(sent, head):
    """The frame type the frame headed by `head` joins under, read as seam_sim.py's frame_kind reads it: its LEFTMOST
    mark / advmod dependent before the head whose form is in _FJ_MARK or _FJ_NOT; that word in JOIN_MARKS, else None
    (the not-ruled since / except / unless / save are left out, as 120e969's engine leaves them, w181 pending)."""
    subs = sorted((t for t in sent.tokens if t.head == head.id and t.id < head.id
                   and (t.deprel or "").split(":")[0] in ("mark", "advmod")
                   and (t.form or "").lower() in (set(_FJ_MARK) | _FJ_NOT)), key=lambda t: t.id)
    marks = {(t.form or "").lower() for t in sent.tokens if t.head == head.id and (t.deprel or "") == "mark"}
    if "as" in marks and marks & {"if", "though"}:
        return None      # "as if" / "as though" is manner, no frame (seam_sim.py _adverbial_unit: "I spake / as though I had authority")
    return join_kind(subs[0].form) if subs else None


def formula_circumstance(line, first_form):
    """w100 (a), as 120e969's engine reaches it ("w100 (a) reaches only the formula's own circumstance"): does the
    line open with the formula (frame_words), an optional "that", and then the frame's first word `first_form`?"""
    ws = [w for w in (re.sub(r"[^A-Za-z]", "", x).lower() for x in line.split()) if w]
    k = frame_words(ws)
    if not k:
        return False
    if k < len(ws) and ws[k] == "that":
        k += 1
    return k < len(ws) and ws[k] == re.sub(r"[^A-Za-z]", "", first_form or "").lower()


# ---------------------------------------------------------------------------------------------------------------
# The whole frame and what stands inside it (the coordinator's fixes 1 and 2 on bcf5125, atu-method's read)
# ---------------------------------------------------------------------------------------------------------------
# A clause hanging on the host (the frame's main clause) - its deprel base. Between a frame and its host, such a
# piece is INTERPOSED: a parenthetical, a speech tag, another clause (1 Ne 19:14 "saith the prophet"; 3 Ne 23:6's
# "he said unto them again" between its when- and after-frames). advcl is not listed: the host's advcls before it
# are frames of the same stack, part of the frame (Alma 20:26's two when-clauses).
INTERPOSED_RELS = {"parataxis", "ccomp", "csubj", "conj", "acl", "list", "dislocated", "xcomp", "appos", "vocative"}


def _base(rel):
    return (rel or "").split(":")[0]


def frame_block(sent, frame_head, host):
    """The WHOLE frame: the frame's subtree plus every other advcl of the host that stands before the host (a stacked
    frame), punctuation left out. Returns the token ids."""
    heads = [frame_head] + [a for a in sent.dependents_of(host, deprel="advcl") if a.id < host.id and a.id != frame_head.id]
    return {t.id for h in heads for t in sent.subtree(h) if t.upos != "PUNCT"}


def interposed(sent, F, host):
    """The pieces interposed inside or after the frame, before its host: each token between the frame's first word
    and the host that is not the frame's, walked up to the host - the host's child it hangs from has a clause relation
    (INTERPOSED_RELS), or the walk reaches the root without meeting the host (attached outside the frame-main-clause
    chain). Returns [(form of that child, its deprel)]."""
    by = {t.id: t for t in sent.tokens}
    out = []
    for t in sent.tokens:
        if t.upos == "PUNCT" or t.id in F or not (min(F) < t.id < host.id):
            continue
        x = t
        while x.head not in (host.id, 0) and x.head in by and x.id not in F:
            x = by[x.head]
        if x.id in F:
            continue
        if x.head == 0 and x.id != host.id:
            out.append((x.form, "outside the chain"))
        elif x.head == host.id and _base(x.deprel) in INTERPOSED_RELS:
            out.append((x.form, x.deprel))
    seen, uniq = set(), []
    for o in out:
        if o not in seen:
            seen.add(o); uniq.append(o)
    return uniq


def frame_analysis(sent, frame_head, host, line_map, v2_path):
    """The frame join measured on the WHOLE frame plus its first main clause (the host): every line of the frame
    (stacked or multi-line) and the host's line joined, counted with within_bound. Returns None when a token cannot
    be placed or the span crosses a verse; else {lo, hi, one_line, joined, within, syllables, interposed}."""
    F = frame_block(sent, frame_head, host)
    if not F:
        return None
    lines = [line_map.get((sent.sent_id, i)) for i in F]
    host_line = line_map.get((sent.sent_id, host.id))
    if any(n is None for n in lines) or host_line is None:
        return None
    lo, hi = min(lines + [host_line]), max(lines + [host_line])
    joined = joined_span(v2_path, lo, hi)
    if joined is None:
        return None
    return {"lo": lo, "hi": hi, "one_line": lo == hi, "joined": joined, "within": within_bound(joined.split()),
            "syllables": line_syllables(joined.split()), "interposed": interposed(sent, F, host) if lo != hi else []}


def classify(a):
    """joined-within / joined-past / interposed / split-within / split-past (None: no analysis)."""
    if a is None:
        return None
    if a["one_line"]:
        return "joined-within" if a["within"] else "joined-past"
    if a["interposed"]:
        return "interposed"
    return "split-within" if a["within"] else "split-past"


REVIEW_BUCKET = "FRAME-REVIEW-EXEMPT"   # review, not a violation (EXEMPT: a PASS-type bucket for violation_diff)
REVIEW_WHY = {"split-past": "past the bound - w103 (d), FW-SIZE-OUTER: review, layout kept",
              "interposed": "an interposed piece - no frame split; review"}

# A record whose finding is a known parse misattachment: still counted (the count stays honest), tagged so the
# reader knows where it is owned. (book, verse) -> owner
PARSE_KNOWN = {("alma", "32:13"): "FJ_WRONG_MAIN_CLAUSE (atu-method 2-evidence/bofm-gates-2026-12-05.md: "
                                  "'Alma 32:13 is joined across *; for*'; the because-clause hangs on 'seeketh'); lever-2 queue"}


def parse_known_tag(book, verse):
    """' [PARSE-KNOWN: <class>]' for a known misparse, else ''."""
    own = PARSE_KNOWN.get((book, verse))
    return f" [PARSE-KNOWN: {own.split(' ')[0]}]" if own else ""


def after_formula(words):
    """w100 (a): do a line's words open with the formula - the engine's frame_words ("And it came to pass" / its
    future form after any and / but / now / thus)? Punctuation is stripped from each word first, so "And now, it
    came to pass" counts (ours: the engine's frame_words, used for the bound, reads "now," as no lead word)."""
    ws = [re.sub(r"[^A-Za-z]", "", w).lower() for w in words]
    return frame_words([w for w in ws if w]) > 0


_VERSE_LINE = re.compile(r"^\s*\d+:\d+\s*$")
_LINES_CACHE: dict = {}


def file_lines(path):
    """The file's lines (cached); line n of a line map is file_lines(path)[n - 1]."""
    key = str(path)
    if key not in _LINES_CACHE:
        _LINES_CACHE[key] = Path(path).read_text(encoding="utf-8").splitlines()
    return _LINES_CACHE[key]


def joined_span(path, lo, hi):
    """The text of lines lo..hi (1-based, inclusive) joined into one line - the line the frame join would make -
    or None when the span crosses a verse number or a blank line (no join across a verse)."""
    L = file_lines(path)
    if not 1 <= lo <= hi <= len(L):
        return None
    span = L[lo - 1:hi]
    if any(not x.strip() or _VERSE_LINE.match(x) for x in span):
        return None
    return " ".join(x.strip() for x in span)


def plant_verse(lines, verse, new_lines):
    """Return lines with the body of `verse` ("26:10") replaced by new_lines (a calibration plant), else None."""
    try:
        i = lines.index(verse)
    except ValueError:
        return None
    j = i + 1
    while j < len(lines) and lines[j].strip() and not _VERSE_LINE.match(lines[j]):
        j += 1
    return lines[:i + 1] + list(new_lines) + lines[j:]


def plant_body(path, verse, body, td, tag):
    """Write a copy of the v5 file at `path` with `verse`'s body replaced by `body` into td; returns the new path."""
    planted = plant_verse(Path(path).read_text(encoding="utf-8").splitlines(), verse, body)
    if planted is None:
        return None
    p = Path(td) / f"{tag}-{Path(path).name}"
    p.write_text("\n".join(planted) + "\n", encoding="utf-8")
    return p


def plant_first_line(lines, verse, new_lines):
    """Return lines with the FIRST line of `verse` replaced by new_lines (the rest of the verse kept), else None."""
    try:
        i = lines.index(verse)
    except ValueError:
        return None
    if i + 1 >= len(lines) or not lines[i + 1].strip() or _VERSE_LINE.match(lines[i + 1]):
        return None
    return lines[:i + 1] + list(new_lines) + lines[i + 2:]


def verse_body(lines, verse):
    """The lines of `verse` ("26:10") in a v5 file's lines, else None."""
    try:
        i = lines.index(verse)
    except ValueError:
        return None
    j = i + 1
    while j < len(lines) and lines[j].strip() and not _VERSE_LINE.match(lines[j]):
        j += 1
    return lines[i + 1:j]


def verse_of_line(path, n):
    """The verse ("26:10") line n of the file sits in."""
    L = file_lines(path)
    for i in range(min(n, len(L)) - 1, -1, -1):
        if _VERSE_LINE.match(L[i]):
            return L[i].strip()
    return None


def default_paths(book_id):
    """The PUBLISHED text and the DEFAULT parse of a book, whatever BOFM_PUBLISHED_DIR / BOFM_CONLLU_DIR say: the
    calibration plants its cases in the committed edition, so a run pointed at another text calibrates the same."""
    from validators.parsing.line_mapping import DEFAULT_CONLLU_DIR, DEFAULT_V2_DIR, _conllu_for, _v2_for
    return _v2_for(DEFAULT_V2_DIR, book_id), _conllu_for(DEFAULT_CONLLU_DIR, book_id)


def _fn_ast(tree, name):
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                    and isinstance(body[0].value.value, str):
                body = body[1:]
            return ast.dump(ast.Module(body=body, type_ignores=[]))
    return None


def _literal(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id == name:
            return node.value
    return None


def engine_check():
    """Each mirror against seam_sim.py's source; returns [(check, ok, detail)]."""
    eng = ast.parse(ENGINE.read_text(encoding="utf-8"))
    mine = ast.parse(_HERE.read_text(encoding="utf-8"))
    out = [("the CMU dictionary (`pronouncing`) importable", PRONOUNCING_OK, "")]
    if not PRONOUNCING_OK:
        return out
    for fn in _MIRRORED:
        a, b = _fn_ast(eng, fn), _fn_ast(mine, fn)
        out.append((f"{fn} body == seam_sim.py's", a is not None and a == b, "" if a == b else "drifted"))
    lead = _literal(eng, "_FRAME_LEAD")
    ok = lead is not None and ast.literal_eval(lead) == _FRAME_LEAD
    out.append(("_FRAME_LEAD == seam_sim.py's", ok, "" if ok else f"engine {ast.dump(lead) if lead else None}"))
    syl = _literal(eng, "W102_SYL")
    dflt = [c.value for c in ast.walk(syl) if isinstance(c, ast.Constant) and isinstance(c.value, str)
            and c.value.isdigit()] if syl is not None else []
    ok = dflt == ["35"] and W102_SYL == 35
    out.append(("W102_SYL default 35 == seam_sim.py's (SEAM_W102_SYL unset)", ok, f"engine {dflt}, mirror {W102_SYL}"))
    # FRAME_FUTURE and FRAME_JOIN are retired switches (release train l.34): the engine holds them as True constants
    flags = json.loads(EDITION_FLAGS.read_text(encoding="utf-8"))
    fl = flags.get("flags", flags)
    ff, fj = _literal(eng, "FRAME_FUTURE"), _literal(eng, "FRAME_JOIN")
    ff_v = ff.value if isinstance(ff, ast.Constant) else None
    fj_v = fj.value if isinstance(fj, ast.Constant) else None
    ok = ff_v is True and fj_v is True and fl.get("SEAM_W102_SYL", "35") == "35"
    out.append(("seam_sim.py: FRAME_FUTURE = True, FRAME_JOIN = True (retired); edition-flags.json: SEAM_W102_SYL unset", ok,
                f"FRAME_FUTURE={ff_v}, FRAME_JOIN={fj_v}, W102_SYL={fl.get('SEAM_W102_SYL')}"))
    held = _literal(eng, "FRAME_FUTURE_HELD")
    held_v = ast.literal_eval(held) if held is not None else None
    ok = held_v is not None and all(band != "oral" for _v, band in held_v)
    out.append(("FRAME_FUTURE_HELD holds nothing in the oral (published) band", ok, f"{held_v}"))
    fj = _literal(eng, "_FJ_MARK")
    fjn = _literal(eng, "_FJ_NOT")
    fj_v = ast.literal_eval(fj) if fj is not None else {}
    fjn_v = ast.literal_eval(fjn) if fjn is not None else set()
    ok = fj_v == _FJ_MARK and fjn_v == _FJ_NOT
    out.append(("_FJ_MARK / _FJ_NOT == seam_sim.py's", ok, "" if ok else "drifted"))
    ok = all(fj_v.get(m) == k for m, k in JOIN_MARKS.items())
    out.append(("JOIN_MARKS each in seam_sim.py's _FJ_MARK with the same frame type", ok,
                "" if ok else f"differ: {[(m, k, fj_v.get(m)) for m, k in JOIN_MARKS.items() if fj_v.get(m) != k]}"))
    ok = all(m in fjn_v or m not in fj_v for m in NOT_RULED) and not (set(JOIN_MARKS) & fjn_v)
    out.append(("NOT_RULED never joined by the engine (_FJ_NOT); no JOIN_MARK in _FJ_NOT", ok, ""))
    # the engine's own bound calibrations (seam_sim.py, SEAM_SYLLABLE_BOUND): Mosiah 18:10's line counts 35
    n = line_syllables("what have you against being baptized in the name of the Lord, as a witness before him that ye "
                       "have entered into a covenant with him,".split())
    out.append(("Mosiah 18:10's line counts 35 and is within (seam_sim.py's own calibration)",
                n == 35 and within_bound("what have you against being baptized in the name of the Lord, as a witness "
                                         "before him that ye have entered into a covenant with him,".split()), f"{n}"))
    return out
