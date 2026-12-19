"""Line-mapping helpers — BoFM-specific glue + re-exports from atu_method.

The universal `build_line_map`, `build_line_map_full`, and `_v2_content_lines`
implementations live in `atu_method.parsing.line_mapping`. This module
re-exports them and adds the BoFM-specific `book_paths()` resolver that
maps a book id (e.g. 'enos', '1nephi') to (v2-mine-path, conllu-path)
under the readers-bofm directory layout.

The parse the validators read (VALIDATOR_READS_STALE_PARSE, the old a26 repoint):
`legacy-data/parses/v0-cache-conllu/<book>.conllu`, the CoNLL-U export of the live parse
(bofm_generate.write_conllu; regenerate with 5-machinery/scripts/regen_conllu_export.py).
Until 2026-12-05 the default was `legacy-data/parses/llm-direct/`, the superseded May parse.
The export carries no XPOS and no FEATS (both `_`): the live parse (v0-cache) does not
store them. A validator that tests `t.xpos` or `t.feats` sees empty values on it.

Calibration (m23): `py -3 line_mapping.py --calibrate`, also run by run_all.py before
any validator (a failure blocks --baseline-check and --update-baseline) — must-find:
3 Ne 19:2 'it' reads `expl` on the default parse and something else on llm-direct;
must-not: a planted wrong parse path raises ConlluSourceError, and a real `_ud`
validator on that path exits loudly instead of skipping every book and passing.
"""
import os
import re
from pathlib import Path

from atu_method.parsing.conllu_query import load_conllu
from atu_method.parsing.line_mapping import (  # noqa: F401  (re-export)
    VERSE_NUM_RE,
    _v2_content_lines,
    build_line_map,
    build_line_map_full,
)

REPO = Path(__file__).resolve().parent.parent.parent.parent
DEFAULT_V2_DIR = REPO / "legacy-data" / "text-files" / "v5-pregold"
DEFAULT_CONLLU_DIR = REPO / "legacy-data" / "parses" / "v0-cache-conllu"
STALE_CONLLU_DIR = REPO / "legacy-data" / "parses" / "llm-direct"   # the May parse; calibration contrast only
BOOKS = ["1nephi", "2nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon", "mosiah",
         "alma", "helaman", "3nephi", "4nephi", "mormon", "ether", "moroni"]


class ConlluSourceError(RuntimeError):
    """The parse file a validator needs is not there.

    Deliberately NOT a FileNotFoundError: every `_ud` validator catches FileNotFoundError
    per book, prints `[skip]` to stderr and goes on, so a wrong parse path made it skip
    all 15 books and report 0 violations — scanning nothing and passing the gate. This
    error escapes that catch: the validator dies with a traceback, run_all reports
    PARSE-FAIL, and --baseline-check hard-fails."""


def _conllu_for(conllu_dir: Path, book_id: str) -> Path:
    conllu_dir = Path(conllu_dir)
    if not conllu_dir.is_dir():
        raise ConlluSourceError(f"parse directory missing: {conllu_dir}")
    conllu_path = conllu_dir / f"{book_id}.conllu"
    if not conllu_path.exists():
        raise ConlluSourceError(f"No conllu for book id {book_id!r}: {conllu_path}")
    return conllu_path


def _v2_for(v2_dir: Path, book_id: str) -> Path:
    # v2-mine uses underscores (1_nephi, words_of_mormon); conllu uses bare
    # (1nephi, words-of-mormon).
    v2_id = book_id.replace("-", "_")
    if v2_id and v2_id[0].isdigit():
        # 1nephi -> 1_nephi
        v2_id = v2_id[0] + "_" + v2_id[1:]
        # but if it was already 1_nephi, the above produces 1__nephi -- guard
        v2_id = v2_id.replace("__", "_")
    # Exact `NN-<id>-2020-sb-v5.txt`. The old glob `*<id>-2020-sb-v5.txt` matched BOTH
    # 07-words_of_mormon and 13-mormon for 'mormon' and sorted() took Words of Mormon, so
    # every _ud validator read Mormon's parse against Words of Mormon's text and placed
    # ~38 of ~10,600 tokens (found 2026-12-05 by line_map_coverage.py).
    name_re = re.compile(rf"\d+-{re.escape(v2_id)}-2020-sb-v5\.txt")
    matches = sorted(p for p in Path(v2_dir).glob("*-2020-sb-v5.txt") if name_re.fullmatch(p.name))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"{len(matches)} v2-mine files for book id {book_id!r} (want exactly one NN-{v2_id}-2020-sb-v5.txt)"
        )
    return matches[0]


