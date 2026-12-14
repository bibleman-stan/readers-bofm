#!/usr/bin/env python3
"""Build the Book-of-Mormon Text-Fabric (the queryable colometric fabric, BHSA-ecosystem format).

    .venv python  5-machinery/scripts/build_tf.py [VERSION]        (default 1.0; PYTHONPATH=atu-method as for the pipeline)

Node types:  book -> chapter -> verse -> atu / sentence -> word (slot).  `atu` and `sentence` are separate
node types over the same slots (a line can cut a sentence). The `atu` layer is the engine's PRE-GOLD edition
(data/text-files/v5-pregold), so the fabric is queryable BY atomic-thought-unit; it differs from the reader where Stan's
gold stands (publication (b)) - the gold lines are a separate module, built by tf_gold_feature.py, loaded only
explicitly. This builder never reads gold.

Slot features: form, lemma (the corrected lemma = the conllu export's), lemma_parser (the parser's own),
lemma_source, lemma_fold_src, pos, upos, deprel, udrel, syn_source, is_root; edge `head`.
Stage A only (parse-derived, public): no tag file, no feats, no clause nodes, no sidecar rows (see
tf-rebuild-design, private; those come in later point releases).

Hard gate (refused otherwise): the parse / conllu / lemma-table / v5 paths are clean in git, the conllu export
equals the live cache token for token (form, head, deprel, upos, lemma), the Text-Fabric version is readable.
A version directory is written once and never rewritten; a new build is a new version.
MANIFEST.json carries the provenance tuple's parts: tf_version, parse_version, input_commit, v5_hash.
The build ends with tf_calibration (planted must-find / must-not); a failure removes nothing but exits non-zero
and the manifest says nothing is verified until validate_tf passes.
"""
import hashlib, json, re, subprocess, sys, unicodedata
from importlib import metadata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "parse"))
sys.stdout.reconfigure(encoding="utf-8")
import _atu_path  # noqa: E402,F401  (atu_method without a PYTHONPATH)
from tf.convert.walker import CV
from tf.fabric import Fabric
import bofm_generate as B
import lemma_table as LT
from archaic_normalize import own_lemma, calibrate_own_lemma


def _nfc(s):
    return unicodedata.normalize("NFC", s)


REPO = Path(__file__).resolve().parent.parent.parent
TF_DIR = REPO / "data" / "tf"
VERSION = sys.argv[1] if len(sys.argv) > 1 else "1.0"
BOOK_ORDER = list(B.BOOKFILE.keys())
BOOK_NAME = {  # display names
    "1nephi": "1 Nephi", "2nephi": "2 Nephi", "jacob": "Jacob", "enos": "Enos",
    "jarom": "Jarom", "omni": "Omni", "words-of-mormon": "Words of Mormon",
    "mosiah": "Mosiah", "alma": "Alma", "helaman": "Helaman", "3nephi": "3 Nephi",
    "4nephi": "4 Nephi", "mormon": "Mormon", "ether": "Ether", "moroni": "Moroni",
}
_REF = re.compile(r"^\d+:\d+$")
GATE_PATHS = ["data/parses/v0-cache", "data/parses/v0-cache-conllu", "5-machinery/parse", "data/text-files/v5-pregold"]
FEATURE_COUNTS = {}          # feature -> non-empty count (filled by the director)
SOURCE_COUNTS = {"lemma_source": {}, "syn_source": {}}
STATS = {}
TOKENS_BY_BOOK = {}


