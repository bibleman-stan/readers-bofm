"""The private Earliest Text (ET) parse: the restored readings, parsed the way the live parse is made (atu-method m141).

m141 (Stan 2026-12-06): "not to put the entire skousen dataset in the clear, but to create a non-public copy of the UD so
that, if a restored reading is superior for ATU reading, we'll adopt with an asterisk on bofm-reader.com". Design and
atu-method's section 7.3 audit (PASS with amendments A1-A4, answers Q1-Q7): 2-evidence/et-parse-design-2026-12-06.md.

What it builds. For each verse with a STRUCTURAL row in atu-nlp-wiki's alignment of Skousen's The Book of Mormon: The
Earliest Text (Yale 2009) against the LDS 1981 text (et_layer.py reads the same rows; 642 rows in 568 verses):
  - "et":   the LDS verse with that verse's structural rows spliced in (Q1 / D1), parsed;
  - "lds":  the LDS verse unchanged (the twin), parsed in the SAME batch, so ET vs twin isolates the wording;
  - "rows": for a verse with more than one structural row (61 verses), the LDS verse with each row alone, parsed.
Parsing is bofm_generate._build_parses (Stanza: tokenizer, archaic_normalize, pre-tokenized pos / lemma / depparse), raw,
as v0-cache stores it. The load chain (load_verse()) carries, by LDS character POSITION through the exact offset map and
under Q2's rule (a)-(d): the fold delta (v0-cache minus the raw twin: the corrections folded into v0-cache that no overlay
file lists), then parse_repair.repair, then the audited tokens, then a61; then the LDS verse's register (Q4). The twin
COLUMN is the engine's own LDS verse (v0-cache, repair, audited, a61). C6's identity check proves the chain: the raw
twin through it rebuilds the engine's LDS verse wherever the sentence split matches.

Where it goes. private/substrate/et-parse/, one file per book: gitignored, and through the private/ junction
physically in Dropbox bom-reader-private (m141 (1); the wiki's README line 3 names this place as its one exception).
C10, the leak guard, refuses any other place and runs git check-ignore on every file it writes. This script holds no
ET wording: the must-find checks the ET side by a hash (et_layer.MUST_FIND_ET_SHA1).

Calibration (m23), every build; C9 on every load:
  C1 join         every token's form equals its text slice; every unchanged stretch of the map equals its LDS slice
  C2a round trip  the ET words equal the LDS words with the structural rows spliced by TOKEN index (a second construction)
  C2b round trip  the LDS words with ALL rows equal et-verses.tsv's earliest_text (apostrophes normalized)
  C3 must-find    2 Ne 5:17: both restored predicates head a finite clause (that-mark + nsubj + aux, no 'to')
  C4 must-not     the verse keys are exactly the structural verses (1 Ne 1:2 and every non-structural verse absent)
  C5 drift        each twin's raw parse equals v0-cache's raw parse (a count; a drifted verse is flagged, not fatal)
  C6 overlays     every audited / a61 entry in these verses is carried or dropped with a reason; carried + dropped = all
  C7 restorations Alma 39:11 and Ether 1:43 (v0-skousen-restorations verses): the restoration's words in the ET text?
  C8 seams        splice-seam counts by kind, and every case change (Q3) listed
  C9 staleness    each verse's source hash equals a recomputation from the current rows (on load: a stale verse refused)
  C10 leak guard  the folder resolves under the Dropbox bom-reader-private target, outside the repo; check-ignore passes;
                  and A2's leak check: no tracked path or file names a parse file, no other tracked script reads it

Usage (repo .venv, PYTHONPATH=atu-method):
  et_parse.py build [--jobs 4] [--book <slug>]     parse and write (fan-out: one process per book), then calibrate
  et_parse.py calibrate                            C1-C10 on the files as they stand (no parsing)
  et_parse.py leak-check                           A2's health check alone (tracked paths and content)
"""
import argparse, csv, hashlib, json, os, re, subprocess, sys, time
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(REPO / "5-machinery"))
import et_layer as E  # noqa: E402  the wiki's rows, the LDS verses, the hash; reads only

OUT_DIR = Path(os.environ.get("ATU_ET_PARSE_DIR") or REPO / "private" / "substrate" / "et-parse")
PRIVATE_TARGET = Path.home() / "Dropbox" / "bom-reader-private"      # m141 (1): the private/ junction's target
CACHE_DIR = REPO / "data" / "parses" / "v0-cache"
AUDITED_FILE = REPO / "data" / "parses" / "audited-tokens.json"
A61_FILE = REPO / "data" / "text-files" / "v3-adjudication" / "a61-parse-overlay.json"
RESTORATIONS = REPO / "data" / "text-files" / "v0-skousen-restorations.json"
ID, HEAD, DEPREL, UPOS, LEMMA, FORM, START, END = range(8)
PUNCT_JOIN = ",;:.!?"
FORMAT = 1


# ---------------------------------------------------------------------------------------------------------- rows

_LDS = None


def lds_verses():
    """et_layer's LDS verse texts, read once per process"""
    global _LDS
    if _LDS is None:
        _LDS = E._lds_verses()
    return _LDS


def _key(ref):
    m = E._REF.match(ref)
    return E.BOOKS[m.group(1)], f"{m.group(2)}:{m.group(3)}"


def rows_by_verse(structural_only=True):
    """{(book, "c:v"): [row, ...]} in text order."""
    out = defaultdict(list)
    for r in E._rows():
        if structural_only and r["structural"] != "yes":
            continue
        out[_key(r["ref"])].append(r)
    for k in out:
        out[k].sort(key=lambda r: (int(r["lds_char_start"]), int(r["lds_char_end"])))
    return dict(out)


def _src_hash(text, rows):
    blob = json.dumps([text] + [[r["variant_id"], r["op"], r["lds_char_start"], r["lds_char_end"], r["et_words"]]
                                for r in rows], ensure_ascii=False)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:12]


def words(s):
    return [w.lower().replace("’", "'") for w in E._WORD.findall(s.replace("-", " "))]


# ---------------------------------------------------------------------------------------------------------- splice