def book_paths(book_id: str) -> tuple[Path, Path]:
    """Resolve (v2_mine_path, conllu_path) for a book id like 'enos' or '1nephi'.

    Looks up v2-mine via the canonical readers-bofm `NN-bookname-2020-sb-v5.txt`
    convention and conllu via `legacy-data/parses/v0-cache-conllu/<book>.conllu` (the
    export of the live parse; llm-direct until 2026-12-05).

    OVERRIDES: BOFM_CONLLU_DIR (<book>.conllu) replaces the parse directory — on its
    own it keeps the published text (e.g. BOFM_CONLLU_DIR=legacy-data/parses/llm-direct
    re-runs the validators on the May parse). With BOFM_PUBLISHED_DIR (formerly
    BOFM_V2_DIR; flat <book>.txt) as well, both come from the override: that is how a
    NON-published edition (e.g. the pure-method draft) is scored by canon-conformance.
    A missing parse file raises ConlluSourceError (see its docstring), never a silent skip.
    """
    ov_v2 = os.environ.get("BOFM_PUBLISHED_DIR") or os.environ.get("BOFM_V2_DIR")  # m42; old name kept
    ov_cu = os.environ.get("BOFM_CONLLU_DIR")
    if ov_v2 and ov_cu:
        v2_path = Path(ov_v2) / f"{book_id}.txt"
        if not v2_path.exists():
            raise FileNotFoundError(f"override v2 missing: {v2_path}")
        return v2_path, _conllu_for(Path(ov_cu), book_id)
    v2_path = _v2_for(DEFAULT_V2_DIR, book_id)
    return v2_path, _conllu_for(Path(ov_cu) if ov_cu else DEFAULT_CONLLU_DIR, book_id)


# ── calibration (m23): a checker must find a known-good and reject a known-bad ──
# 3 Ne 19:2 "And it was noised abroad among the people ...": the corrected (folded)
# live parse reads 'it' (token 2 of the verse's first sentence) as `expl`; the May
# llm-direct parse reads it `nsubj:pass`. The probe goes through the same path the
# validators use (book file -> load_conllu -> build_line_map -> published line).
PROBE = ("3nephi", "19:2", 2, "it", "expl")


def _probe(v2_path: Path, conllu_path: Path):
    """Return the probe token (form, deprel) of the sentence whose first token maps to
    the first published line of the probe verse, or None if no sentence maps there."""
    _book, verse, tid, _form, _deprel = PROBE
    lines = Path(v2_path).read_text(encoding="utf-8").splitlines()
    try:
        first = lines.index(verse) + 2          # 1-based number of the line after the marker
    except ValueError:
        return None
    lm = build_line_map(Path(v2_path), Path(conllu_path))
    for s in load_conllu(Path(conllu_path)):
        if s.tokens and lm.get((s.sent_id, s.tokens[0].id)) == first:
            t = s.by_id(tid)
            return (t.form, t.deprel) if t else None
    return None


def calibrate(end_to_end: bool = True) -> list[str]:
    """Run the must-find / must-not checks on the DEFAULT parse (environment overrides
    ignored: this certifies what the gate reads). Prints each check; returns failures.
    end_to_end also runs one real `_ud` validator on a planted path (a subprocess, ~1 s)."""
    book, verse, tid, form, deprel = PROBE
    fails = []
    texts = {}
    for b in BOOKS:
        try:
            texts[b] = _v2_for(DEFAULT_V2_DIR, b).name
        except FileNotFoundError as e:
            texts[b] = None
            fails.append(str(e))
    dup = len({t for t in texts.values() if t}) != len(BOOKS)
    print(f"books: {len(BOOKS)} ids -> {len({t for t in texts.values() if t})} distinct published files "
          f"(mormon -> {texts.get('mormon')}) -> {'FAIL' if dup or None in texts.values() else 'OK'}")
    if dup:
        fails.append(f"two book ids resolve to the same published file: {texts}")
    v2 = _v2_for(DEFAULT_V2_DIR, book)
    got = _probe(v2, _conllu_for(DEFAULT_CONLLU_DIR, book))
    ok = got == (form, deprel)
    print(f"must-find: {book} {verse} token {tid} on {DEFAULT_CONLLU_DIR.name}: {got} "
          f"(want {(form, deprel)}) -> {'OK' if ok else 'FAIL'}")
    if not ok:
        fails.append(f"must-find {book} {verse}: got {got}")
    if (STALE_CONLLU_DIR / f"{book}.conllu").exists():
        stale = _probe(v2, STALE_CONLLU_DIR / f"{book}.conllu")
        ok = stale is not None and stale[0] == form and stale[1] != deprel
        print(f"discriminates: same probe on {STALE_CONLLU_DIR.name}: {stale} "
              f"(want '{form}', not {deprel!r}) -> {'OK' if ok else 'FAIL'}")
        if not ok:
            fails.append(f"probe does not discriminate the parses: llm-direct gave {stale}")
    planted = REPO / "legacy-data" / "parses" / "no-such-parse-dir"
    try:
        _conllu_for(planted, book)
        fails.append("must-not: a planted wrong path resolved")
        print(f"must-not: planted {planted.name} resolved -> FAIL")
    except ConlluSourceError as e:
        loud = not isinstance(e, FileNotFoundError)
        print(f"must-not: planted {planted.name} -> ConlluSourceError "
              f"({'escapes' if loud else 'CAUGHT BY'} the validators' FileNotFoundError skip) "
              f"-> {'OK' if loud else 'FAIL'}")
        if not loud:
            fails.append("must-not: ConlluSourceError is a FileNotFoundError")
    if end_to_end:
        fails += _end_to_end_must_not(planted)
    return fails