def _git(*args):
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _alnum(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def parse_version():
    """content-addressed: git tree ids of the parse folders + hash of the lemma table files"""
    cache = _git("rev-parse", "HEAD:data/parses/v0-cache")
    conllu = _git("rev-parse", "HEAD:data/parses/v0-cache-conllu")
    lem = hashlib.sha256()
    for n in ("lemma-corrections.tsv", "lemma-corrections-tokens.tsv"):
        lem.update(_sha256(REPO / "5-machinery" / "parse" / n).encode())
    return f"v0-cache@{cache[:12]}+conllu@{conllu[:12]}+lemma-table@{lem.hexdigest()[:12]}"


def v5_hash():
    h = hashlib.sha256()
    for book in BOOK_ORDER:
        h.update(_sha256(B._pregold_target(book)).encode())
    return h.hexdigest()


def conllu_tokens(book):
    """[(form, lemma, upos, head, deprel)] from the committed conllu export, in file order"""
    out = []
    for ln in (B.CONLLU_OUT / f"{book}.conllu").read_text(encoding="utf-8").splitlines():
        if not ln or ln.startswith("#"):
            continue
        c = ln.split("\t")
        out.append((c[1], c[2], c[3], int(c[6]), c[7]))
    return out


def gate():
    """the ordering gate: refuse unless every input is committed and agrees"""
    problems = []
    dirty = _git("status", "--porcelain", "--", *GATE_PATHS)
    if dirty:
        problems.append("dirty input paths:\n" + dirty)
    try:
        tfv = metadata.version("text-fabric")
    except metadata.PackageNotFoundError:
        problems.append("text-fabric version unreadable")
        tfv = None
    if (TF_DIR / VERSION).exists() and any((TF_DIR / VERSION).glob("*.tf")):
        problems.append(f"data/tf/{VERSION} already holds a built module; a version is never rewritten (pick a new one)")
    calibrate_own_lemma()
    if problems:
        raise SystemExit("BUILD REFUSED:\n  " + "\n  ".join(problems))
    return tfv


def v2_lines_by_verse(book):
    """{(c,v): [atu_line, ...]} from the pre-gold (v5-pregold) file for a book."""
    out, cur = {}, None
    for ln in B._pregold_target(book).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if _REF.match(s):
            c, v = s.split(":"); cur = (int(c), int(v)); out[cur] = []
        elif cur and s:
            out[cur].append(s)
    return out


def atu_char_ranges(verse_text, lines):
    """[(start,end)] raw char-ranges of each published line within verse_text (token offsets are
    verse-relative, so a token belongs to the line whose raw range contains token.start)."""
    ranges, pos = [], 0
    n = len(verse_text)
    for line in lines:
        ls = line.strip()
        while pos < n and verse_text[pos].isspace():
            pos += 1
        start, li, cur = pos, 0, pos
        while li < len(ls):
            if ls[li].isspace():
                li += 1; continue
            while cur < n and verse_text[cur].isspace():
                cur += 1
            cur += 1; li += 1
        ranges.append((start, cur)); pos = cur
    if ranges:
        ranges[-1] = (ranges[-1][0], n)
    return ranges


def range_index(offset, ranges):
    for i, (s, e) in enumerate(ranges):
        if s <= offset < e:
            return i
    return len(ranges) - 1


def lemma_fold(book, ref, sn, tok):
    """(corrected lemma, source). Same call order as bofm_generate.write_conllu, so the two agree by construction
    (and the build checks they do)."""
    if tok.lemma:
        key_place = (book, ref, sn, int(tok.id), tok.form, tok.upos)
        new = LT.lookup(book, ref, sn, int(tok.id), tok.form, tok.upos, tok.lemma)
        if new:
            return new, ("table-place" if key_place in LT.PLACES and LT.PLACES[key_place] == new else "table-row")
    fallback = own_lemma(tok.form, tok.lemma)
    if not tok.lemma:
        return fallback, "fallback-form"
    return fallback, ("own_lemma" if fallback != tok.lemma else "parser")


def director(cv):
    stats = {"books": 0, "verses": 0, "atus": 0, "words": 0, "sentences": 0, "misaligned": [], "atu_count_fail": [],
             "conllu_drift": []}
    ov_keys = set(B._overrides().keys())
    synsrc = STATS["syn_source"]
    for book in BOOK_ORDER:
        parsed = B.parse_book(book)
        v2 = v2_lines_by_verse(book)
        verses_v0 = B.read_v0(book)
        bk = cv.node("book")
        cv.feature(bk, book=BOOK_NAME[book], book_id=book)
        stats["books"] += 1
        cur_chap, ch = None, None
        flat = []
        for (c, v) in sorted(parsed):
            if c != cur_chap:
                assert cur_chap is None or c > cur_chap, f"non-monotonic chapter {book} {c}<= {cur_chap}"
                if ch is not None:
                    cv.terminate(ch)
                ch = cv.node("chapter")
                cv.feature(ch, chapter=c, book=BOOK_NAME[book])
                cur_chap = c
            verse_text = verses_v0[(c, v)]
            lines = v2.get((c, v)) or [verse_text]
            ranges = atu_char_ranges(verse_text, lines)
            b_source = "v2-llm" if f"{book} {c}:{v}" in ov_keys else "mechanical-v1"
            vs = cv.node("verse")
            cv.feature(vs, chapter=c, verse=v, ref=f"{c}:{v}", book=BOOK_NAME[book])
            stats["verses"] += 1
            cur_idx, atu_node, atus_here = -1, None, 0
            head_pairs, assigned_alnum = [], 0
            for sn, sent in enumerate(parsed[(c, v)]):
                if not sent:
                    continue
                # a sentence node is the parse's sentence split, made on PUNCTUATED text: punctuation-derived until the parse
                # runs on stripped text, so no rule may key on these nodes meanwhile (FW-PUNCT; m185 registry entry C8)
                snode = cv.node("sentence")
                cv.feature(snode, ref=f"{c}:{v}")
                stats["sentences"] += 1
                localmap = {}
                for tok in sent:
                    idx = range_index(tok.start, ranges)
                    if idx != cur_idx:
                        if atu_node is not None:
                            cv.terminate(atu_node)
                        atu_node = cv.node("atu")
                        cv.feature(atu_node, atu_seq=idx + 1, atu_text=_nfc(lines[idx].strip()),
                                   ref=f"{c}:{v}", boundary_source=b_source)
                        cur_idx = idx; atus_here += 1; stats["atus"] += 1
                    s = cv.slot()
                    lem, lsrc = lemma_fold(book, f"{c}:{v}", sn, tok)
                    feats = dict(form=_nfc(tok.form),
                                 lemma=_nfc(lem),
                                 lemma_parser=_nfc(tok.lemma) if tok.lemma else _nfc(tok.form),
                                 lemma_source=lsrc,
                                 pos=tok.upos or "X", upos=tok.upos or "X",
                                 deprel=tok.deprel or "_", udrel=tok.deprel or "_",
                                 syn_source=synsrc,
                                 is_root=1 if (not tok.head or tok.head == 0) else 0)
                    if lsrc not in ("parser", "fallback-form"):
                        feats["lemma_fold_src"] = lsrc
                    cv.feature(s, **feats)
                    SOURCE_COUNTS["lemma_source"][lsrc] = SOURCE_COUNTS["lemma_source"].get(lsrc, 0) + 1
                    flat.append((tok.form, lem, tok.upos, tok.head, tok.deprel))
                    localmap[tok.id] = s
                    assigned_alnum += len(_alnum(tok.form))
                    stats["words"] += 1
                for tok in sent:
                    if tok.head and tok.head in localmap and tok.id in localmap:
                        head_pairs.append((localmap[tok.id], localmap[tok.head]))
                cv.terminate(snode)
            if atu_node is not None:
                cv.terminate(atu_node)
            cv.terminate(vs)
            for dep, gov in head_pairs:
                cv.edge(dep, gov, head=None)
            if assigned_alnum != len(_alnum(verse_text)):
                stats["misaligned"].append(f"{book} {c}:{v}")
            if atus_here != len(lines):
                stats["atu_count_fail"].append(f"{book} {c}:{v} (built={atus_here} v5={len(lines)})")
        if ch is not None:
            cv.terminate(ch)
        cv.terminate(bk)
        want = conllu_tokens(book)
        if want != flat:
            n = next((i for i, (a, b) in enumerate(zip(want, flat)) if a != b), min(len(want), len(flat)))
            stats["conllu_drift"].append(f"{book} (conllu {len(want)} tokens, cache {len(flat)}; first difference at token {n})")
        print(f"  {book}: done", flush=True)
    print(f"\nNODES: books={stats['books']} verses={stats['verses']} sentences={stats['sentences']} "
          f"atus={stats['atus']} words={stats['words']}")
    STATS.update(stats)
    SOURCE_COUNTS["syn_source"][synsrc] = stats["words"]
    for key, why in (("atu_count_fail", "ATU-COUNT MISMATCH"), ("misaligned", "ALNUM DRIFT"), ("conllu_drift", "CONLLU DRIFT")):
        if stats[key]:
            raise SystemExit(f"{why} in {len(stats[key])}: " + "; ".join(stats[key][:10]))
    print("alignment: CLEAN; ATU-count identity: CLEAN; conllu parity: CLEAN")


def meta():
    return {
        "": dict(
            name="bofm", version=VERSION,
            purpose="Book of Mormon colometric Text-Fabric (queryable by ATU); stage A, parse-derived, public",
            source="v0-bofm-original + live parse (v0-cache, corrected) + lemma table + published edition v5",
            syntaxSource=STATS["syn_source"],
            writtenBy="readers-bofm/5-machinery/scripts/build_tf.py",
        ),
        "otext": {
            "fmt:text-orig-full": "{form} ",
            "sectionTypes": "book,chapter,verse",
            "sectionFeatures": "book,chapter,verse",
            "structureTypes": "book,chapter,verse,atu",
            "structureFeatures": "book,chapter,verse,atu_seq",
        },
        "form": {"description": "word surface form, NFC-normalized (1830 BoFM orthography)"},
        "lemma": {"description": "the corrected lemma: lemma table (place, then row), else the word's own lemma; equals the conllu export's"},
        "lemma_parser": {"description": "the live parse cache's lemma before this fold (the cache already carries earlier corrections), kept so the fold is auditable and reversible"},
        "lemma_source": {"description": "parser | table-row | table-place | own_lemma | fallback-form: where `lemma` came from"},
        "lemma_fold_src": {"description": "set only where `lemma` differs from the parser's: table-row | table-place | own_lemma"},
        "pos": {"description": "UD upos; alias of upos"},
        "upos": {"description": "canonical cross-corpus UPOS"},
        "deprel": {"description": "UD dependency relation of the live corrected parse; alias of udrel"},
        "udrel": {"description": "canonical cross-corpus UD relation"},
        "syn_source": {"description": "parse version of the syntax layer, content-addressed (see MANIFEST parse_version)"},
        "is_root": {"description": "1 if this token is its sentence's dependency root (head==0), else 0"},
        "head": {"description": "dependency head edge dep->governor (live corrected parse)"},
        "book": {"description": "book display name"},
        "book_id": {"description": "book slug (1nephi, 2nephi, ...)"},
        "chapter": {"description": "chapter number"},
        "verse": {"description": "verse number"},
        "ref": {"description": "chapter:verse reference"},
        "atu_seq": {"description": "1-based sequence of the ATU line within its verse"},
        "atu_text": {"description": "engine (pre-gold) lines; differs from the reader where gold stands (the gold module, tf_gold_feature.py)"},
        "boundary_source": {"description": "mechanical-v1 | v2-llm (adjudicated override) -- coarse provenance of the line breaks of the verse"},
    }


def write_manifest(out, tfv, ptag):
    nodes = {}
    api = Fabric(locations=str(TF_DIR), modules=VERSION, silent="deep").load("form", silent="deep")
    for t in api.F.otype.all:
        a, b = api.F.otype.sInterval(t)
        nodes[t] = b - a + 1
    man = {
        "dataset": "bofm", "version": VERSION, "stage": "A (parse-derived, public)",
        "tf_version": tfv,
        "parse_version": ptag,
        "input_commit": _git("rev-parse", "HEAD"),
        "v5_hash": v5_hash(),
        "builder_sha256": _sha256(Path(__file__)),
        "counts": {"nodes": nodes, "lemma_source": SOURCE_COUNTS["lemma_source"], "syn_source": SOURCE_COUNTS["syn_source"]},
        "verified": "no: run validate_tf.py and tf_calibration.py; this field is rewritten only by them",
    }
    (out / "MANIFEST.json").write_text(json.dumps(man, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return man


def main():
    tfv = gate()
    ptag = parse_version()
    STATS["syn_source"] = ptag
    out = TF_DIR / VERSION
    out.mkdir(parents=True, exist_ok=True)
    print(f"building BoFM TF {VERSION} (text-fabric {tfv}; parse {ptag}) -> {out}")
    m = meta()
    cv = CV(Fabric(locations=str(out)))
    ok = cv.walk(
        director,
        slotType="word",
        otext=m["otext"],
        generic=m[""],
        intFeatures={"chapter", "verse", "atu_seq", "is_root"},
        featureMeta={k: v for k, v in m.items() if k not in ("", "otext")},
        warn=True,
    )
    if not ok:
        print("BUILD FAILED"); return 1
    man = write_manifest(out, tfv, ptag)
    print("BUILD OK; MANIFEST written:", json.dumps(man["counts"]["nodes"]))
    import tf_calibration
    return tf_calibration.run(VERSION)


if __name__ == "__main__":
    sys.exit(main())