def splice(text, rows, first_tok=None):
    """The LDS verse `text` with `rows` spliced in by character offset.
    -> {"text", "map": [[es, ee, ls, le]] unchanged stretches, "segs": [[es, ee, ls, le, vid, op]], "seams": [kind, ...],
        "case": [[pos, kind]]}
    Rows carry no punctuation (the alignment ignores it): LDS punctuation is kept, none is invented. Spaces at a joint are
    made single; a delete before punctuation drops the space before it. Q3 (atu-method): a displaced verse-initial LDS
    capital is lowercased unless the LDS parse tags it PROPN or it is "I"; ET words that now open the verse are
    capitalized; N3 (atu-method): so is a word a delete newly exposes at the verse start. Case changes keep every length,
    so the map stays exact."""
    pieces, cur = [], 0
    for r in rows:
        cs, ce = int(r["lds_char_start"]), int(r["lds_char_end"])
        if r["op"] == "insert":
            ce = cs
        assert cs >= cur, f"overlapping rows in a verse: {r['variant_id']}"
        pieces.append({"k": "lds", "t": text[cur:cs], "ls": cur, "le": cs})
        pieces.append({"k": "row", "t": "" if r["op"] == "delete" else r["et_words"], "ls": cs, "le": ce,
                       "vid": r["variant_id"], "op": r["op"]})
        cur = ce
    pieces.append({"k": "lds", "t": text[cur:], "ls": cur, "le": len(text)})
    seams = []
    # a delete's joint
    for i, p in enumerate(pieces):
        if p["k"] != "row" or p["op"] != "delete":
            continue
        prev = next((q for q in reversed(pieces[:i]) if q["t"]), None)
        nxt = next((q for q in pieces[i + 1:] if q["t"]), None)
        pc, nc = (prev["t"][-1] if prev else None), (nxt["t"][0] if nxt else None)
        if nc == " " and (pc is None or pc == " ") and nxt["k"] == "lds":
            nxt["t"], nxt["ls"] = nxt["t"][1:], nxt["ls"] + 1
            seams.append("delete: doubled space removed" if pc else "delete at verse start")
        elif nc is not None and nc in PUNCT_JOIN and pc == " " and prev["k"] == "lds":
            prev["t"], prev["le"] = prev["t"][:-1], prev["le"] - 1
            seams.append("delete before punctuation: space dropped")
        elif nc is None and pc == " " and prev["k"] == "lds":
            prev["t"], prev["le"] = prev["t"][:-1], prev["le"] - 1
            seams.append("delete at verse end")
    out, mp, segs, need_space = "", [], [], False
    for p in pieces:
        if p["k"] == "row":
            if p["t"]:
                if p["op"] == "insert":
                    seams.append(_insert_seam(out))
                if out and out[-1] not in " -—":
                    out += " "
                es = len(out); out += p["t"]
                segs.append([es, len(out), p["ls"], p["le"], p["vid"], p["op"]])
                need_space = True
                if p["op"] == "replace" and p["ls"] == 0:
                    seams.append("replace at verse start")
            else:
                segs.append([len(out), len(out), p["ls"], p["le"], p["vid"], p["op"]])
            continue
        t = p["t"]
        if not t:
            continue
        if need_space and t[0].isalnum():
            out += " "
        es = len(out); out += t
        mp.append([es, len(out), p["ls"], p["le"]])
        need_space = False
    if rows and int(rows[-1]["lds_char_start"]) >= len(text) and rows[-1]["op"] == "insert":
        seams.append("insert at verse end")
    case = []
    chars = list(out)
    first = next((i for i, ch in enumerate(chars) if ch.isalpha()), None)
    if first is not None:
        in_seg = next((s for s in segs if s[0] <= first < s[1]), None)
        if in_seg is not None and chars[first].islower():
            chars[first] = chars[first].upper(); case.append([first, f"ET words open the verse ({in_seg[5]}): capitalized"])
        elif in_seg is None and chars[first].islower() and any(s[5] == "delete" and s[0] == 0 for s in segs):
            # atu-method on N3: a word a delete newly exposes at the verse start is capitalized, like an opening insert
            chars[first] = chars[first].upper(); case.append([first, "word exposed at verse start by a delete: capitalized (N3)"])
    # the LDS verse-initial word, displaced by ET words now before it
    if first_tok is not None and first_tok[START] == 0:
        st = next((m for m in mp if m[2] <= 0 < m[3] or (m[2] == 0 and m[3] > 0)), None)
        if st is not None and st[0] > 0 and any(s[0] < st[0] and s[1] > s[0] for s in segs):
            pos = st[0]
            if chars[pos].isupper() and first_tok[UPOS] != "PROPN" and first_tok[FORM] != "I":
                chars[pos] = chars[pos].lower(); case.append([pos, "displaced verse-initial LDS capital: lowercased"])
            elif chars[pos].isupper():
                case.append([pos, f"displaced verse-initial LDS capital kept ({'I' if first_tok[FORM] == 'I' else 'PROPN'})"])
    return {"text": "".join(chars), "map": mp, "segs": segs, "seams": seams, "case": case}


def _insert_seam(out):
    """C8's kind for an insert placed after the text `out`"""
    prev = out.rstrip(" ")
    if not prev:
        return "insert at verse start"
    ch = prev[-1]
    if ch in "-—":
        return "insert after a dash"
    if ch in ",;":
        return "insert after , or ;"
    if ch in ".?!:":
        return "insert after . ? ! :"
    return "insert after a word"


def splice_by_token(lds_text, rows):
    """C2a's second construction: the LDS word list with the rows spliced by token index."""
    w = words(lds_text)
    for r in sorted(rows, key=lambda r: -int(r["lds_token_start"])):
        w[int(r["lds_token_start"]):int(r["lds_token_end"])] = words(r["et_words"])
    return w


# ---------------------------------------------------------------------------------------------------------- C10

def guard(out_dir=None, files=()):
    """C10, the leak guard: refuse unless the folder is inside the repo's private/ (so git check-ignore applies),
    resolves through the junction to Dropbox bom-reader-private (outside every repo), and every file is git-ignored."""
    d = Path(os.path.abspath(out_dir or OUT_DIR))
    real = Path(os.path.realpath(d))
    target, repo_real = Path(os.path.realpath(PRIVATE_TARGET)), Path(os.path.realpath(REPO))
    problems = []
    if not d.is_relative_to(REPO / "private"):
        problems.append(f"{d} is not inside {REPO / 'private'}")
    if not real.is_relative_to(target):
        problems.append(f"{d} resolves to {real}, not under the Dropbox junction target {target}")
    if real.is_relative_to(repo_real):
        problems.append(f"{d} resolves inside the repo ({real}): a plain repo folder, not the junction")
    for f in [d / "probe.json"] + [Path(x) for x in files]:
        rel = os.path.relpath(os.path.abspath(f), REPO).replace("\\", "/")
        r = subprocess.run(["git", "check-ignore", "-q", rel], cwd=REPO, capture_output=True)
        if r.returncode != 0:
            problems.append(f"git check-ignore does not ignore {rel}")
    if problems:
        raise SystemExit("C10 leak guard REFUSED:\n  " + "\n  ".join(problems))
    return real


