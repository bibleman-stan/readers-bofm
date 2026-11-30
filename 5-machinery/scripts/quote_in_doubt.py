"""m37 (f): list every speech-verb complement the engine binds as reported speech because it
shows NO deictic coordinate either way (no own I/we/thou/ye, no vocative, no "that", no
colon frame). The framework calls these "in doubt" - they go to editorial review (v3/v4),
not to a silent default. The rendering is unchanged; this is the review list.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/quote_in_doubt.py --out 2-evidence/quote-in-doubt-2026-11-30.md
"""
import argparse, io, sys, contextlib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g          # noqa: E402
import bofm_decisions as d         # noqa: E402
from bofm_v1_fabric import _is_clause_head_mech  # noqa: E402

BOOKS = ['1nephi', '2nephi', 'jacob', 'enos', 'jarom', 'omni', 'words-of-mormon',
         'mosiah', 'alma', 'helaman', '3nephi', '4nephi', 'mormon', 'ether', 'moroni']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = []
    for b in BOOKS:
        with contextlib.redirect_stderr(io.StringIO()):
            verses, parsed = g.read_v0(b), g.parse_book(b)
        for (c, v), sents in sorted(parsed.items()):
            for s in sents:
                by_id = {int(t.id): t for t in s}
                for t in s:
                    if _is_clause_head_mech(t, by_id) and d._reported_not_quoted(t, by_id):
                        h = by_id.get(int(t.head))
                        sub = d._subtree(t, by_id)
                        lo, hi = min(x.start for x in sub), max(x.end for x in sub)
                        text = verses[(c, v)]
                        rows.append((b, c, v, (h.form if h else "?"), text[max(0, h.start - 40 if h else lo):hi]))
    # calibration: the case Stan asked about must be on the list
    assert any(b == "alma" and c == 11 and v == 26 for b, c, v, *_ in rows), "Alma 11:26 must be listed"
    R = ["# Reported or quoted? — speech-verb complements with no deictic coordinate", "",
         "atu-method m37 (f), Stan-ratified: a complement after a speech verb that shows no shift of "
         "speaker either way (no own *I / we / thou / ye*, no vocative, no *that*, no colon frame) is "
         "**in doubt** — for editorial review, not a silent default. The engine currently keeps these "
         "joined (Stan's call on Alma 11:26, \"Thou sayest there is a true and living God?\"). Each is "
         "listed for a look; mark any that should be a quotation on its own line.", "",
         f"{len(rows)} cases. Produced by `5-machinery/scripts/quote_in_doubt.py`.", ""]
    RULED = {("alma", 11, 26)}             # Stan ruled it joined, 2026-11-30 - not in doubt
    for b, c, v, verb, snippet in rows:
        tag = " — *already ruled: stays joined*" if (b, c, v) in RULED else ""
        R.append(f"- **{b} {c}:{v}** — *{verb}* … «{' '.join(snippet.split())}»{tag}")
    Path(a.out).write_text("\n".join(R) + "\n", encoding="utf-8")
    print(len(rows), "cases ->", a.out)


if __name__ == "__main__":
    main()
