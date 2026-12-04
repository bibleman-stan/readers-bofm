"""The PAIR class, verse by verse (atu-method, 2026-12-03: no rule yet; a join is a merge, so each is proposed and
audited first). For every published break the calibrated scan classes PAIR (v5_defect_scan.py): the v5 lines, the
proposed lines (that one break joined), and whether the cut pair is a bare two-member pair or sits inside a longer
coordination (the first noun is itself a member of a list, or the joined pair is followed by a further member).
Writes the committed list (no Skousen) and a private copy with Skousen's lines.

    PYTHONPATH=../atu-method python 5-machinery/scripts/pair_proposal.py <committed.md> <private.md>
"""
import sys, io, re, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seam_sim as ss, seam_probe as sp, bofm_generate as g, skousen_column as sc
import v5_defect_scan as vs

REPO = Path(__file__).resolve().parents[2]
V5 = REPO / "data/text-files/v5-published"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    pub, priv = Path(sys.argv[1]), Path(sys.argv[2])
    files = {re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+-|-2020.*$", "", f.stem)): f for f in V5.glob("*-v5.txt")}
    rows = []
    for book in g.BOOKFILE:
        f = files.get(re.sub(r"[^a-z0-9]", "", book))
        if f is None:
            continue
        with contextlib.redirect_stderr(io.StringIO()):
            parsed = g.parse_book(book)
        ss.apply_a61(book, parsed)
        V = sc.verses(f)
        skf = sc.skousen_file(f, sc.SKOUSEN)
        SK = sc.verses(skf) if skf else {}
        for cv, lines in V.items():
            c, v = map(int, cv.split(":"))
            sents = parsed.get((c, v), [])
            for kind, k in vs.classify(lines, sents):
                if kind != "PAIR":
                    continue
                prop = lines[:k - 1] + [lines[k - 1] + " " + lines[k]] + lines[k + 1:]
                # inside a longer list: the first noun is itself a conjunct, or a further member follows the pair
                bt = vs.boundary_tokens(lines, sents)
                _, (_, a, sa), _, _ = next(x for x in bt if x[0] == k)
                by, kids, span = sp._tree(sa)
                longer = (a.deprel or "").split(":")[0] == "conj" or sum(
                    1 for c_ in kids.get(int(a.head or 0), []) if (by[c_].deprel or "").split(":")[0] == "conj") > 1 \
                    or bool(re.match(r"^\W*(and|or)\b", lines[k + 1], re.I)) if k + 1 < len(lines) else False
                rows.append((f"{book} {cv}", lines, prop, "inside a longer list" if longer else "bare two-member pair",
                             SK.get(cv)))
    head = ("# The PAIR class, verse by verse: a proposal (2026-12-03)\n\n"
            "From the v5 defect scan: a pair of bare nouns cut by a line break. atu-method: no rule yet. A join is a "
            "merge, and over-merge is Stan's red line, so each verse is proposed and goes through both lenses before "
            "anything joins. Each entry: the v5 lines, the proposed lines (that one break joined), and whether the "
            "pair is bare or sits inside a longer list. Skousen's lines are in the private copy only.\n\n"
            f"**{len(rows)} verses:** {sum(r[3].startswith('bare') for r in rows)} bare pairs, "
            f"{sum(r[3].startswith('inside') for r in rows)} inside a longer list.\n\n")
    with open(pub, "w", encoding="utf-8") as fp, open(priv, "w", encoding="utf-8") as fq:
        fp.write(head); fq.write("# PRIVATE - with Skousen-2009's lines (third-party); never commit\n\n" + head)
        for ref, lines, prop, kind, sk in rows:
            block = f"### {ref} - {kind}\n**v5:**\n" + "".join(f"    {x}\n" for x in lines) + \
                    "**proposed:**\n" + "".join(f"    {x}\n" for x in prop)
            fp.write(block + "\n")
            fq.write(block + "**Skousen:**\n" + ("".join(f"    {x}\n" for x in sk) if sk else "    (not available)\n") + "\n")
    print(f"{len(rows)} verses -> {pub}; private -> {priv}")


if __name__ == "__main__":
    main()