# ---------------------------------------------------------------------------------------------------------- A2 leak check

# The health check A2 asks for: fails if any tracked path, or any tracked file's content, names one of the parse's .json
# files, or if a tracked .py other than this script and et_seam.py names the folder or imports either (nothing in the
# build or publish may read the parse). Run by `et_parse.py leak-check`, inside C10 on every build and calibration, and by
# et_seam.py at start. Built from pieces so this file never names a parse file itself.
LEAK_FOLDER = "et-" + "parse"
LEAK_NAMED = re.compile(re.escape(LEAK_FOLDER) + r"/[^\s`'\")\]]*\.json")
LEAK_READER = re.compile(re.escape(LEAK_FOLDER) + r"|\b(?:import|from)\s+et_(?:parse|seam)\b")
LEAK_ALLOWED = {"5-machinery/scripts/et_parse.py", "5-machinery/scripts/et_seam.py"}


def leaks(paths, read):
    """[(kind, path, detail)]: PATH (a tracked .json in an et-parse folder), NAMED (content naming one), READER"""
    out = []
    for p in paths:
        if p.endswith(".json") and LEAK_FOLDER in p.split("/")[:-1]:
            out.append(("PATH", p, "a tracked file inside an et-parse folder"))
        try:
            text = read(p)
        except (OSError, UnicodeDecodeError):
            continue
        for m in LEAK_NAMED.finditer(text):
            out.append(("NAMED", p, m.group(0)))
        if p.endswith(".py") and p not in LEAK_ALLOWED:
            m = LEAK_READER.search(text)
            if m:
                out.append(("READER", p, m.group(0)))
    return out


def leak_check():
    """m23 plants first (a file name NAMED, the folder alone not, an import a READER, a tracked path a PATH), then every
    tracked path and file. Raises SystemExit on a leak; returns the number of tracked paths scanned."""
    planted = {"a.md": "the parse is at private/substrate/" + LEAK_FOLDER + "/alma.json here",
               "b.md": "the folder private/substrate/" + LEAK_FOLDER + "/ alone, and calibration counts",
               "c.py": "import et_" + "parse\n", "d/" + LEAK_FOLDER + "/x.json": "{}"}
    got = {(k, p) for k, p, _d in leaks(list(planted), planted.__getitem__)}
    assert {("NAMED", "a.md"), ("READER", "c.py"), ("PATH", "d/" + LEAK_FOLDER + "/x.json")} <= got, \
        f"leak check calibration: a must-find was missed ({sorted(got)})"
    assert not {x for x in got if x[1] == "b.md"}, "leak check calibration: the folder named alone was flagged"
    r = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    paths = r.stdout.splitlines()
    found = leaks(paths, lambda p: (REPO / p).read_text(encoding="utf-8"))
    if found:
        raise SystemExit("A2 leak check FAILED:\n  " + "\n  ".join(f"{k} {p}: {d}" for k, p, d in found))
    return len(paths)


# ---------------------------------------------------------------------------------------------------------- build

def build_book(book, out_dir=None):
    """One book: splice, parse (one batched call), write <book>.json atomically. Returns its per-book report."""
    out_dir = Path(out_dir or OUT_DIR)
    guard(out_dir)
    import contextlib, io
    import bofm_generate as g
    rows = {cv: rs for (b, cv), rs in rows_by_verse().items() if b == book}
    if not rows:
        return {"book": book, "verses": 0}
    lds = lds_verses()
    cache = json.loads((CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))
    texts, entries = {}, {}
    for cv in sorted(rows, key=lambda x: tuple(int(y) for y in x.split(":"))):
        c, v = (int(x) for x in cv.split(":"))
        text, rs = lds[(book, cv)], rows[cv]
        first_tok = next((t for s in cache[cv] for t in s if t[START] == 0), None)
        sp_ = splice(text, rs, first_tok)
        e = {"rows": [r["variant_id"] for r in rs], "src": _src_hash(text, rs), "text": sp_["text"], "map": sp_["map"],
             "segs": sp_["segs"], "seams": sp_["seams"], "case": sp_["case"]}
        texts[(c, v, 0, "")] = sp_["text"]
        texts[(c, v, 1, "")] = text
        if len(rs) > 1:
            e["per_row"] = {}
            for r in rs:
                one = splice(text, [r], first_tok)
                e["per_row"][r["variant_id"]] = {"text": one["text"], "map": one["map"], "segs": one["segs"],
                                                 "seams": one["seams"], "case": one["case"]}
                texts[(c, v, 2, r["variant_id"])] = one["text"]
        entries[cv] = e
    t0 = time.time()
    with contextlib.redirect_stderr(io.StringIO()):
        parsed = g._build_parses(texts)
    for (c, v, kind, vid), sents in parsed.items():
        rowsl = [[t.as_list() for t in s] for s in sents]
        e = entries[f"{c}:{v}"]
        if kind == 0:
            e["et"] = rowsl
        elif kind == 1:
            e["lds"] = rowsl
        else:
            e["per_row"][vid]["et"] = rowsl
    import stanza
    doc = {"meta": {"format": FORMAT, "book": book, "built": time.strftime("%Y-%m-%d %H:%M"),
                    "stanza": stanza.__version__, "rows_sha": _file_sha(E.ET_DIR / "et-variants.tsv"),
                    "mode": "structural", "parse_seconds": round(time.time() - t0, 1)},
           "verses": entries}
    path = out_dir / f"{book}.json"
    tmp = out_dir / f"{book}.json.tmp"
    guard(out_dir, [path, tmp])
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)
    guard(out_dir, [path])
    return {"book": book, "verses": len(entries), "seconds": doc["meta"]["parse_seconds"]}


def _file_sha(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()[:12]


# ---------------------------------------------------------------------------------------------------------- load

_FILES = {}
_AUD = _A61 = None


def read_book(book, out_dir=None):
    """The book's file as written (raw rows), C9-checked: a stale verse is dropped from the result and listed."""
    k = (book, str(out_dir or OUT_DIR))
    if k not in _FILES:
        p = Path(out_dir or OUT_DIR) / f"{book}.json"
        doc = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"meta": {}, "verses": {}}
        lds, rows = lds_verses(), rows_by_verse()
        stale = [cv for cv, e in doc["verses"].items() if e["src"] != _src_hash(lds[(book, cv)], rows.get((book, cv), []))]
        for cv in stale:
            del doc["verses"][cv]
        doc["stale"] = stale
        _FILES[k] = doc
    return _FILES[k]


