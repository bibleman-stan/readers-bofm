# The derived Skousen file's dash blind spot, repaired; Skousen figures re-run (2026-12-03)

**Found by** atu-method, checking the printed edition (raw/Skousen-2009-full.pdf). Our text glues *people--Repent* into one token where Skousen prints *people, saying: / Repent ye,*. The derived file (`data/text-files/v1-skousen-breaks/`, local and gitignored) could not place his break inside the token and moved it after it. That is the A1 blind spot again, this time in the witness.

**Repair** (`5-machinery/scripts/fix_skousen_dash.py`, run against `pdftotext -layout` of the PDF): for each derived line ending in a dash-glued token *a--b*, the printed lines decide.
- **238 repaired:** a printed line ends at *a* and the next begins with *b*.
- **1 confirmed** as derived.
- **42 unresolved:** no adjacent printed-line match. They are left as they were and listed by the script; a cross-check against atu-nlp-wiki's extractor is asked.
- Calibration (in-script) passes: Alma 8:29 *saying-- / Repent ye,* and Alma 20:5 *me-- / Go*.

**Re-run on the repaired file** (overridden and pinned verses left out where stated):

| figure | before | after |
|---|---|---|
| A1 dash split, against flag off | 0 toward / 50 away | **39 toward / 11 away** |
| bar_audit speech frame, Skousen breaks too | 1,162 of 1,254 | 1,183 of 1,254 |
| bar_audit complement | 101 of 110 | 103 of 110 |
| bar_audit with SEAM_QUOTE: speech frame / complement | 376 of 416 / 95 of 101 | 382 of 416 / 97 of 101 |
| SEAM_QUOTE, against flag off (22 left out) | (was against v5) | 57 toward / 30 away |
| m119, against the current default (35 left out) | 229 / 27 | 229 / 27 |
| a68 (4 left out) | 108 / 58 | 105 / 61 |
| pin audit, shipped vs engine nearer Skousen | 179 / 83 | 183 / 78 |
| m105 bare / bare-aux / C2 reduced / D4 same-word | 94/12 · 11/3 · 33/12 · 5/2 | 89/12 · 11/3 · 33/10 · 5/2 |

Only A1 flips. Every other figure moves by under 2 points, or only by leaving the overridden verses out.
