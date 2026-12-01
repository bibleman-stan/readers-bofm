"""a53 Class 2 review sheet: every verse BOFM_A53H changes (heightened-register a30 members),
checked for guard cuts (guard_cuts.py) and short lines, written to
2-evidence/a53-class2-register-sheet-<date>.md. Reads the before/after dump made by running
the generator with the switch off and on (see --dump).
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/a53_class2_sheet.py
"""
import io, json, os, re, sys, contextlib, subprocess
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
PY = REPO / ".venv" / "Scripts" / "python.exe"
TMP = Path(os.environ.get("TEMP", "/tmp"))


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def dump(path):
    import bofm_generate as g
    out = {}
    for book in g.BOOKFILE:
        with contextlib.redirect_stderr(io.StringIO()):
            v0, parsed = g.read_v0(book), g.parse_book(book)
            for k in sorted(v0):
                out[f"{book} {k[0]}:{k[1]}"] = g.verse_atu_lines(v0[k], parsed.get(k, []))
    Path(path).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--dump":
        dump(sys.argv[2]); return
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    mode = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--mode=")), "sib")
    for flag in ("0", mode):
        if "--reuse" in sys.argv and (TMP / f"a53h_{flag}.json").exists():
            continue
        subprocess.run([str(PY), __file__, "--dump", str(TMP / f"a53h_{flag}.json")], cwd=REPO, check=True,
                       env=dict(os.environ, BOFM_A53H=flag, PYTHONIOENCODING="utf-8"))
    A = json.loads((TMP / "a53h_0.json").read_text(encoding="utf-8"))
    B = json.loads((TMP / f"a53h_{mode}.json").read_text(encoding="utf-8"))
    import bofm_generate as g
    import guard_cuts as gc
    pins = json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))
    changed = [k for k in A if A[k] != B[k]]
    rows, flags, cache = [], Counter(), {}
    pin_agree = pin_lack = 0
    for k in changed:
        book, cv = k.rsplit(" ", 1); c, v = map(int, cv.split(":"))
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                cache[book] = g.parse_book(book)
        sents = cache[book][(c, v)]
        before = set(); p = 0
        for ln in A[k][:-1]:
            p += len(al(ln)); before.add(p)
        notes, p = [], 0
        for ln in B[k][:-1]:
            p += len(al(ln))
            if p not in before:
                cut = gc.cut_at(sents, p)
                if cut:
                    notes.append(f"guard cut {cut[0]}"); flags["guard cut"] += 1
        for ln in B[k]:
            if len(ln.split()) < 3 and ln not in A[k]:
                notes.append(f"short line '{ln}'"); flags["short line"] += 1
        if k in pins and al(" ".join(pins[k])) == al(" ".join(B[k])):
            P, q = set(), 0
            for ln in pins[k][:-1]:
                q += len(al(ln)); P.add(q)
            q, newb = 0, set()
            for ln in B[k][:-1]:
                q += len(al(ln))
                if q not in before:
                    newb.add(q)
            pin_agree += len(newb & P); pin_lack += len(newb - P)
        rows.append((k, A[k], B[k], k in pins, notes))
    date = "2026-12-01"
    out = [f"# a53 Class 2 — heightened speech: series members with their own complement ({date})", "",
           "**Stan's ruling (2026-12-01, *Weigh by register*):** in heightened speech, a member of a "
           "series that shares one subject and carries its own object or complement takes a line, "
           "as a30 already does in narration; in plain narration a30 stands as it is. Built behind "
           "`BOFM_A53H` (off); nothing is live until it is switched on.", "",
           "**What the switch changes:** the one condition a30 adds for narration — both verbs in the "
           "past tense — is lifted inside a HEIGHTENED speech span (register v2, "
           "`5-machinery/scripts/register_spans.py`) for a member that is **parallel** to an earlier "
           "member. Everything else in a30 holds: a short verb + object pair stays together (Stan's "
           "Mosiah 18:10 \"serve him and keep his commandments\"), a series with a bare member or one "
           "shared auxiliary stays together (m37 (c)), a series inside a relative clause stays together.", "",
           "**Why parallel members only — the variants were measured, not chosen by taste.** Read through "
           "the matrix, *weigh by register* means parallelism counts in heightened speech (D4 × register "
           "weight, m47). Three readings were built and run through the self-consistency audit "
           "(`boundary_matrix.py audit`; share of decided sites on the minority side of a mixed score "
           "vector — lower is more consistent):", "",
           "| `BOFM_A53H` | which heightened members take a line | minority share |", "|---|---|---:|",
           "| off | none (a30 as it was) | 16.2% |",
           "| `1` | every member with its own complement | 16.6% — less consistent |",
           "| **`sib`** | **a third or later member: it repeats the relation of an earlier one (matrix D4)** | **16.0%** |",
           "| `frame` | `sib`, or a member repeating the first one's verb + object frame | 16.3% |", "",
           "`sib` is the one that makes the edition more consistent, and this sheet shows it. Caveat: the "
           "audit's D4 is graded the same way, so part of the gain is by construction; the grounding is the "
           "matrix's own rule (parallelism weighted by register) and the N=3 cliff (framework §2.1: a run "
           "of three or more keeps its lines). The second member of a pair is not counted as parallel by "
           "D4 today — whether it should be is a grading question for the wiki.", "",
           f"**Counts:** {len(changed)} verses change; {sum(1 for r in rows if not r[3])} of them are not "
           f"pinned (these would change on the site); {sum(1 for r in rows if r[3])} are pinned (the pin "
           f"stays until the pins are reconciled). In the pinned verses the new breaks agree with the "
           f"pin {pin_agree} times and the pin lacks them {pin_lack} times — the pins are one weight, not "
           "the arbiter (a53).", "",
           f"**Checks on every new break:** guard cuts (a word cut from its own clause's head): "
           f"{flags['guard cut']}; lines under 3 words: {flags['short line']}.", "",
           "## Every changed verse", ""]
    for k, a, b, pinned, notes in rows:
        tag = " *(pinned — pin unchanged)*" if pinned else ""
        out.append(f"### {k}{tag}" + (f" — ⚠ {'; '.join(notes)}" if notes else ""))
        out.append("")
        out.append("| before | after |")
        out.append("|---|---|")
        out.append(f"| {' / '.join(x.replace('|', '¦') for x in a)} | {'<br>'.join(x.replace('|', '¦') for x in b)} |")
        out.append("")
    out[2] = out[2].replace("`BOFM_A53H` (off)", f"`BOFM_A53H={mode}` (off by default)")
    path = REPO / "2-evidence" / f"a53-class2-register-sheet-{date}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(changed)} verses; flags {dict(flags)}; pin agree {pin_agree} lack {pin_lack} -> {path}")


if __name__ == "__main__":
    main()
