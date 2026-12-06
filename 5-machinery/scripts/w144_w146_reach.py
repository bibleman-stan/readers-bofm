"""Reach of a seam_sim switch (SEAM_W144 / SEAM_W146, 2-evidence/w144-w146-2026-12-06.md): every verse whose lines differ
between two build folders, both bands, with its old and new lines and Skousen's toward / away COUNT for the change
(skousen_column.compare). Read only.

Skousen's lineation is a third-party arrangement: his lines go only to the --private report (bom-reader-private); stdout and
<out.md> carry the public text's lines and counts only.

    python 5-machinery/scripts/w144_w146_reach.py <before_dir> <after_dir> <out.md> --private <skousen_report.md> [--title T]
"""
import sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import skousen_column as sc


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    before, after, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    private = Path(sys.argv[sys.argv.index("--private") + 1])
    title = sys.argv[sys.argv.index("--title") + 1] if "--title" in sys.argv else f"{before.name} -> {after.name}"
    md, priv = [f"### {title}\n"], ["# LOCAL ONLY - Skousen's lineation (third-party arrangement); never commit this file\n"]
    for band in ("oral", "silent"):
        rows, skipped = sc.compare(before / band, after / band, sc.SKOUSEN)
        by_ref = {r["ref"]: r for r in rows}
        changed = []
        for fb in sorted((before / band).glob("*.txt")):
            vb, va = sc.verses(fb), sc.verses(after / band / fb.name)
            book = re.sub(r"^\d+-|-2020.*$", "", fb.stem).replace("_", " ")
            changed += [(f"{book} {ref}", lb, va.get(ref, [])) for ref, lb in vb.items() if va.get(ref, []) != lb]
        t = sum(r["toward"] for r in rows); w = sum(r["away"] for r in rows)
        md.append(f"\n**{band}: {len(changed)} verses changed.** Skousen: breaks toward {t}, away {w} "
                  f"(compared {len(rows)}; words differ from his, not compared: {len(skipped)}"
                  f"{' - ' + ', '.join(skipped) if skipped else ''}).\n")
        priv.append(f"\n## {title} - {band}\n")
        for ref, lb, la in changed:
            r = by_ref.get(ref)
            mark = f"Skousen toward {r['toward']}, away {r['away']}" if r else "Skousen: not compared (words differ)"
            md.append(f"\n- **{ref}** ({mark})\n  - old:\n" + "".join(f"    - {x}\n" for x in lb) +
                      "  - new:\n" + "".join(f"    - {x}\n" for x in la))
            if r:
                priv.append(f"\n### {ref} - toward {r['toward']}, away {r['away']}\n\nSkousen:\n" +
                            "".join(f"    {x}\n" for x in r["skousen"]))
        print(f"{title} {band}: {len(changed)} verses; Skousen toward {t}, away {w}; not compared {len(skipped)}")
    out.write_text("".join(md), encoding="utf-8")
    private.parent.mkdir(parents=True, exist_ok=True)
    private.write_text("".join(priv), encoding="utf-8")


if __name__ == "__main__":
    main()
