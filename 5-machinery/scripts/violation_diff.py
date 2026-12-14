"""Per-violation comparison of every validator: deployed text vs a candidate (decision a7).

`run_all.py --baseline-check` compares one COUNT per validator, so a fix and a new break
cancel out and the gate cannot tell an intended change from a regression. This runs each
validator on both texts, keeps every individual violation, and reports which are NEW in
the candidate and which CLEARED — the per-violation set-diff a7 requires before any
re-baseline.

    py -3 5-machinery/scripts/violation_diff.py --candidate <dir> --out <report.md>

<dir> holds the 15 book files under their deployed names (e.g. 01-1_nephi-2020-sb-v5.txt),
as `regen_to_dir.py` writes them. Both sides use the same parse (--conllu-dir, default
the validators' own default, data/parses/v0-cache-conllu — llm-direct until 2026-12-05),
so only the text differs.

Parse comparison (same text, two parses): `--candidate data/text-files/v5-pregold
--conllu-dir <old parse> --candidate-conllu-dir <new parse>`. Then only the parse differs;
validators that read no parse must show 0 new / 0 cleared (a built-in control).
Each row also records `Books/Files scanned` and `[skip]` lines per side, so a parse
that silently drops books shows as a scanned-count drop.
Run under `py -3`: the validators need the `atu_method` package. Read-only on the repo.

How each validator is pointed at a text (no validator file is edited):
  - takes --published-dir                 -> passed the folder
  - finds text via line_mapping    -> BOFM_PUBLISHED_DIR (flat <book>.txt copies) + BOFM_CONLLU_DIR
  - hard-codes CORPUS_DIR          -> imported, CORPUS_DIR replaced, main() called
  - reads no corpus text (docs)    -> run once, reported, not diffed
A violation's identity = validator + its BUCKET + its printed record with line numbers removed
(line numbers shift between texts; book, sentence id and words do not). The bucket is the
section header the record prints under (`bucket_of`: an unindented `--- NAME ---` line, or an
unindented line ending in `:`, with counts and "(first N)" stripped). Some validators print PASS
and violation records in the same format under different headers (validate_rule_28_ud: "PASS
instances", "STRONG-SPLIT-CANDIDATE instances"), so without the bucket a PASS -> violation move
is invisible. Records under a PASS-type bucket (PASS, CORRECT, ...; `is_pass_bucket`) are not
violations: they never count as new or cleared, and a violation whose record was PASS on the
other side is reported as a MOVE. Calibration (`calibrate`, run before every report): a planted
report must parse into the right buckets, and b168d5a -> 120e969's v5 (FRAME_JOIN v2's release)
must show validate_rule_28_ud's nine PASS -> STRONG-SPLIT-CANDIDATE moves, run with that
validator as of 120e969 (git show), so later validator changes cannot move the target.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
VAL = REPO / "5-machinery" / "validators"
DEPLOYED = REPO / "data" / "text-files" / "v5-pregold"   # the pre-gold edition (publication (b)); validators gate on it
NAME_RE = re.compile(r"^\d+-(.+)-2020-sb-v5\.txt$")
RESULT_RE = re.compile(r"^RESULT:\s+violations=(\d+)", re.M)
COUNT_RE = re.compile(r"(?:violations? found|candidate violations|deviations? found|matches? found|total candidates):?\s*(\d+)", re.I)
RECORD_RE = re.compile(r"^\s*\[[^\]]+\]|sent=\d+")
LINE_NO_RE = re.compile(r"\(?\b(?:on\s+)?lines?\s*[=:]?\s*\d+(?:\s*[-–]\s*\d+)?\)?|\bL\d+\b", re.I)


def book_id(v2_name):
    m = NAME_RE.match(v2_name)
    if not m:
        return None
    v = m.group(1)                                   # 1_nephi, words_of_mormon
    if v[0].isdigit() and v[1:2] == "_":
        v = v[0] + v[2:]
    return v.replace("_", "-")


def flat_copy(src, dst):
    dst.mkdir(parents=True, exist_ok=True)
    for f in src.glob("*-v5.txt"):
        b = book_id(f.name)
        if b:
            shutil.copyfile(f, dst / f"{b}.txt")


def mode_of(src_text):
    if "--published-dir" in src_text or "--v2-dir" in src_text:
        return "v2dir"
    if "CORPUS_DIR" in src_text and "line_mapping" not in src_text:
        return "corpusdir"
    if "line_mapping" in src_text or "book_paths" in src_text:
        return "env"
    return "docs"


WRAPPER = r"""
import importlib.util, sys
from pathlib import Path
path, corpus = sys.argv[1], sys.argv[2]
sys.argv = [path] + sys.argv[3:]
spec = importlib.util.spec_from_file_location("v", path)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
mod.CORPUS_DIR = Path(corpus)
rc = mod.main()
sys.exit(rc if isinstance(rc, int) else 0)
"""


SCANNED_RE = re.compile(r"^\s*(?:Books|Files) scanned:\s*(\d+)", re.M)
SKIP_RE = re.compile(r"^\[skip\]", re.M)


def scanned_of(out):
    m = SCANNED_RE.search(out)
    return (int(m.group(1)) if m else None), len(SKIP_RE.findall(out))


def run(path, mode, text_dir, flat_dir, conllu_dir, extra):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", BOFM_FULL_REPORT="1")  # print every record
    if mode == "v2dir":
        cmd = [sys.executable, str(path), "--published-dir", str(text_dir)] + extra
    elif mode == "corpusdir":
        cmd = [sys.executable, "-c", WRAPPER, str(path), str(text_dir)] + extra
    elif mode == "env":
        env["BOFM_PUBLISHED_DIR"], env["BOFM_CONLLU_DIR"] = str(flat_dir), str(conllu_dir)
        cmd = [sys.executable, str(path)] + extra
    else:
        cmd = [sys.executable, str(path)] + extra
    try:
        p = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
        return p.returncode, (p.stdout or "") + "\n" + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return -1, "TIMEOUT"


LOC_RE = re.compile(r"\b([\w.-]+?)\.txt:(\d+)(?:-(\d+))?")
ARROW_RE = re.compile(r"->\s*(\d+)\b")
BOOK_TAG_RE = re.compile(r"^\s*(?:\[[A-Z]+\]\s*)?\[([\w-]+)\]")   # [book], or [R] [book] (a bucket tag first)


class Anchor:
    """Turns a line number in one text into what does not move between texts: the verse
    reference. Validators print locations as `file.txt:1754` or `->694`; line numbers
    shift by hundreds once a regeneration adds lines, so without this every such
    violation reads as cleared-and-new. (The line's words are NOT part of the identity:
    a re-broken line still carrying the same violation in the same verse persists.)"""

    def __init__(self, text_dir):
        self.lines = {}                                  # book id -> list of lines
        for f in Path(text_dir).glob("*-v5.txt"):
            b = book_id(f.name)
            if b:
                self.lines[b] = f.read_text(encoding="utf-8").splitlines()

    def at(self, book, n):
        L = self.lines.get(book)
        if not L or not 1 <= n <= len(L):
            return f"{book}:?{n}"
        ref = next((L[i].strip() for i in range(n - 1, -1, -1)
                    if re.fullmatch(r"\d+:\d+", L[i].strip())), "?")
        return f"{book} {ref}"

    def apply(self, rec):
        def loc(m):
            name = m.group(1)
            b = book_id(name + ".txt") or name
            lo = int(m.group(2))
            hi = int(m.group(3)) if m.group(3) else lo
            return " / ".join(self.at(b, k) for k in range(lo, hi + 1))
        rec = LOC_RE.sub(loc, rec)
        tag = BOOK_TAG_RE.match(rec)
        if tag:
            rec = ARROW_RE.sub(lambda m: "-> " + self.at(tag.group(1), int(m.group(1))), rec)
        return rec


SENT_RE = re.compile(r"\bsent=(\d+)\b")


class SentAnchor:
    """Turns `sent=N` in a `[book]`-tagged record into the verse its sentence starts in.
    Sentence numbers are the parse's own: two parses of the same text number them
    differently (1 Ne 8:2 is sent=211 on llm-direct, sent=208 on v0-cache-conllu), so
    without this every violation reads as cleared-and-new in a parse comparison. Same
    parse on both sides (a text comparison): harmless, the verse is just as stable."""

    def __init__(self, text_dir, conllu_dir, anchor):
        self.text_dir, self.conllu_dir, self.anchor, self.maps = Path(text_dir), Path(conllu_dir), anchor, {}

    def verse(self, book, sid):
        if book not in self.maps:
            sys.path.insert(0, str(REPO / "5-machinery"))
            from validators.parsing.line_mapping import build_line_map, load_conllu
            v2 = next((f for f in self.text_dir.glob("*-v5.txt") if book_id(f.name) == book), None)
            cu = self.conllu_dir / f"{book}.conllu"
            m = {}
            if v2 and cu.exists():
                lm = build_line_map(v2, cu)
                for s in load_conllu(cu):
                    ln = next((lm[(s.sent_id, t.id)] for t in s.tokens if (s.sent_id, t.id) in lm), None)
                    if ln:
                        m[s.sent_id] = self.anchor.at(book, ln)
            self.maps[book] = m
        return self.maps[book].get(sid)

    def apply(self, rec):
        tag = BOOK_TAG_RE.match(rec)
        if not tag:
            return rec
        return SENT_RE.sub(lambda m: "@" + (self.verse(tag.group(1), m.group(1)) or f"sent?{m.group(1)}"), rec)


HEADER_DECOR_RE = re.compile(r"^-{2,}\s*(.*?)\s*-{2,}$")       # --- STRONG-SPLIT-CANDIDATE (first 8) ---
RULE_LINE_RE = re.compile(r"^[-=_\s]+$")                         # ------ / ====== separators
COUNT_LINE_RE = re.compile(r"^\s*\[[A-Z][A-Z-]*\]\s*:\s*\d+")    # "[PASS]:   2 (...)" - a summary count, no record
PASS_BUCKET_RE = re.compile(r"(?<![A-Za-z])(?:PASS|PASSED|CORRECT|COMPLIANT|EXEMPT|EXEMPTED)(?![A-Za-z])")


def bucket_of(ln):
    """The bucket a section header line names, else None. A header is an UNINDENTED line that is not
    a record: `--- NAME ---`, or a line ending in `:` ("PASS instances (sample, first 10):").
    Parentheticals holding a digit ("(first 5)", "(10: 5 strong, 5 review)") are dropped, so a
    header's counts changing between texts never changes the bucket."""
    ln = ln.lstrip("﻿").rstrip()
    if not ln or ln[0].isspace():
        return None
    s = ln.strip()
    if s.startswith(("RESULT", "{")) or RULE_LINE_RE.match(s) or RECORD_RE.search(ln):
        return None
    m = HEADER_DECOR_RE.match(s)
    if m:
        body = m.group(1)
    elif s.endswith(":"):
        body = s[:-1]
    else:
        return None
    body = re.sub(r"\([^()]*\d[^()]*\)", " ", body)
    body = re.sub(r"\s+", " ", body).strip(" :")
    return body or None


