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

Parse comparison (same text, two parses): `--candidate data/text-files/v5-published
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
A violation's identity = validator + its printed record with line numbers removed (line
numbers shift between texts; book, sentence id and words do not).
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
VAL = REPO / "5-machinery" / "validators"
DEPLOYED = REPO / "data" / "text-files" / "v5-published"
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


def records(out, jsonl, anchor=None, sent_anchor=None):
    recs = []
    for ln in out.splitlines():
        s = ln.strip()
        if jsonl and s.startswith("{"):
            try:
                d = json.loads(s)
                recs.append(json.dumps({k: v for k, v in sorted(d.items()) if "line" not in k.lower()},
                                       ensure_ascii=False))
            except json.JSONDecodeError:
                pass
        elif RECORD_RE.search(ln) and not s.startswith(("RESULT", "=")):
            if anchor is not None:
                s = anchor.apply(s)
            if sent_anchor is not None:
                s = sent_anchor.apply(s)
            recs.append(re.sub(r"\s+", " ", LINE_NO_RE.sub("", s)).strip())
    return recs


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
    a = ap.parse_args()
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
        new, cleared = rcands - rd, rd - rcands
        rows.append((p.name, mode, count_of(out_d), count_of(out_c), sum(rd.values()),
                     sum(rcands.values()), sum(new.values()), sum(cleared.values())))
        detail[p.name] = {"new": sorted(new.elements()), "cleared": sorted(cleared.elements()),
                          "scanned": scans[p.name],
                          "errors": [x for x, rc, o in (("deployed", rc_d, out_d), ("candidate", rc_c, out_c))
                                     if rc == -1 or "Traceback" in o]}
        print(f"{p.name}: count {count_of(out_d)} -> {count_of(out_c)}; records {sum(rd.values())} -> "
              f"{sum(rcands.values())}; new {sum(new.values())}, cleared {sum(cleared.values())}", flush=True)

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
    Path(a.out).write_text("\n".join(R) + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"rows": rows, "detail": detail}, indent=1, ensure_ascii=False),
                                encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print("report:", a.out)


if __name__ == "__main__":
    sys.exit(main())