def _end_to_end_must_not(planted: Path) -> list[str]:
    """A real `_ud` validator run with BOFM_CONLLU_DIR planted must exit non-zero and
    print no count, so run_all reports PARSE-FAIL instead of 0 violations."""
    import re
    import subprocess
    import sys
    probe = Path(__file__).resolve().parent.parent / "colometry" / "validate_rule_16_ud.py"
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "BOFM_CONLLU_DIR": str(planted)}
    env.pop("BOFM_PUBLISHED_DIR", None)
    env.pop("BOFM_V2_DIR", None)
    p = subprocess.run([sys.executable, str(probe)], cwd=REPO, env=env, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=120)
    out = (p.stdout or "") + (p.stderr or "")
    counted = bool(re.search(r"^RESULT:\s+violations=|violations? found:?\s*\d+", out, re.I | re.M))
    named = "ConlluSourceError" in out
    ok = p.returncode != 0 and named and not counted
    print(f"must-not (end to end): {probe.name} with BOFM_CONLLU_DIR={planted.name} -> exit "
          f"{p.returncode}, ConlluSourceError raised={named}, count printed={counted} "
          f"-> {'OK' if ok else 'FAIL'}")
    return [] if ok else [f"must-not end to end: {probe.name} on a planted parse path did not fail loudly"]


def v2_files():
    """Return the sorted list of v2 corpus .txt paths, HONORING the BOFM_PUBLISHED_DIR
    override. The older (regex-based) colometry validators historically globbed
    `legacy-data/text-files/v5-pregold/*-v5.txt` directly and so silently measured the STALE
    deployed corpus during an override-based prototype run. They should call this
    instead. Override dir uses flat `<book>.txt`; the default dir uses the canonical
    `NN-bookname-2020-sb-v5.txt`. (The conllu-consuming `_ud` validators already
    honor the override via `book_paths`; this is the text-globbing analog.)"""
    ov_v2 = os.environ.get("BOFM_PUBLISHED_DIR") or os.environ.get("BOFM_V2_DIR")  # m42; old name kept
    if ov_v2:
        return sorted(Path(ov_v2).glob("*.txt"))
    return sorted(DEFAULT_V2_DIR.glob("*-v5.txt"))


if __name__ == "__main__":
    import argparse
    import sys
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("book", nargs="?", help="book id (e.g. 'enos', '1nephi')")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--calibrate", action="store_true",
                    help="run the must-find / must-not checks on the default parse; exit 1 on failure")
    ap.add_argument("--probe", nargs=2, metavar=("SENT_ID", "TOKEN_ID"),
                    help="report the v2-mine line of one (sent_id, token_id)")
    args = ap.parse_args()

    if args.calibrate:
        f = calibrate()
        print("calibration:", "PASS" if not f else "FAIL: " + "; ".join(f))
        sys.exit(1 if f else 0)
    if not args.book:
        ap.error("book is required unless --calibrate")

    v2_path, conllu_path = book_paths(args.book)
    print(f"v2:     {v2_path}")
    print(f"conllu: {conllu_path}")

    m = build_line_map(v2_path, conllu_path, verbose=args.verbose)
    print(f"\nMapped {len(m)} tokens to v2-mine lines.")

    if args.probe:
        sid, tid = args.probe[0], int(args.probe[1])
        ln = m.get((sid, tid))
        if ln is None:
            print(f"\nNo line mapping for ({sid!r}, {tid})")
        else:
            print(f"\n({sid!r}, {tid}) -> v2-mine line {ln}")
            with open(v2_path, encoding="utf-8") as f:
                lines = f.readlines()
            print(f"  {ln}: {lines[ln-1].rstrip()}")