def is_pass_bucket(bucket):
    """A PASS-type bucket: its records are instances that already conform, not violations
    (validate_rule_28_ud "PASS instances", validate_rule_27_* "STRONG-SPLIT-CORRECT")."""
    return bool(bucket) and bool(PASS_BUCKET_RE.search(bucket))


def record_lines(out, jsonl, anchor=None, sent_anchor=None):
    """Every record of a validator's output as (identity, text, bucket, raw line). identity =
    "<bucket> | <text>" under a header, else the text alone; text = the record with its line
    numbers removed and its locations anchored on verses."""
    recs, bucket = [], None
    for ln in out.splitlines():
        s = ln.strip()
        b = bucket_of(ln)
        if b is not None:
            bucket = b
            continue
        if jsonl and s.startswith("{"):
            try:
                d = json.loads(s)
                t = json.dumps({k: v for k, v in sorted(d.items()) if "line" not in k.lower()}, ensure_ascii=False)
            except json.JSONDecodeError:
                continue
        elif RECORD_RE.search(ln) and not s.startswith(("RESULT", "=")) and not COUNT_LINE_RE.match(ln):
            if anchor is not None:
                s = anchor.apply(s)
            if sent_anchor is not None:
                s = sent_anchor.apply(s)
            t = re.sub(r"\s+", " ", LINE_NO_RE.sub("", s)).strip()
        else:
            continue
        recs.append((f"{bucket} | {t}" if bucket else t, t, bucket, ln))
    return recs