def _toks(g, rowsl):
    return [[g.Tok.from_dict(list(d)) for d in s] for s in rowsl]


def _seg_hits(pos_s, pos_e, segs, lds_side):
    """does [pos_s, pos_e) overlap a row's span? lds_side: LDS coordinates (a replace / delete span); else ET text"""
    for s in segs:
        a, b = (s[2], s[3]) if lds_side else (s[0], s[1])
        if a < pos_e and b > pos_s and b > a:
            return True
    return False


def to_et(pos, mp):
    """an LDS character offset -> its ET offset, or None inside a row's span"""
    for es, ee, ls, le in mp:
        if ls <= pos < le:
            return pos - ls + es
    return None


def to_lds(pos, mp):
    for es, ee, ls, le in mp:
        if es <= pos < ee:
            return pos - es + ls
    return None


_V0 = {}


def v0_raw(book):
    """the raw v0-cache for a book (read only, once per process)"""
    if book not in _V0:
        _V0[book] = json.loads((CACHE_DIR / f"{book}.json").read_text(encoding="utf-8"))
    return _V0[book]


def _ref_lds(g, book, cv):
    """the engine's own LDS verse, from the raw v0-cache (read only): (after repair, after repair + audited, + a61)"""
    raw = v0_raw(book)[cv]
    key = tuple(int(x) for x in cv.split(":"))
    rep = _toks(g, raw)
    g._apply_parse_repairs({key: rep})
    aud = _toks(g, raw)
    g._apply_parse_repairs({key: aud})
    _apply_audited_lds(book, cv, aud)
    full = _toks(g, raw)
    g._apply_parse_repairs({key: full})
    _apply_audited_lds(book, cv, full)
    _apply_a61_lds(book, cv, full)
    return rep, aud, full


def _audited():
    global _AUD, _A61
    if _AUD is None:
        _AUD = json.loads(AUDITED_FILE.read_text(encoding="utf-8")) if AUDITED_FILE.exists() else {}
        _A61 = json.loads(A61_FILE.read_text(encoding="utf-8"))["corrections"] if A61_FILE.exists() else []
    return _AUD, _A61


def _apply_audited_lds(book, cv, sents):
    """the audited overlay on the LDS verse, as bofm_generate._apply_audited applies it (LDS-keyed; form-checked)"""
    aud, _ = _audited()
    for sn, i, form, h, r, u in aud.get(book, {}).get(cv, []):
        if sn < len(sents):
            t = next((x for x in sents[sn] if int(x.id) == i), None)
            if t is not None and t.form == form:
                t.head, t.deprel = h, r
                if u:
                    t.upos = u


def _apply_a61_lds(book, cv, sents):
    """a61 on the LDS verse, as seam_sim.apply_a61 applies it (the audit wins on a token it sets; a mismatch is skipped
    here rather than raised - this is a display tool)"""
    aud, a61 = _audited()
    set_ = {(r[0], r[1]) for r in aud.get(book, {}).get(cv, [])}
    for c in a61:
        if c["case"] != f"{book} {cv}" or c["sent"] >= len(sents) or (c["sent"], c["id"]) in set_:
            continue
        t = next((x for x in sents[c["sent"]] if int(x.id) == c["id"]), None)
        if t is not None and t.form == c["form"]:
            t.head, t.deprel = str(c["head"]), c["deprel"]


def _pos(tok, sent):
    """a token's head as a character position in its verse (None for the root)"""
    if int(tok.head) == 0:
        return None
    h = next((x for x in sent if int(x.id) == int(tok.head)), None)
    return h.start if h is not None else -1


def _entries_from_ids(rows, ids_base, ref):
    """id-keyed corrections [(sn, id, form, head, deprel, upos)] -> position-keyed entries. ids_base: the LDS sentences
    the ids index (v0-cache's numbering); ref: the same sentences in the state the correction corrects (for (d))."""
    out = []
    for ent in rows:
        sn, i, form, h, r, u = ent
        if sn >= len(ids_base):
            out.append({"src": ent, "bad": "no such LDS sentence"}); continue
        L = next((x for x in ids_base[sn] if int(x.id) == i), None)
        if L is None or L.form != form:
            out.append({"src": ent, "bad": "entry does not match the LDS parse"}); continue
        H = None if int(h) == 0 else next((x for x in ids_base[sn] if int(x.id) == int(h)), None)
        if int(h) != 0 and H is None:
            out.append({"src": ent, "bad": "head not in the LDS sentence"}); continue
        R = next(x for x in ref[sn] if int(x.id) == i)
        out.append({"src": ent, "pos": L.start, "end": L.end, "form": L.form,
                    "head": None if H is None else H.start, "head_end": None if H is None else H.end,
                    "head_form": None if H is None else H.form, "deprel": r, "upos": u or None, "lemma": None,
                    "ref": (_pos(R, ref[sn]), R.deprel, R.upos, R.lemma)})
    return out


def _fold_delta(twin_raw, cache_raw):
    """The engine's LDS raw parse (v0-cache, which carries folded corrections) minus the raw twin (the same parser, this
    batch), token by token at equal character positions: the corrections the cache holds that no overlay file lists.
    Each is carried onto the ET parse by Q2's rule like any correction; (d)'s reference is the twin's raw value.
    atu-method's condition on N1: a delta is read only where the token is the same word on both sides - the same form at the
    same character offsets (start AND end) in the raw twin and in v0-cache - never by (sentence, id): ids shift with the
    sentence split in the split-drift verses. A token at the same offsets with another form is REFUSED and counted.
    Order (rule (e)'s "latest"): v0-cache's own token order. Returns (entries, {"no_token": n, "form_mismatch": n})."""
    tw = {(t.start, t.end): (si, t) for si, s in enumerate(twin_raw) for t in s}
    out, stats = [], {"no_token": 0, "form_mismatch": 0}
    for s in cache_raw:
        for c in s:
            hit = tw.get((c.start, c.end))
            if hit is None:
                stats["no_token"] += 1
                continue
            if hit[1].form != c.form:
                stats["form_mismatch"] += 1          # refused: not the same word on both sides
                continue
            si, t = hit
            cv_, tv_ = (_pos(c, s), c.deprel, c.upos, c.lemma), (_pos(t, twin_raw[si]), t.deprel, t.upos, t.lemma)
            if cv_ == tv_:
                continue
            H = None if cv_[0] is None else next((x for x in s if x.start == cv_[0]), None)
            out.append({"src": (c.start, c.form), "pos": c.start, "end": c.end, "form": c.form,
                        "head": cv_[0], "head_end": None if H is None else H.end, "head_form": None if H is None else H.form,
                        "deprel": c.deprel, "upos": c.upos if c.upos != t.upos else None,
                        "lemma": c.lemma if c.lemma != t.lemma else None, "ref": tv_})
    return out, stats


