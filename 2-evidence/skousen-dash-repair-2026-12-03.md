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

## Cross-check against atu-nlp-wiki's extractor (cde474a)

`5-machinery/scripts/skousen_crosscheck.py`: our repaired file against the wiki's extractor, which reads the PDF directly (`sk.tsv`). Aligned by text, not label, because the extractor's labels slip around Enos / Jarom / Omni.

- **Before settling:** 99.3% break agreement (27,545 shared breaks; 99 ours only, 90 extractor only; 136 verses).
- **Settled from the extractor (`--settle`):** 35 of the 42 unresolved dash sites. Where ours broke after a glued *a--b* and the extractor breaks after *a*, the break moves before *b*.
- **After:** **99.6%** agreement (27,580 shared; 64 ours only, 55 extractor only; 104 verses). The remaining differences cluster in Omni 1:26–30 (the extractor's known label slip) and in scattered single breaks. Per atu-nlp-wiki, a disagreement there is something to look at on the rendered page, not proof either way.
- **Dash-glued line ends left in our file: 8.** One is confirmed as printed; 7 are still unresolved.

**The dash sites still open** (a line in our derived file ends in a dash-glued token). Neither the adjacent-line match nor the extractor's `--settle` could resolve them; each needs a look at the rendered page:
- 1 Ne 10:17, 2 Ne 26:8, Jacob 5:48, Mosiah 11:20, Alma 46:24, Mormon 8:20 (6; the extractor disagrees with our break in each). Alma 1:29 was settled by hand from the PDF (*stood in need: / abundance*; our *need-- / an abundance*), as atu-method's over-merge lens pointed out;
- Alma 5:51 is the one confirmed as printed (the extractor agrees).

Every Skousen figure from here on reads this settled file, at commit 20a597f.
