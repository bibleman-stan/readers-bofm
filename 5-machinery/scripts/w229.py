"""atu-nlp-wiki w229 (Stan 2026-12-10): every opening clause of six syllables or more breaks before its main clause, as
an "if" clause does; short ones stay joined. Same shape as w211, with the other subordinators. Review only: not in the
publisher. Pins, Stan's override lines and w211-held.txt are skipped.

    python 5-machinery/scripts/w229.py <out.md>     reach report (writes no edition)

Not here: a "whoso / whatsoever" clause that is itself the subject (w253), and a participle opening (no subordinator),
which the report does not look for."""
import os, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "5-machinery/scripts"))
import w211  # noqa: E402
from w71_w222_counts import verses, line_starts  # noqa: E402
from w222_reach import new_layout  # noqa: E402
from w214 import al  # noqa: E402

OPENERS = {"because", "as", "since", "though", "although", "except", "unless", "while", "before", "until",
           "inasmuch", "insomuch", "notwithstanding", "whereas", "lest", "that", "inasmuch"}
# verses atu-method named: Stan's own lines keep a long opening joined there (m92)
NAMED = ["1nephi 10:3", "1nephi 10:11", "1nephi 12:19", "1nephi 15:20", "1nephi 15:33", "1nephi 16:1", "1nephi 17:48",
         "alma 8:19", "alma 22:6", "alma 22:15", "3nephi 19:1"]


def main(out_path):
    os.chdir(REPO)
    import seam_sim as S
    w211.OPEN = OPENERS
    skip = w211._skip()
    held = {x.split("#")[0].strip() for x in (REPO / "5-machinery/scripts/w211-held.txt").read_text(encoding="utf-8").splitlines()}
    would, out, errors = {}, [], []
    for key, lines, V, err in verses(None):
        if err:
            errors.append((key, err))
            continue
        if key in skip or key in held:
            continue
        cuts, starts = [], line_starts(lines)
        for o, sure, why, clause in w211.sites(S, V):
            if o in starts:
                continue
            if sure and new_layout(lines, [o]) is None:
                sure, why = False, "it would cut a set expression or a word"
            if sure:
                cuts.append(o)
            else:
                out.append((key, why, clause))
        if cuts:
            new = new_layout(lines, cuts)
            assert new and al(" ".join(new)) == al(" ".join(lines)), key
            if new != lines:
                would[key] = (lines, new)
    unprotected = [k for k in NAMED if k not in skip]
    show = lambda ls: [f"> {x}  " for x in ls]
    first = Counter()
    for _k, (old, new) in would.items():
        for i, ln in enumerate(new[:-1]):
            if ln not in old:
                w = [x.strip(",;:.'\"").lower() for x in ln.split()]
                first[next((x for x in w if x in OPENERS), "?")] += 1
    M = ["# A break after every long opening clause (w229; review only)", "",
         f"- Verses that would change: **{len(would)}**. Held as doubtful: {len(out)}.",
         f"- Named verses where Stan's lines keep an opening joined: {len(NAMED) - len(unprotected)} protected as pinned or "
         f"hand-set; **not protected: {', '.join(unprotected) or 'none'}**.", ""]
    M += [f"- opens with '{w}': {n}" for w, n in first.most_common()]
    M += ["", "## Would change", ""]
    for k, (old, new) in would.items():
        M += [f"**{k}**", "", "now:"] + show(old) + ["", "would be:"] + show(new) + [""]
    M += ["## Held", ""] + [f"- {k}: {why}: *{c}*" for k, why, c in out]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(M) + "\n", encoding="utf-8")
    print("would change", len(would), "| held", len(out), "| errors", len(errors), errors[:2])
    print("openers", first.most_common())
    print("not protected:", unprotected, "| of those, in the would-change list:", [k for k in unprotected if k in would])


if __name__ == "__main__":
    main(sys.argv[1])
