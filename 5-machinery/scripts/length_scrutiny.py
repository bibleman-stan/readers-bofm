"""Length scrutiny (framework §2, "Line length is a detector only"; atu-nlp-wiki w21, Stan
2026-12-01: "length is never a decider, but the cognitive implications of chafe are that after his
4-6 … 'what a person can hold in their head', there should be automatic scrutiny").

Two tiers, as the framework states them:
  (1) automatic - every published line longer than the focus span (English: SPAN words, Chafe-1994
      pp. 65, 69) is re-examined: every candidate site inside it is reported WITH THE REASON IT WAS
      JOINED (licensed but a join-default, or not licensed and why - e.g. a participial aside that
      m45 would admit). Reported in aggregate, by reason, so the classes show themselves.
  (2) human review - a line past the corpus's calibrated CEILING (the 95th percentile of the
      witness's line lengths - Skousen's sense-lines, local only; only the number is kept) goes to
      the review queue, listed in full with its inner sites.
Length never places or removes a break here; this only reports.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/length_scrutiny.py
"""
import io, json, re, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import boundary_matrix as bm   # noqa: E402

SPAN = 6                                   # English focus span, upper end (Chafe 4-6 words)
PCT = 95
V5 = REPO / "data" / "text-files" / "v5-published"
SKOUSEN = REPO / "data" / "text-files" / "v1-skousen-breaks"
VERSE = re.compile(r"^(\d+):(\d+)$")


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def read_lines(path):
    out, key = {}, None
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = VERSE.match(raw.strip())
        if m:
            key = (int(m.group(1)), int(m.group(2))); out[key] = []
        elif key and raw.strip():
            out[key].append(raw.strip())
    return out


def ceiling():
    n = sorted(len(l.split()) for f in sorted(SKOUSEN.glob("*.txt")) for L in read_lines(f).values() for l in L)
    return n[int(len(n) * PCT / 100)], len(n)


def reason(s):
    D, cat = s["D"], s["cat"]
    if s["layer"] == "5a":
        sc = D["D3"] + D["D4"] * s["w"] + D["D5"]
        if sc >= 2:
            return "licensed; the MATRIX SAYS BREAK (score >= 2) - not applied (the matrix is offline)"
        return f"licensed, join-default kept it (matrix score {sc} < 2)"
    if cat == "EMBEDDED":
        return "embedded complement / relative (binds by law)"
    if cat == "ELABORATING":
        return "descriptive participial / appositive - not licensed (m45 pending)"
    if D["D2"] == 0:
        return "bare - no complement or adjunct of its own"
    if cat == "PARATACTIC":
        return "coordinate with no subject or finite verb of its own (participial / shared-subject member)"
    if cat == "ENHANCING":
        return "non-finite adverbial (participle / infinitive) - not licensed"
    return f"not licensed ({cat.lower()})"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ceil, nsk = ceiling()
    assert 8 <= ceil <= 40, f"calibration: implausible ceiling {ceil}"
    by_reason, tier2, n_lines, n_over = Counter(), [], 0, 0
    ex = defaultdict(list)
    files = sorted(V5.glob("*-sb-v5.txt"))
    assert len(files) == len(g.BOOKFILE) == 15
    for f, book in zip(files, g.BOOKFILE):                  # 01-1_nephi … 15-moroni, canonical order
        with contextlib.redirect_stderr(io.StringIO()):
            v0, parsed = g.read_v0(book), g.parse_book(book)
        pub = read_lines(f)
        for key, lines in pub.items():
            if key not in v0 or al(" ".join(lines)) != al(v0[key]):
                continue
            n_lines += len(lines)
            with contextlib.redirect_stderr(io.StringIO()):
                sites, _reg, _f = bm.analyse(v0[key], parsed.get(key, []), lines, book, key)
            pos = 0
            for ln in lines:
                a, b = pos, pos + len(al(ln)); pos = b
                nw = len(ln.split())
                if nw <= SPAN:
                    continue
                n_over += 1
                inner = [s for s in sites if a < s["pos"] < b and not s["rules"]]
                rs = [reason(s) for s in inner]
                for r in rs:
                    by_reason[r] += 1
                    if len(ex[r]) < 4:
                        ex[r].append(f"{book} {key[0]}:{key[1]}")
                if nw > ceil:
                    tier2.append((nw, book, key, ln, rs))
    assert any(b == "mosiah" and k == (18, 4) for _, b, k, _, _ in tier2), \
        "calibration: Mosiah 18:4's long line must reach the review queue"
    tier2.sort(key=lambda x: -x[0])
    date = "2026-12-01"
    out = [f"# Length scrutiny ({date})", "",
           "Framework §2 / atu-nlp-wiki w21: length never decides; a line past the focus span is "
           "re-examined automatically, and one past the corpus ceiling goes to human review. This report "
           "places and removes nothing.", "",
           f"- Focus span (English, Chafe 4–6 words): **{SPAN} words**. Published lines: {n_lines}; over the "
           f"span: **{n_over}**.",
           f"- Ceiling: **{ceil} words** — the {PCT}th percentile of the witness's {nsk} sense-lines "
           f"(Skousen, local; only this number is kept). Lines past it: **{len(tier2)}** (the review queue below).", "",
           "## Tier 1 — why the sites inside over-span lines were joined", "",
           "| reason the site was joined | sites | examples |", "|---|---:|---|"]
    for r, n in by_reason.most_common():
        out.append(f"| {r} | {n} | {'; '.join(ex[r])} |")
    out += ["", f"## Tier 2 — the review queue: lines past {ceil} words, longest first", ""]
    for nw, book, key, ln, rs in tier2:
        rc = Counter(rs)
        inner = "; ".join(f"{n}× {r}" for r, n in rc.most_common()) or "no candidate site inside"
        out.append(f"- **{book} {key[0]}:{key[1]}** ({nw} words) — {ln}  \n  *inside:* {inner}")
    path = REPO / "2-evidence" / f"length-scrutiny-{date}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"span {SPAN}, ceiling {ceil} (p{PCT} of {nsk} witness lines); {n_over}/{n_lines} over span; "
          f"{len(tier2)} past ceiling -> {path}")
    for r, n in by_reason.most_common():
        print(f"  {n:>6}  {r}")


if __name__ == "__main__":
    main()
