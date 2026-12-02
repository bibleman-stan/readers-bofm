"""m45 (framework §2.1 named class 1) - calibrate the detector on the framework's own worked
cases, then measure it over the corpus. Measures only: the switch BOFM_M45 stays off.

    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/m45_measure.py

Writes 2-evidence/m45-measure-2026-12-01.md: every aside the detector licenses (verse + the
aside's words; our own text only) and the in-doubt candidates counted by reason (v3/v4).
"""
import io, re, sys, contextlib
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / "5-machinery" / "scripts"))
import bofm_generate as g      # noqa: E402
import bofm_decisions as d     # noqa: E402

# (book, (c, v), the aside's head word, its first words) - from framework §2.1 class 1
MUST = [("mosiah", (18, 4), "received", "having received its name"),          # worked
        ("alma", (6, 7), "called", "being called after the man")]             # worked
MUST_NOT = [("1nephi", (11, 24), "going", "going forth"),                     # (vi) beheld
            ("2nephi", (16, 1), "sitting", "sitting upon a throne"),           # (vi) saw
            ("1nephi", (1, 4), "prophesying", "prophesying unto"),             # (ii) postposed subject of there came
            ("mosiah", (11, 22), "visiting", "visiting the iniquities"),       # (ii) predicate nominal
            ("helaman", (16, 10), "walking", "walking more circumspectly"),    # (ii) absolute, BOFM-R21
            ("moroni", (7, 11), "servant", "being a servant"),                 # (v) inside a subject
            ("alma", (35, 8), "man", "being a very wicked man"),               # (v) inside a subject
            ("mosiah", (23, 14), "walking", "walking in his ways"),            # (iv) identifies / the point
            ("1nephi", (1, 8), "singing", "singing and praising"),             # (iii) gerund after a preposition
            ("alma", (47, 27), "lying", "lying in his gore"),                  # (i)/(vi) main clause to come; found
            ("ether", (2, 1), "called", "being called after the mighty"),      # (vii) the break after fails
            ("alma", (32, 41), "looking", "looking forward"),                  # (ii) the subject's own activity
            ("mosiah", (18, 4), "infested", "having been infested")]           # nested -> v3/v4


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def find(book, cv, head, phrase, cache):
    if book not in cache:
        with contextlib.redirect_stderr(io.StringIO()):
            cache[book] = (g.read_v0(book), g.parse_book(book))
    v0, parsed = cache[book]
    text = v0[cv]
    at = al(text).index(al(phrase))
    off = 0
    for s in parsed[cv]:
        for t in s:
            if (t.form or "").lower() == head and off >= at:
                return t, {int(x.id): x for x in s}
            off += len(al(t.form or ""))
    raise AssertionError(f"calibration: head '{head}' not found in {book} {cv}")


def calibrate(cache):
    d.M45 = True
    try:
        for book, cv, head, phrase in MUST:
            t, by = find(book, cv, head, phrase, cache)
            assert d.descriptive_participial(t, by), f"calibration: must license {book} {cv} '{phrase}'"
        for book, cv, head, phrase in MUST_NOT:
            t, by = find(book, cv, head, phrase, cache)
            assert not d.descriptive_participial(t, by), f"calibration: must not license {book} {cv} '{phrase}'"
    finally:
        d.M45 = False


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cache = {}
    calibrate(cache)
    d.M45 = True
    licensed, doubt = [], Counter()
    for book in g.BOOKFILE:
        if book not in cache:
            with contextlib.redirect_stderr(io.StringIO()):
                cache[book] = (g.read_v0(book), g.parse_book(book))
        v0, parsed = cache[book]
        for cv in sorted(parsed):
            for s in parsed[cv]:
                by = {int(x.id): x for x in s}
                for t in s:
                    dl = []
                    if d.descriptive_participial(t, by, doubt=dl):
                        span = sorted(d._aside_span(t, by))
                        licensed.append((book, cv, " ".join(by[i].form for i in span if i in by)))
                    for reason, _f in dl:
                        doubt[reason] += 1
    d.M45 = False
    out = ["# m45 measured (2026-12-01)", "",
           "Framework §2.1 named class 1 (atu-method m45, ruled as m80/m81). The detector was rebuilt to the "
           "adopted text and passed its calibration on the framework's worked cases (2 it must license, "
           f"{len(MUST_NOT)} it must not). `BOFM_M45` stays off; nothing here changes the edition.", "",
           "**(iv) describe vs identify.** The text decides it on meaning, never on a comma or a modifier. The one "
           "case the words settle is a noun identified by its **name** (a proper noun, or a phrase ending in the "
           "name given it, \"a place which was called Mormon\"): a name already picks the thing out, so an aside "
           "can only describe it. Every other candidate is in doubt and goes to v3/v4 (m41), joined meanwhile.", "",
           "**Stacked vs nested.** An aside that follows an earlier aside may describe the same head (stacked) or a "
           "noun inside the earlier aside (nested); the words do not tell them apart, so both are in doubt. This "
           "includes Mosiah 18:4's second aside \"being in the borders of the land\", which the framework's worked "
           "example sets on its own line: that line is v4's call, not the detector's.", "",
           f"## Licensed: {len(licensed)} asides", ""]
    out += [f"- {b} {c}:{v} — {w}" for b, (c, v), w in licensed]
    out += ["", "## In doubt (v3/v4), by reason", ""] + [f"- {r}: {n}" for r, n in doubt.most_common()]
    path = REPO / "2-evidence" / "m45-measure-2026-12-01.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"calibration passed; licensed {len(licensed)}; doubt {dict(doubt)} -> {path}")


if __name__ == "__main__":
    main()