def records(out, jsonl, anchor=None, sent_anchor=None):
    """The VIOLATION identities of an output (records under a PASS-type bucket left out)."""
    return [i for i, _t, b, _l in record_lines(out, jsonl, anchor, sent_anchor) if not is_pass_bucket(b)]


def passes(out, jsonl, anchor=None, sent_anchor=None):
    """text -> PASS bucket, for the records under a PASS-type bucket (to name a move)."""
    return {t: b for _i, t, b, _l in record_lines(out, jsonl, anchor, sent_anchor) if is_pass_bucket(b)}


def diff_records(out_d, out_c, jsonl, anc_d=None, sanc_d=None, anc_c=None, sanc_c=None):
    """(new, cleared, moves) between two outputs of one validator. A move is a record whose text
    changed bucket: a violation on one side that was PASS on the other, or one violation bucket to
    another (it is then also one new + one cleared). moves: sorted (text, bucket before, bucket after)."""
    rl_d, rl_c = record_lines(out_d, jsonl, anc_d, sanc_d), record_lines(out_c, jsonl, anc_c, sanc_c)
    vd_ = Counter((b, t) for _i, t, b, _l in rl_d if not is_pass_bucket(b))
    vc_ = Counter((b, t) for _i, t, b, _l in rl_c if not is_pass_bucket(b))
    new_bt, cleared_bt = vc_ - vd_, vd_ - vc_
    bd, bc = {}, {}
    for _i, t, b, _l in rl_d:
        bd.setdefault(t, set()).add(b)
    for _i, t, b, _l in rl_c:
        bc.setdefault(t, set()).add(b)
    moves = set()
    for b_after, t in new_bt:                       # a violation now; in another bucket before
        for b_before in bd.get(t, ()):
            if b_before != b_after:
                moves.add((t, b_before, b_after))
    for b_before, t in cleared_bt:                  # a violation before; PASS now
        for b_after in bc.get(t, ()):
            if b_after != b_before and is_pass_bucket(b_after):
                moves.add((t, b_before, b_after))
    ident = lambda bt: f"{bt[0]} | {bt[1]}" if bt[0] else bt[1]
    new = Counter({ident(k): n for k, n in new_bt.items()})
    cleared = Counter({ident(k): n for k, n in cleared_bt.items()})
    return new, cleared, sorted(moves, key=lambda m: tuple("" if x is None else x for x in m))