def acyclic(sents):
    """every token's head chain reaches the root within the sentence's length"""
    for s in sents:
        by = {int(x.id): x for x in s}
        for t in s:
            x, steps = t, 0
            while int(x.head) != 0:
                x, steps = by.get(int(x.head)), steps + 1
                if x is None or steps > len(s):
                    return False
    return True


def _carry(entries, sents, mp, segs, label):
    """Q2's rule (a)-(d), position-keyed: carry each correction onto `sents` through the offset map, or drop it.
    Returns ([carried], [(entry src, reason, lds char offset)])."""
    carried, dropped, plan = [], [], []
    et_by_start = {t.start: (si, t) for si, s in enumerate(sents) for t in s}
    for en in entries:
        if "bad" in en:
            dropped.append((en["src"], f"{label}: {en['bad']}", None)); continue
        if _seg_hits(en["pos"], en["end"], segs, True) or (en["head"] is not None and _seg_hits(en["head"], en["head_end"], segs, True)):
            dropped.append((en["src"], "(c) token or head inside a row's span", en["pos"])); continue
        p = to_et(en["pos"], mp)
        hit = et_by_start.get(p) if p is not None else None
        if hit is None or hit[1].form.lower() != en["form"].lower():
            dropped.append((en["src"], "(a) no ET token with the same form", en["pos"])); continue
        si, T = hit
        TH = None
        if en["head"] is not None:
            ph = to_et(en["head"], mp)
            hh = et_by_start.get(ph) if ph is not None else None
            if hh is None or hh[1].form.lower() != (en["head_form"] or "").lower():
                dropped.append((en["src"], "(a) the head has no ET token with the same form", en["pos"])); continue
            if hh[0] != si:
                dropped.append((en["src"], "(b) the head is in another ET sentence", en["pos"])); continue
            TH = hh[1]
        # (d) the ET parse makes the same call as the reference the correction was made against
        th = _pos(T, sents[si])
        th_lds = None if th is None else (to_lds(th, mp) if th >= 0 else -2)
        rh, rdep, rup, rlem = en["ref"]
        if not (th_lds == rh and T.deprel == rdep and (en["upos"] is None or T.upos == rup)
                and (en["lemma"] is None or T.lemma == rlem)):
            dropped.append((en["src"], "(d) the ET parse does not make the same call", en["pos"])); continue
        plan.append((en, si, T, TH))
    # apply the whole pass at once: every entry was judged against the tree as it stood ((d)), as the engine applies an
    # overlay to the tree it was made for. Changes made together can be valid together though not one at a time (two
    # tokens swapping head and dependent), so cycles are checked after, not per entry.
    old = {}
    for en, si, T, TH in plan:
        old.setdefault(id(T), (T.head, T.deprel, T.upos, T.lemma))
        T.head = 0 if TH is None else int(TH.id)
        T.deprel = en["deprel"]
        if en["upos"]:
            T.upos = en["upos"]
        if en["lemma"]:
            T.lemma = en["lemma"]
    # (e) a carried change may still close a cycle on a tree that differs from the one it was made for (found by the first
    # scan: seam_probe.seams never ended). Revert the latest change on a cycle, one at a time, until the tree is a tree.
    reverted = set()
    while True:
        on_cycle = _cycle_tokens(sents)
        cand = [k for k, (en, si, T, TH) in enumerate(plan) if id(T) in on_cycle and k not in reverted]
        if not on_cycle or not cand:
            break
        k = cand[-1]
        en, si, T, TH = plan[k]
        T.head, T.deprel, T.upos, T.lemma = old[id(T)]
        reverted.add(k)
    for k, (en, si, T, TH) in enumerate(plan):
        if k in reverted:
            dropped.append((en["src"], "(e) the change would close a cycle in the ET tree", en["pos"]))
        else:
            carried.append(en["src"])
    return carried, dropped


def _cycle_tokens(sents):
    """ids (python id()) of tokens on a head cycle"""
    out = set()
    for s in sents:
        by = {int(x.id): x for x in s}
        for t in s:
            path, x = [], t
            seen = set()
            while x is not None and int(x.head) != 0 and id(x) not in seen:
                seen.add(id(x)); path.append(x)
                x = by.get(int(x.head))
            if x is not None and id(x) in seen:          # walked back onto the path: x starts the cycle
                i = next(j for j, y in enumerate(path) if y is x)
                out |= {id(y) for y in path[i:]}
    return out


