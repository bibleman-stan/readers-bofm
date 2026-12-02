"""Per-violation comparison of every validator: deployed text vs a candidate (decision a7).

`run_all.py --baseline-check` compares one COUNT per validator, so a fix and a new break
cancel out and the gate cannot tell an intended change from a regression. This runs each
validator on both texts, keeps every individual violation, and reports which are NEW in
the candidate and which CLEARED — the per-violation set-diff a7 requires before any
re-baseline.

    py -3 5-machinery/scripts/violation_diff.py --candidate <dir> --out <report.md>

<dir> holds the 15 book files under their deployed names (e.g. 01-1_nephi-2020-sb-v5.txt),
as `regen_to_dir.py` writes them. Both sides use the same parse (--conllu-dir, default
the validators' own default, data/parses/llm-direct), so only the text differs.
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
BOOK_TAG_RE = re.compile(r"^\s*\[([\w-]+)\]")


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


def records(out, jsonl, anchor=None):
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
    ap.add_argument("--conllu-dir", default=str(REPO / "data" / "parses" / "llm-direct"))
    ap.add_argument("--only", default=None, help="substring filter on validator file names")
    a = ap.parse_args()
    cand = Path(a.candidate).resolve()
    tmp = Path(tempfile.mkdtemp(prefix="violdiff-"))
    flat_dep, flat_cand = tmp / "deployed", tmp / "candidate"
    flat_copy(DEPLOYED, flat_dep)
    flat_copy(cand, flat_cand)
    anc_dep, anc_cand = Anchor(DEPLOYED), Anchor(cand)

    retired = {"validate_m4_bofm_1_subject_orphan.py"}   # out of the gate (run_all.RETIRED, a48)
    vals = [p for sub in ("syntax", "colometry") for p in sorted((VAL / sub).glob("validate_*.py"))
            if p.name not in retired]
    if a.only:
        vals = [p for p in vals if a.only in p.name]
    rows, detail = [], {}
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
        rc_c, out_c = run(p, mode, cand, flat_cand, a.conllu_dir, extra)
        rd, rcands = Counter(records(out_d, jsonl, anc_dep)), Counter(records(out_c, jsonl, anc_cand))
        new, cleared = rcands - rd, rd - rcands
        rows.append((p.name, mode, count_of(out_d), count_of(out_c), sum(rd.values()),
                     sum(rcands.values()), sum(new.values()), sum(cleared.values())))
        detail[p.name] = {"new": sorted(new.elements()), "cleared": sorted(cleared.elements()),
                          "errors": [x for x, rc, o in (("deployed", rc_d, out_d), ("candidate", rc_c, out_c))
                                     if rc == -1 or "Traceback" in o]}
        print(f"{p.name}: count {count_of(out_d)} -> {count_of(out_c)}; records {sum(rd.values())} -> "
              f"{sum(rcands.values())}; new {sum(new.values())}, cleared {sum(cleared.values())}", flush=True)

    R = ["# Per-violation comparison — deployed text vs candidate", "",
         f"Candidate: `{cand}`. Parse for both sides: `{a.conllu_dir}`. Produced by "
         "`5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own "
         "total; *records* = individual violations captured; *new* / *cleared* = violations "
         "present only in the candidate / only in the deployed text (line numbers ignored).", "",
         "| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |",
         "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        R.append("| " + " | ".join("" if x is None else str(x) for x in r) + " |")
    errs = {k: v["errors"] for k, v in detail.items() if v["errors"]}
    if errs:
        R += ["", "**Runs that errored or timed out:** " + "; ".join(f"{k} ({', '.join(v)})" for k, v in errs.items())]
    for name, d in detail.items():
        if d["new"]:
            R += ["", f"### {name} — {len(d['new'])} new", ""] + [f"- {x}" for x in d["new"][:40]]
            if len(d["new"]) > 40:
                R.append(f"- … {len(d['new']) - 40} more (see the JSON)")
    Path(a.out).write_text("\n".join(R) + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"rows": rows, "detail": detail}, indent=1, ensure_ascii=False),
                                encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print("report:", a.out)


if __name__ == "__main__":
    sys.exit(main())
