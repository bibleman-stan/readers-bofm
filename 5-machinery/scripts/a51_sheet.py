"""a51 review sheet: "And it came to pass" on its own line (BOFM_A51). Dumps the corpus with the
switch off and on (a53_class2_sheet.py --dump), then writes 2-evidence/a51-aictp-frame-sheet-<date>.md:
counts, every place the frame YIELDS (stays with what follows), and a sample of the splits.
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/a51_sheet.py [--reuse]
"""
import json, os, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
PY = REPO / ".venv" / "Scripts" / "python.exe"
TMP = Path(os.environ.get("TEMP", "/tmp"))
AICTP = re.compile(r"^\W*(?:(?:and|but|now|thus)[\s,]+)*it\s+came\s+to\s+pass,?", re.I)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for flag in ("0", "1"):
        f = TMP / f"a51_{flag}.json"
        if "--reuse" in sys.argv and f.exists():
            continue
        subprocess.run([str(PY), str(REPO / "5-machinery/scripts/a53_class2_sheet.py"), "--dump", str(f)],
                       cwd=REPO, check=True, env=dict(os.environ, BOFM_A51=flag, PYTHONIOENCODING="utf-8"))
    A = json.loads((TMP / "a51_0.json").read_text(encoding="utf-8"))
    B = json.loads((TMP / "a51_1.json").read_text(encoding="utf-8"))
    pins = json.loads((REPO / "data/text-files/v4-editorial/overrides.json").read_text(encoding="utf-8"))
    frames = [(k, ln) for k, L in A.items() for ln in L if AICTP.match(ln)]
    split = [k for k in A if A[k] != B[k]]
    yields = [(k, ln) for k, ln in frames if ln in B[k]]
    live = [k for k in split if k not in pins]
    date = "2026-12-01"
    out = [f"# a51 — \"And it came to pass\" on its own line ({date})", "",
           "**Stan's ruling (2026-12-01, a51: *approved*):** adopt atu-nlp-wiki w4 — the formula is a "
           "bleached discourse frame-marker (a calque of Hebrew *wayehi*; Chafe's regulatory unit), not a "
           "thought, so it takes its own line, with *that* opening the line it frames. Built behind "
           "`BOFM_A51` (off); nothing is live until it is switched on.", "",
           "**The yield (mechanical):** the frame is not a sole arbiter. It stays with what follows when no "
           "discrete thought follows on that line — when the rest has no finite clause with a subject of its "
           "own (typically a time phrase whose clause is on the next line).", "",
           f"**Counts:** {len(frames)} lines open with the formula; **{len(frames) - len(yields)} split**, "
           f"**{len(yields)} yield**. {len(split)} verses change, {len(live)} of them not pinned (these "
           "would change on the site; pinned verses keep their pins until reconciled).", "",
           "## Every place the frame yields", ""]
    for k, ln in yields:
        out.append(f"- **{k}** — {ln}")
    out += ["", "*Known:* Mosiah 18:18 yields only because the parser reads *ordained* as a modifier, not "
            "the verb of \"Alma … ordained priests\" — a parse error, left visible rather than special-cased. "
            "The other yields are bare time phrases whose clause is on the next line.", "",
            "A frame that opens a new sentence inside a line starts its own line too (two independent "
            "sentences never share one): 1 Ne 7:16 \"… they were angry with me. / And it came to pass / that "
            "they did lay their hands upon me\".", ""]
    out += ["", "## A sample of the splits (every 25th changed verse)", ""]
    for k in split[::25]:
        new = [l for l in B[k] if l not in A[k]]
        out.append(f"- **{k}**{' *(pinned)*' if k in pins else ''} — " + " **/** ".join(new[:3]))
    path = REPO / "2-evidence" / f"a51-aictp-frame-sheet-{date}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(frames)} frames, {len(frames) - len(yields)} split, {len(yields)} yield; {len(split)} verses "
          f"({len(live)} live) -> {path}")


if __name__ == "__main__":
    main()