def load_verse(book, cv, variant="et", out_dir=None, register=True):
    """One verse as the engine would read it: {"text", "sents", "map", "segs", "carried", "dropped", "drift", "totals"}.
    variant "lds": the engine's own LDS verse (v0-cache + repairs + audited + a61) - the twin COLUMN.
    variant "et" (structural rows) or a variant id (one row; multi-row verses): the ET parse, raw, then
      1. the fold delta (v0-cache minus the raw twin), carried by Q2's rule against the raw twin;
      2. parse_repair.repair;
      3. the audited tokens, carried against the engine's LDS verse after repair;
      4. a61, carried against it after repair + audited (an a61 entry on a token the audit sets steps aside);
    then the LDS verse's register (Q4)."""
    import contextlib, io
    import bofm_generate as g
    doc = read_book(book, out_dir)
    e = doc["verses"].get(cv)
    if e is None:
        raise KeyError(f"{book} {cv}: not in the ET parse" + (" (stale: refused, C9)" if cv in doc.get("stale", []) else ""))
    lds_text = lds_verses()[(book, cv)]
    key = tuple(int(x) for x in cv.split(":"))
    ref_rep, ref_aud, ref_full = _ref_lds(g, book, cv)
    drift = e["lds"] != v0_raw(book)[cv]
    split_diff = [len(s) for s in e["lds"]] != [len(s) for s in v0_raw(book)[cv]]
    aud, a61 = _audited()
    a_rows = [tuple(x) for x in aud.get(book, {}).get(cv, [])]
    set_by_audit = {(x[0], x[1]) for x in a_rows}
    a61_rows = [(c["sent"], c["id"], c["form"], c["head"], c["deprel"], None) for c in a61 if c["case"] == f"{book} {cv}"]
    if variant == "lds":
        sents = ref_full
        res = {"text": lds_text, "sents": sents, "map": [[0, len(lds_text), 0, len(lds_text)]], "segs": [],
               "carried": {}, "dropped": [], "drift": drift, "split_diff": split_diff, "totals": {}}
    else:
        if variant == "et":
            text, rowsl, mp, segs = e["text"], e["et"], e["map"], e["segs"]
        elif variant == "twin-chain":     # C6's identity check: the raw twin through the ET chain, identity map
            text, rowsl, mp, segs = lds_text, e["lds"], [[0, len(lds_text), 0, len(lds_text)]], []
        elif variant == "all-rows":       # Q1: the whole ET verse (all rows), parsed on the fly - local, never stored
            first_tok = next((t for s in v0_raw(book)[cv] for t in s if t[START] == 0), None)
            sp_ = splice(lds_text, rows_by_verse(False)[(book, cv)], first_tok)
            with contextlib.redirect_stderr(io.StringIO()):
                parsed = g._build_parses({key: sp_["text"]})
            text, mp, segs = sp_["text"], sp_["map"], sp_["segs"]
            rowsl = [[t.as_list() for t in s] for s in parsed[key]]
        else:
            pr = e["per_row"][variant]
            text, rowsl, mp, segs = pr["text"], pr["et"], pr["map"], pr["segs"]
        sents = _toks(g, rowsl)
        fold, unmatched = _fold_delta(_toks(g, e["lds"]), _toks(g, v0_raw(book)[cv]))
        c0, d0 = _carry(fold, sents, mp, segs, "fold delta")
        g._apply_parse_repairs({key: sents})
        c1, d1 = _carry(_entries_from_ids(a_rows, ref_rep, ref_rep), sents, mp, segs, "audited")
        d2a = [(x, "the audit sets this token (the audit wins, as in seam_sim.apply_a61)", None)
               for x in a61_rows if (x[0], x[1]) in set_by_audit]
        c2, d2 = _carry(_entries_from_ids([x for x in a61_rows if (x[0], x[1]) not in set_by_audit], ref_aud, ref_aud),
                        sents, mp, segs, "a61")
        res = {"text": text, "sents": sents, "map": mp, "segs": segs,
               "carried": {"fold delta": c0, "audited": c1, "a61": c2},
               "dropped": [("fold delta",) + x for x in d0] + [("audited",) + x for x in d1]
                          + [("a61",) + x for x in d2a + d2],
               "drift": drift, "split_diff": split_diff, "fold_stats": unmatched,
               "totals": {"fold delta": len(fold), "audited": len(a_rows), "a61": len(a61_rows)}}
    if register:
        import boundary_matrix as bm
        with contextlib.redirect_stderr(io.StringIO()):
            reg = bm._spans(book).get(key, ("DOUBT", []))[0]
        for s in res["sents"]:
            for t in s:
                t.register = reg
    return res


# ---------------------------------------------------------------------------------------------------------- calibrate

MUST_FIND = ("2nephi", "5:17")
MUST_NOT = ("1nephi", "1:2")


def _finite(sents, form, cue):
    """the predicate `form` heads a finite clause: a `mark` child `cue`, an nsubj child, an aux child, no 'to' mark"""
    for s in sents:
        by = {int(t.id): t for t in s}
        for t in s:
            if t.form.lower() != form:
                continue
            kids = [x for x in s if int(x.head) == int(t.id)]
            marks = [x.form.lower() for x in kids if (x.deprel or "").startswith("mark")]
            if cue in marks and "to" not in marks and any((x.deprel or "").startswith("nsubj") for x in kids) \
                    and any((x.deprel or "").startswith("aux") for x in kids):
                return t
    return None