SRC_WRAPPER = r"""
import sys
from pathlib import Path
real, srcfile, corpus = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [real] + sys.argv[4:]
code = compile(Path(srcfile).read_text(encoding="utf-8"), real, "exec")
if corpus == "-":
    exec(code, {"__name__": "__main__", "__file__": real})
else:
    g = {"__name__": "v", "__file__": real}
    exec(code, g)
    g["CORPUS_DIR"] = Path(corpus)
    rc = g["main"]()
    sys.exit(rc if isinstance(rc, int) else 0)
"""


def run_source(src_file, real_path, mode, text_dir, flat_dir, conllu_dir, extra):
    """run(), but with a validator's SOURCE from another file (e.g. `git show <rev>:<path>`), executed as if it
    sat at real_path (its own sys.path set-up then finds validators.parsing). For a set-diff of two validator
    versions on one text, and for the calibration's pinned validator."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", BOFM_FULL_REPORT="1")
    corpus = "-"
    args = []
    if mode == "v2dir":
        args = ["--published-dir", str(text_dir)]
    elif mode == "corpusdir":
        corpus = str(text_dir)
    elif mode == "env":
        env["BOFM_PUBLISHED_DIR"], env["BOFM_CONLLU_DIR"] = str(flat_dir), str(conllu_dir)
    cmd = [sys.executable, "-c", SRC_WRAPPER, str(real_path), str(src_file), corpus] + args + extra
    p = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=600)
    return p.returncode, (p.stdout or "") + "\n" + (p.stderr or "")


def git_materialize(rev, repo_dir, dst, binary=False):
    """Write every file of <rev>:<repo_dir> into dst (flat). Returns dst."""
    dst.mkdir(parents=True, exist_ok=True)
    names = subprocess.run(["git", "ls-tree", "--name-only", f"{rev}:{repo_dir}"], cwd=REPO, capture_output=True,
                           text=True, check=True).stdout.split()
    for n in names:
        blob = subprocess.run(["git", "show", f"{rev}:{repo_dir}/{n}"], cwd=REPO, capture_output=True, check=True).stdout
        (dst / n).write_bytes(blob)
    return dst


# FRAME_JOIN v2's release (120e969; its parent b168d5a): validate_rule_28_ud's nine PASS -> STRONG-SPLIT-CANDIDATE
# moves, found by the bucket-aware diff a550035 added (bucket_diff_rule28.py, retired into this script)
CALIB_BEFORE, CALIB_AFTER = "b168d5a", "120e969"
CALIB_R28_MOVES = {"1nephi 8:2", "1nephi 11:19", "1nephi 15:6", "2nephi 1:1", "2nephi 29:3", "2nephi 32:2",
                   "alma 8:23", "alma 22:15", "enos 1:12"}
CALIB_R28_SENTS = {f"[{b}] sent={s}" for b, s in (("1nephi", 207), ("1nephi", 301), ("1nephi", 444), ("2nephi", 0),
                                                   ("2nephi", 895), ("2nephi", 973), ("alma", 298), ("alma", 881),
                                                   ("enos", 13))}


def calibrate(git=True):
    """m23: the bucket-aware identity must (1) parse a planted report into the right buckets, and (2) show the nine
    known PASS -> STRONG-SPLIT-CANDIDATE moves of FRAME_JOIN v2's release. Returns the failures (empty = pass)."""
    fails = []
    before = ("﻿" + "=" * 20 + "\nBooks scanned:   1\n  PASS (already split):     2\n    [PASS]:    2  (already split)\n"
              "    [POTENTIAL-VIOLATION]:  1  (merged)\n\nSTRONG-SPLIT-CANDIDATE instances (first 5):\n" + "-" * 20 +
              "\n  [x] sent=2\n    speech verb: 'said' (lemma=say) line 4\n\nPASS instances (first 5):\n" + "-" * 20 +
              "\n  [x] sent=1\n    speech verb: 'said' (lemma=say) line 2\n  [x] sent=3\n\n"
              "--- STRONG-SPLIT-CORRECT (up to 5 samples) ---\n  [x] sent=9\nRESULT: violations=1\n")
    after = before.replace("line 4\n\nPASS instances (first 5):\n" + "-" * 20 + "\n  [x] sent=1",
                           "line 4\n  [x] sent=1\n\nPASS instances (first 5):\n" + "-" * 20)
    after = after.replace("first 5", "first 9")                      # a header's count changes: same bucket
    want_rl = [("STRONG-SPLIT-CANDIDATE instances | [x] sent=2", "STRONG-SPLIT-CANDIDATE instances"),
               ("PASS instances | [x] sent=1", "PASS instances"), ("PASS instances | [x] sent=3", "PASS instances"),
               ("STRONG-SPLIT-CORRECT | [x] sent=9", "STRONG-SPLIT-CORRECT")]
    got_rl = [(i, b) for i, _t, b, _l in record_lines(before, False)]
    ok = got_rl == want_rl and records(before, False) == ["STRONG-SPLIT-CANDIDATE instances | [x] sent=2"]
    print(f"calibration: planted report -> buckets {got_rl} -> {'OK' if ok else 'FAIL'}", flush=True)
    if not ok:
        fails.append("planted report parsed into the wrong buckets")
    new, cleared, moves = diff_records(before, after, False)
    ok = (list(new.elements()) == ["STRONG-SPLIT-CANDIDATE instances | [x] sent=1"] and not cleared
          and moves == [("[x] sent=1", "PASS instances", "STRONG-SPLIT-CANDIDATE instances")])
    print(f"calibration: planted PASS -> STRONG move -> new {list(new.elements())}, cleared {list(cleared.elements())}, "
          f"moves {moves} -> {'OK' if ok else 'FAIL'}", flush=True)
    if not ok:
        fails.append("planted PASS -> violation move not reported")
    new, cleared, moves = diff_records(after, before, False)
    ok = (not new and list(cleared.elements()) == ["STRONG-SPLIT-CANDIDATE instances | [x] sent=1"]
          and moves == [("[x] sent=1", "STRONG-SPLIT-CANDIDATE instances", "PASS instances")])
    print(f"calibration: planted STRONG -> PASS move (reverse) -> {'OK' if ok else 'FAIL'}", flush=True)
    if not ok:
        fails.append("planted violation -> PASS move not reported")
    if not git:
        print("calibration: the git check (b168d5a -> 120e969, rule_28_ud) SKIPPED (--no-git-calibration)", flush=True)
        return fails
    tmp = Path(tempfile.mkdtemp(prefix="violdiff-calib-"))
    try:
        val_rel = "5-machinery/validators/colometry/validate_rule_28_ud.py"
        src = tmp / "validate_rule_28_ud@120e969.py"
        src.write_bytes(subprocess.run(["git", "show", f"{CALIB_AFTER}:{val_rel}"], cwd=REPO, capture_output=True,
                                       check=True).stdout)
        cu = git_materialize(CALIB_AFTER, "data/parses/v0-cache-conllu", tmp / "conllu")
        outs, ancs = [], []
        for rev in (CALIB_BEFORE, CALIB_AFTER):
            from edition_paths import pregold_at      # pre-gold at the revision (before it existed: the same text)
            txt = git_materialize(rev, pregold_at(rev), tmp / rev / "v5")
            flat = tmp / rev / "flat"
            flat_copy(txt, flat)
            rc, out = run_source(src, REPO / val_rel, "env", txt, flat, cu, ["--verbose"])
            if "Traceback" in out:
                fails.append(f"rule_28_ud@{CALIB_AFTER} crashed on {rev}'s v5")
            anc = Anchor(txt)
            outs.append(out)
            ancs.append((anc, SentAnchor(txt, cu, anc)))
        new, cleared, moves = diff_records(outs[0], outs[1], False, *ancs[0], *ancs[1])
        got = {t.split("@", 1)[1] for t, b0, b1 in moves
               if b0 == "PASS instances" and b1 == "STRONG-SPLIT-CANDIDATE instances" and "@" in t}
        ok = got == CALIB_R28_MOVES
        print(f"calibration: {CALIB_BEFORE} -> {CALIB_AFTER} v5, rule_28_ud@{CALIB_AFTER}: PASS -> STRONG-SPLIT-CANDIDATE "
              f"moves {sorted(got)} -> {'OK' if ok else 'FAIL'}"
              + ("" if ok else f" (missing {sorted(CALIB_R28_MOVES - got)}, extra {sorted(got - CALIB_R28_MOVES)})"),
              flush=True)
        print(f"calibration: (same run) new {sum(new.values())}, cleared {sum(cleared.values())}, all moves {len(moves)}",
              flush=True)
        if not ok:
            fails.append("the nine FRAME_JOIN v2 PASS -> STRONG-SPLIT-CANDIDATE moves are not reported")
        # the same moves by the parse's own sentence ids (no anchor): the same parse on both sides, so they must agree
        raw = {t for t, b0, b1 in diff_records(outs[0], outs[1], False)[2]
               if b0 == "PASS instances" and b1 == "STRONG-SPLIT-CANDIDATE instances"}
        ok = raw == CALIB_R28_SENTS
        print(f"calibration: the same moves by sentence id {sorted(raw)} -> {'OK' if ok else 'FAIL'}", flush=True)
        if not ok:
            fails.append("the nine moves' sentence ids differ")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return fails


