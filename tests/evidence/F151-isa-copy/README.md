# F151: the Isaiah notes copied and their citations linked; with F150's corrected tables

Stan, 2026-12-28 (in ClAM's session): "the text of the note should be copy-pasteable"; "given this all came from Bible hub
or wherever, I want the citations hyperlinked". The tables are ClWiki's corrected ones (F150), taken whole from
atu-nlp-wiki 86658759.

What changed: `editions/isaiah_links.py` (ClAM's linker, atu-method reviews/2026-12-28-isaiah-notes/link_sources.py at
057f4e5, with `spans()` added); `isaiah.py` links each introduction's and name's citation and carries each note's links
in its mark; the page (`reader.html`) builds a note's links as elements, lets a note, a name, a heading or an
introduction be selected when the selection starts in one (`body.isa-copy`, set by where a press starts), and makes the
jump itself for a link to the address already shown.

| File | What it shows |
|---|---|
| `same.txt` (`f151_same.py`) | on the tables taken: the copy gives the same HTML as ClAM's program for every citation (690), the words unchanged; every citation shown (371) has links; the one "Skinner" outside a link is prose ("Skinner hears…"), the name being linked before it |
| `tables.txt` (`check_tables.py`, `sums-86658759.txt`) | the 20 tables equal ClWiki's sums, and against 225b4cd's only "text" (45 rows) and "source" (45 rows) change, the same rows |
| `isa-copy-new.txt` | `browser/isa-copy.mjs` on the build: all passed |
| `isa-copy-on-225b4cd.txt` | on 225b4cd: 6 checks fail (no links; a note cannot be copied) |
| `isa-copy-plant-*.txt` (`plant.py`, `plants.sh`, `run_isa.sh`) | each piece taken out alone fails its own checks: the CSS rule or the press listener (the note is not copied, 2), notes always selectable (the two verses take the note along, 2), no links built (12), no jump for a link to the address shown (2) |
| `isa-copy-plant-old-range.txt` | CodBM's review of 821e05b: at 390 px the two verses' selection, made from points, ran on to the page's footer and the check passed. The range is now made from the two verses' shown text, both ends checked, and the copy must hold no word found only in the verse before or after them, nor the footer; with the range from points put back (the test changed, not the page) that check fails (1) |

Run: `bash tests/evidence/F151-isa-copy/plants.sh . <work folder> <log folder>`.