def calibrate(out_dir=None, verbose=True):
    """C1-C10 over the written files. Raises on a failure of C1-C4, C6, C9, C10; C5 / C7 / C8 are counts."""
    import contextlib, io
    say = print if verbose else (lambda *a, **k: None)
    out_dir = Path(out_dir or OUT_DIR)
    real = guard(out_dir, sorted(out_dir.glob("*.json")))
    import bofm_generate as g
    lds = lds_verses()
    srows, arows = rows_by_verse(True), rows_by_verse(False)
    etv = {}
    with open(E.ET_DIR / "et-verses.tsv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            etv[_key(r["ref"])] = r["earliest_text"]
    # C10's must-refuse (m23): a plain tracked-tree folder, and a temp folder outside private/, are both refused
    for bad in (REPO / "data" / "parses" / "et-parse-probe", Path(os.path.realpath(PRIVATE_TARGET)) / "et-parse-probe"):
        try:
            guard(bad)
        except SystemExit:
            continue
        raise AssertionError(f"C10: the leak guard did not refuse {bad}")
    n_tracked = leak_check()
    rep = {"C10": f"folder {out_dir} -> {real}; check-ignore passes for every file; a repo folder and a path outside "
                  f"private/ are refused; A2 leak check: {n_tracked} tracked paths, no leak"}
    say("C10 leak guard:", rep["C10"])
    have, n_tok, bad_join, bad_map, c2a, c2b, drift, stale = set(), 0, [], [], [], [], [], []
    seams, cases = Counter(), []
    for book in E.BOOKS.values():
        doc = read_book(book, out_dir)
        stale += [f"{book} {cv}" for cv in doc.get("stale", [])]
        cache = v0_raw(book)
        for cv, e in doc["verses"].items():
            have.add((book, cv))
            text = lds[(book, cv)]
            variants = [("et", e["text"], e["et"], e["map"], e["segs"], e["seams"], e["case"], srows[(book, cv)])]
            for vid, pr in e.get("per_row", {}).items():
                variants.append((vid, pr["text"], pr["et"], pr["map"], pr["segs"], pr["seams"], pr["case"],
                                 [r for r in srows[(book, cv)] if r["variant_id"] == vid]))
            for name, t_, rowsl, mp, segs, sm, cs, rs in variants:
                for s in rowsl:
                    for tk in s:
                        n_tok += 1
                        if t_[tk[START]:tk[END]] != tk[FORM]:
                            bad_join.append(f"{book} {cv} {name} #{tk[ID]}")
                case_pos = {p for p, _k in cs}
                for es, ee, ls, le in mp:
                    a, b = t_[es:ee], text[ls:le]
                    if a != b and not (a.lower() == b.lower() and all((es + j) in case_pos for j in range(len(a)) if a[j] != b[j])):
                        bad_map.append(f"{book} {cv} {name}")
                if words(t_) != splice_by_token(text, rs):
                    c2a.append(f"{book} {cv} {name}")
                if name == "et":
                    for k in sm:
                        seams[k] += 1
                    cases += [(f"{book} {cv}", k) for _p, k in cs]
            for s in e["lds"]:
                for tk in s:
                    n_tok += 1
                    if text[tk[START]:tk[END]] != tk[FORM]:
                        bad_join.append(f"{book} {cv} lds #{tk[ID]}")
            if splice_by_token(text, arows[(book, cv)]) != words(etv[(book, cv)]):
                c2b.append(f"{book} {cv}")
            if e["lds"] != cache[cv]:
                drift.append(f"{book} {cv}")
    say(f"C1 join: {n_tok} tokens (ET, twin, per-row), {len(bad_join)} do not equal their text slice; "
        f"map stretches not equal to their LDS slice (beyond the listed case changes): {len(bad_map)}")
    assert not bad_join and not bad_map, f"C1 failed: {bad_join[:5]} {bad_map[:5]}"
    say(f"C2a round trip (structural rows, by token index): {len(c2a)} texts differ")
    assert not c2a, f"C2a failed: {c2a[:5]}"
    say(f"C2b round trip (all rows vs et-verses.tsv, apostrophes normalized): {len(have) - len(c2b)} of {len(have)} equal")
    assert not c2b, f"C2b failed: {c2b[:5]}"
    # C3
    b, cv = MUST_FIND
    vids = [r["variant_id"] for r in srows[(b, cv)]]
    assert [x for x, _s, _c in E.MUST_FIND[b][cv]] == vids, f"C3: {b} {cv}'s structural rows changed: {vids}"
    for r in srows[(b, cv)]:
        assert E._sha(r["et_words"]) == E.MUST_FIND_ET_SHA1, "C3: the must-find's ET words changed (hash)"
    assert all("THAT" in r["structural_cues"].upper() for r in srows[(b, cv)]), "C3: the must-find's cue is no longer THAT"
    cue = "that"
    with contextlib.redirect_stderr(io.StringIO()):
        et_v, tw_v = load_verse(b, cv, "et", out_dir), load_verse(b, cv, "lds", out_dir)
    found = {f: _finite(et_v["sents"], f, cue) for f in ("industrious", "labor")}
    assert all(found.values()), f"C3 must-find: {b} {cv} - a restored predicate does not head a finite clause: " \
                                f"{[f for f, t in found.items() if t is None]}"
    assert found["industrious"].deprel != "xcomp", "C3 must-find: 'industrious' is still xcomp in the ET parse"
    for _vid, start, form in E.MUST_FIND[b][cv]:        # the two infinitive 'to's (chars 55, 78), not 'came to pass'
        t = next((x for s in tw_v["sents"] for x in s if x.start == start), None)
        assert t is not None and t.form == form and t.deprel == "mark", f"C3: the twin's '{form}' at {start} is not a mark"
    say(f"C3 must-find: {b} {cv} - 'industrious' ({found['industrious'].deprel}) and 'labor' ({found['labor'].deprel}) each "
        f"head a finite clause in the ET parse (mark '{cue}' + nsubj + aux, no 'to'); the twin keeps both 'to' marks; "
        f"ET words checked by hash")
    # C4
    want = set(srows)
    assert have == want, f"C4 must-not: extra {sorted(have - want)[:5]}, missing {sorted(want - have)[:5]}"
    assert MUST_NOT not in have
    only_ns = {k for k in arows if k not in srows}
    assert not (only_ns & have)
    say(f"C4 must-not: the files hold exactly the {len(want)} structural verses; {MUST_NOT[0]} {MUST_NOT[1]} (no row) and the "
        f"{len(only_ns)} verses whose rows are all non-structural are absent")
    say(f"C5 drift: {len(drift)} of {len(have)} raw twins differ from v0-cache (v0-cache carries folded corrections, so this "
        f"is expected; the difference is carried to the ET parse as the fold delta, C6)")
    # C6
    # N1's must-not (m23): a planted delta at the same offsets with another form is refused, never carried
    _pg = g
    _tw = [[_pg.Tok.from_dict([1, 0, "root", "VERB", "go", "go", 0, 2]), _pg.Tok.from_dict([2, 1, "obj", "NOUN", "x", "xa", 3, 5])]]
    _cc = [[_pg.Tok.from_dict([1, 0, "root", "VERB", "go", "go", 0, 2]), _pg.Tok.from_dict([2, 1, "nmod", "NOUN", "x", "xb", 3, 5])]]
    _ents, _st = _fold_delta(_tw, _cc)
    assert not _ents and _st["form_mismatch"] == 1, f"C6 (N1): a form-mismatched delta was not refused ({_ents}, {_st})"
    _cc[0][1].form = "xa"
    _ents, _st = _fold_delta(_tw, _cc)
    assert len(_ents) == 1 and _st["form_mismatch"] == 0, "C6 (N1): the same word at the same offsets must give its delta"
    tot, carried, dropped = Counter(), Counter(), Counter()
    fold_stats, split_stats, split_verses = Counter(), Counter(), []
    labels = ("fold delta", "audited", "a61")
    cyclic, n_trees, nondet = [], 0, []
    for (bk, cv) in sorted(want):
        with contextlib.redirect_stderr(io.StringIO()):
            r = load_verse(bk, cv, "et", out_dir, register=False)
            r2 = load_verse(bk, cv, "et", out_dir, register=False)
            per = [load_verse(bk, cv, vid, out_dir, register=False)
                   for vid in read_book(bk, out_dir)["verses"][cv].get("per_row", {})]
        for x in [r] + per:          # C6 must-not: the chain never leaves a cycle in an ET tree
            n_trees += 1
            if not acyclic(x["sents"]):
                cyclic.append(f"{bk} {cv}")
        # (e)'s order is fixed (overlay order), so a rebuild gives the same tree
        if [[t.as_list() for t in s] for s in r["sents"]] != [[t.as_list() for t in s] for s in r2["sents"]]:
            nondet.append(f"{bk} {cv}")
        fold_stats.update(r["fold_stats"])
        if r["split_diff"]:
            split_verses.append(f"{bk} {cv}")
            split_stats.update(r["fold_stats"])
        for lab in labels:
            tot[lab] += r["totals"][lab]
            carried[lab] += len(r["carried"][lab])
        for lab, _ent, why, _p in r["dropped"]:
            dropped[(lab, why)] += 1
    parts = []
    for lab in labels:
        n_d = sum(n for (l_, _w), n in dropped.items() if l_ == lab)
        assert carried[lab] + n_d == tot[lab], f"C6: {lab} carried {carried[lab]} + dropped {n_d} != {tot[lab]}"
        parts.append(f"{lab} {tot[lab]} = carried {carried[lab]} + dropped {n_d}")
    say("C6 overlays: " + "; ".join(parts))
    say(f"C6 fold delta read by same word at the same offsets (N1): a planted form mismatch is refused; corpus-wide, v0-cache "
        f"tokens with no twin token at their offsets {fold_stats['no_token']}, a twin token there with another form "
        f"(refused) {fold_stats['form_mismatch']}; in the {len(split_verses)} split-drift verses: no token "
        f"{split_stats['no_token']}, form mismatch refused {split_stats['form_mismatch']}")
    assert not cyclic, f"C6 must-not: the chain left a cycle in {cyclic[:5]}"
    say(f"C6 acyclic: all {n_trees} ET verse trees (structural and per-row) reach their root, no cycle")
    assert not nondet, f"C6: a rebuild gave a different tree in {nondet[:5]}"
    say(f"C6 determinism: every ET verse loaded twice gives the same tree ({len(want)} verses)")
    # C6 identity (m23 must-find for the chain itself): the raw twin through the same chain, with an identity map, must
    # rebuild the engine's own LDS verse - except where the twin's sentences are split differently (rule (b))
    same, split_diff, other = 0, [], []
    for (bk, cv) in sorted(want):
        with contextlib.redirect_stderr(io.StringIO()):
            a_ = load_verse(bk, cv, "twin-chain", out_dir, register=False)
            b_ = load_verse(bk, cv, "lds", out_dir, register=False)
        la = [[[t.id, int(t.head), t.deprel, t.upos, t.lemma, t.form, t.start, t.end] for t in s] for s in a_["sents"]]
        lb = [[[t.id, int(t.head), t.deprel, t.upos, t.lemma, t.form, t.start, t.end] for t in s] for s in b_["sents"]]
        if la == lb:
            same += 1
        elif [len(s) for s in la] != [len(s) for s in lb]:
            split_diff.append(f"{bk} {cv}")
        else:
            other.append(f"{bk} {cv}")
    say(f"C6 identity: the raw twin through the chain rebuilds the engine's LDS verse in {same} of {len(want)}; "
        f"{len(split_diff)} differ where the twin's sentence split differs from v0-cache's; {len(other)} differ otherwise"
        + (f": {', '.join(other)}" if other else ""))
    assert not other, f"C6 identity: the chain does not rebuild the engine's LDS verse in {other[:5]}"
    for (lab, why), n in sorted(dropped.items(), key=lambda x: (-x[1], x[0])):
        say(f"   dropped {n:>4}  {lab}: {why}")
    # C7
    rest = json.loads(RESTORATIONS.read_text(encoding="utf-8"))["restorations"]
    c7 = []
    for r in rest:
        m = re.match(r"^(.+?)\s+(\d+):(\d+)$", r["ref"])
        k = (E._slug(m.group(1)), f"{m.group(2)}:{m.group(3)}")
        if k not in have:
            continue
        ins = r.get("insert") or r.get("replace") or ""
        e = read_book(k[0], out_dir)["verses"][k[1]]
        ok = not (Counter(words(ins)) - Counter(words(e["text"])))
        if ok:
            c7.append(f"{k[0]} {k[1]}: the restoration's words are in the ET text")
            continue
        # atu-method on N5: a gap here is Q1's structural-only scope when the full restored wording (all rows) has them
        ft = next((t for s in v0_raw(k[0])[k[1]] for t in s if t[START] == 0), None)
        full = splice(lds[k], arows[k], ft)["text"]
        in_full = not (Counter(words(ins)) - Counter(words(full)))
        c7.append(f"{k[0]} {k[1]}: the restoration's words are not in the structural-rows text"
                  + (" - expected under Q1: they are in the full restored wording (all rows), whose other rows are "
                     "non-structural" if in_full else " NOR in the full restored wording (a finding)"))
    say("C7 restoration verses: " + "; ".join(c7))
    say(f"C8 splice seams (verse-level ET texts): {dict(sorted(seams.items(), key=lambda x: -x[1]))}")
    say(f"C8 case changes (Q3, N3): {len(cases)}" + "".join(f"\n   {v}: {k}" for v, k in cases))
    assert not stale, f"C9 staleness: {stale[:5]}"
    # C9's second half: the stored text, map and segments equal the splice recomputed now (a splice rule change, such as
    # N3, forces a rebuild instead of leaving a parse of the old text)
    resplice = []
    for (bk, cv) in sorted(want):
        e = read_book(bk, out_dir)["verses"][cv]
        ft = next((t for s in v0_raw(bk)[cv] for t in s if t[START] == 0), None)
        sp_ = splice(lds[(bk, cv)], srows[(bk, cv)], ft)
        if (sp_["text"], sp_["map"], [list(x) for x in sp_["segs"]]) != (e["text"], e["map"], e["segs"]):
            resplice.append(f"{bk} {cv}")
    assert not resplice, f"C9: the stored text differs from the current splice - rebuild: {resplice[:5]}"
    say(f"C9 staleness: every verse's source hash equals the current rows', and its stored text equals the current splice "
        f"({len(have)} verses)")
    return {"verses": len(have), "tokens": n_tok, "drift": drift, "overlays": {k: dict(tot)[k] for k in tot},
            "carried": dict(carried), "dropped": {f"{l_}: {w}": n for (l_, w), n in dropped.items()},
            "fold_delta_read": dict(fold_stats), "fold_delta_split_drift": dict(split_stats),
            "seams": dict(seams), "case_changes": len(cases), "restorations": c7}


# ---------------------------------------------------------------------------------------------------------- main

def _worker(book):
    return build_book(book)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "calibrate", "leak-check"])
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--book")
    a = ap.parse_args()
    if a.cmd == "leak-check":
        print(f"A2 leak check: {leak_check()} tracked paths scanned, no leak")
        return
    guard()
    if a.cmd == "build":
        per = Counter(b for b, _cv in rows_by_verse())
        books = [a.book] if a.book else sorted(per, key=lambda b: -per[b])     # largest first: the pool drains evenly
        t0 = time.time()
        if len(books) == 1 or a.jobs <= 1:
            res = [build_book(b) for b in books]
        else:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(max_workers=a.jobs) as ex:
                res = list(ex.map(_worker, books))
        for r in res:
            print(f"built {r['book']}: {r['verses']} verses" + (f", parse {r['seconds']}s" if r.get("seconds") else ""))
        print(f"build: {len(res)} books in {round(time.time() - t0)}s")
    rep = calibrate()
    guard(OUT_DIR, [OUT_DIR / "calibration.json"])
    (OUT_DIR / "calibration.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    guard(OUT_DIR, [OUT_DIR / "calibration.json"])
    print("calibration: C1-C10 pass; counts in calibration.json (private)")


if __name__ == "__main__":
    main()