def count_of(out):
    m = RESULT_RE.search(out) or COUNT_RE.search(out)
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--json", default=None)
    ap.add_argument("--conllu-dir", default=str(REPO / "data" / "parses" / "v0-cache-conllu"))
    ap.add_argument("--candidate-conllu-dir", default=None,
                    help="parse for the candidate side (default: --conllu-dir); see the docstring")
    ap.add_argument("--only", default=None, help="substring filter on validator file names")
    ap.add_argument("--no-git-calibration", action="store_true",
                    help="skip the b168d5a -> 120e969 check (needs those commits); the planted check always runs")
    a = ap.parse_args()
    fails = calibrate(git=not a.no_git_calibration)
    if fails:
        print("calibration FAILED: " + "; ".join(fails), file=sys.stderr)
        return 2
    cand = Path(a.candidate).resolve()
    tmp = Path(tempfile.mkdtemp(prefix="violdiff-"))
    flat_dep, flat_cand = tmp / "deployed", tmp / "candidate"
    flat_copy(DEPLOYED, flat_dep)
    flat_copy(cand, flat_cand)
    anc_dep, anc_cand = Anchor(DEPLOYED), Anchor(cand)
    cand_cu = a.candidate_conllu_dir or a.conllu_dir
    sanc_dep, sanc_cand = SentAnchor(DEPLOYED, a.conllu_dir, anc_dep), SentAnchor(cand, cand_cu, anc_cand)
    # Calibration (m23): the sentence anchor must place (nearly) every sentence of a book on a
    # verse on both sides, else `sent=N` records would collapse to `sent?N` and diff as churn.
    for side, sa in (("deployed", sanc_dep), ("candidate", sanc_cand)):
        sa.verse("1nephi", "0")
        placed, total = len(sa.maps["1nephi"]), sum(1 for ln in (Path(sa.conllu_dir) / "1nephi.conllu")
                                                    .read_text(encoding="utf-8").splitlines() if ln.startswith("# sent_id"))
        print(f"sentence anchor, {side}: 1nephi {placed}/{total} sentences placed on a verse", flush=True)
        if total == 0 or placed / total < 0.99:
            print("calibration FAILED: sentence anchor cannot place the parse's sentences", file=sys.stderr)
            return 2

    retired = {"validate_m4_bofm_1_subject_orphan.py"}   # out of the gate (run_all.RETIRED, a48)
    vals = [p for sub in ("syntax", "colometry") for p in sorted((VAL / sub).glob("validate_*.py"))
            if p.name not in retired]
    if a.only:
        vals = [p for p in vals if a.only in p.name]
    rows, detail, scans = [], {}, {}
    for p in vals:
        src = p.read_text(encoding="utf-8", errors="replace")
        mode = mode_of(src)
        jsonl = "--jsonl" in src and "--verbose" not in src
        extra = ["--verbose"] if "--verbose" in src else (["--jsonl"] if jsonl else [])
        rc_d, out_d = run(p, mode, DEPLOYED, flat_dep, a.conllu_dir, extra)
        if mode == "docs":
            rows.append((p.name, mode, count_of(out_d), None, 0, 0, 0, 0))
            print(f"{p.name}: docs-only", flush=True)
            continue
        rc_c, out_c = run(p, mode, cand, flat_cand, cand_cu, extra)
        scans[p.name] = {"deployed": scanned_of(out_d), "candidate": scanned_of(out_c)}
        rd = Counter(records(out_d, jsonl, anc_dep, sanc_dep))
        rcands = Counter(records(out_c, jsonl, anc_cand, sanc_cand))
        new, cleared, moves = diff_records(out_d, out_c, jsonl, anc_dep, sanc_dep, anc_cand, sanc_cand)
        rows.append((p.name, mode, count_of(out_d), count_of(out_c), sum(rd.values()),
                     sum(rcands.values()), sum(new.values()), sum(cleared.values())))
        detail[p.name] = {"new": sorted(new.elements()), "cleared": sorted(cleared.elements()),
                          "moves": [list(m) for m in moves],
                          "scanned": scans[p.name],
                          "errors": [x for x, rc, o in (("deployed", rc_d, out_d), ("candidate", rc_c, out_c))
                                     if rc == -1 or "Traceback" in o]}
        print(f"{p.name}: count {count_of(out_d)} -> {count_of(out_c)}; records {sum(rd.values())} -> "
              f"{sum(rcands.values())}; new {sum(new.values())}, cleared {sum(cleared.values())}, "
              f"bucket moves {len(moves)}", flush=True)

    R = ["# Per-violation comparison — deployed text vs candidate", "",
         f"Candidate: `{cand}`. Parse, deployed side: `{a.conllu_dir}`; candidate side: `{cand_cu}`. Produced by "
         "`5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own "
         "total; *records* = individual violations captured; *new* / *cleared* = violations "
         "present only in the candidate / only in the deployed text (line numbers ignored).", "",
         "| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |",
         "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        R.append("| " + " | ".join("" if x is None else str(x) for x in r) + " |")
    R += ["", "**Scanned** (the validator's own `Books/Files scanned` line; `[skip]` = books it skipped):", "",
          "| validator | scanned deployed | scanned candidate | skips deployed | skips candidate |",
          "|---|---:|---:|---:|---:|"]
    for name, sc in scans.items():
        (nd, kd), (nc, kc) = sc["deployed"], sc["candidate"]
        R.append(f"| {name} | {'' if nd is None else nd} | {'' if nc is None else nc} | {kd} | {kc} |")
    errs = {k: v["errors"] for k, v in detail.items() if v["errors"]}
    if errs:
        R += ["", "**Runs that errored or timed out:** " + "; ".join(f"{k} ({', '.join(v)})" for k, v in errs.items())]
    for name, d in detail.items():
        for side in ("new", "cleared"):
            if d[side]:
                R += ["", f"### {name} — {len(d[side])} {side}", ""] + [f"- {x}" for x in d[side][:40]]
                if len(d[side]) > 40:
                    R.append(f"- … {len(d[side]) - 40} more (see the JSON)")
        if d["moves"]:
            R += ["", f"### {name} — {len(d['moves'])} bucket moves (record, deployed bucket -> candidate bucket)", ""]
            R += [f"- {t}: {b0} -> {b1}" for t, b0, b1 in d["moves"][:40]]
            if len(d["moves"]) > 40:
                R.append(f"- … {len(d['moves']) - 40} more (see the JSON)")
    Path(a.out).write_text("\n".join(R) + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"rows": rows, "detail": detail}, indent=1, ensure_ascii=False),
                                encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print("report:", a.out)


if __name__ == "__main__":
    sys.exit(main())
