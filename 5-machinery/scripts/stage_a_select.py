"""Parse-audit fold, stage A (atu-method 2026-12-05: fold every verse whose overlay leaves its built lines byte-identical, all its
entries together). Reads the overlay files (in order), a default seam_sim run and a run with SEAM_L2_OVERLAY, and writes:

  <include.txt>   the verses with entries whose read-aloud (oral, the published band) lines are byte-identical - for
                  fold_overlay_to_v0.py --include
  <changed.md>    the verses with entries whose oral lines change, by book (stage B: atu-method's two lenses), with the silent
                  band's changed count beside it

    python 5-machinery/scripts/stage_a_select.py "<ov1;ov2;…>" <default_run> <overlay_run> <include.txt> <changed.md>

Calibration (m23): a verse planted with a changed line must land in changed, and an untouched verse in include; else exit 2.
"""
import os, re, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc


def verses_of(run, band):
    out = {}
    for f in sorted((Path(run) / band).glob("*.txt")):
        bk = re.sub(r"^\d+-|-2020.*$", "", f.stem).replace("_", "")
        for cv, L in sc.verses(f).items():
            out[f"{bk} {cv}"] = L
    return out


def split(cases, dflt, over):
    inc, chg = [], []
    for c in sorted(cases):
        (chg if dflt.get(c) != over.get(c) else inc).append(c)
    return inc, chg


def main():
    if len(sys.argv) < 6:
        print(__doc__); sys.exit(2)
    ovs, d_run, o_run, inc_p, chg_p = sys.argv[1].split(os.pathsep), sys.argv[2], sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5])
    cases, orig = set(), {}
    for p in ovs:
        doc = json.loads(Path(p).read_text(encoding="utf-8"))
        for e in (doc.get("corrections") or doc.get("entries") or []):
            k = e["case"].replace("-", "").replace("_", "")
            cases.add(k); orig[k] = e["case"]          # the overlay's own key, which the fold's --include matches
    d_o, o_o = verses_of(d_run, "oral"), verses_of(o_run, "oral")
    d_s, o_s = verses_of(d_run, "silent"), verses_of(o_run, "silent")
    # calibration
    probe = sorted(cases)[:2]
    fake = dict(o_o); fake[probe[0]] = (fake.get(probe[0]) or []) + ["planted"]
    i_, c_ = split(set(probe), d_o, fake)
    if probe[0] not in c_ or (len(probe) > 1 and d_o.get(probe[1]) == o_o.get(probe[1]) and probe[1] not in i_):
        print("CALIBRATION FAILED - the selector misplaces a planted change"); sys.exit(2)
    inc, chg = split(cases, d_o, o_o)
    inc_p.write_text("\n".join(orig[c] for c in inc) + "\n", encoding="utf-8")
    by_book = {}
    for c in chg:
        by_book.setdefault(c.split()[0], []).append(c.split()[1])
    sil = sum(1 for c in inc if d_s.get(c) != o_s.get(c))
    lines = ["# Parse-audit fold, stage A: verses whose read-aloud lines the corrections change (stage B, for the lenses)", "",
             f"Verses with entries: {len(cases)}; byte-identical in the read-aloud band (stage A, folded): {len(inc)} "
             f"(of which {sil} change only in the simulation-only silent band); with a read-aloud line diff: {len(chg)}.", "",
             "| book | verses with a line diff |", "|---|---|"]
    lines += [f"| {b} | {len(v)} |" for b, v in sorted(by_book.items())]
    lines += [""] + [f"- **{b}**: " + ", ".join(v) for b, v in sorted(by_book.items())]
    chg_p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"cases {len(cases)} | stage A {len(inc)} | line diff {len(chg)} | by book " + ", ".join(f"{b} {len(v)}" for b, v in sorted(by_book.items())))


if __name__ == "__main__":
    main()
