# w57 (d) in the simulation: which of Stan's marked lines change (2026-12-03)

**Asked by:** atu-nlp-wiki, on Stan's rulings:
- w57 (d): "w57 - d";
- w59 (a): "on w59 - 18:5, 18:28 both look correct in their longer form";
- w66 (1): a73 becomes a strong default.

The framework carries them in atu-method 08b55dd, 1564290 and 5165b1f. This is a measurement; the published edition does not change. The code sits behind `SEAM_W57D` in `5-machinery/scripts/seam_sim.py`. With the switch off, the output is byte-identical to the shipped preview: a full run differs from `data/text-files/v5-published/` in 0 of 15 files. The code commits with the ship.

## What is built

- **Clause seams (S-a), past 13 counted words.** The seam is taken unless a named keep-reason holds it. A keep-reason holds up to its word ceiling (`SEAM_W57D_CEIL`, 25 for now: the outer bound).
  - **V1:** the keep-reasons are the ratified join-defaults only.
  - **V2:** every named counterforce in the score is a keep-reason too.
- **Phrase seams.** w37 (5) stands: a phrase seam still needs a motivation. Past the outer bound, a phrase seam is taken only if its score with the last band's pressure reaches the threshold.
- **Frame formulas are not counted** (`frame_words_tok`): AICTP, a lone *behold*, and speech and performative frames (*I say unto you*, *thus saith the Lord*). Calibrated: "And behold, I say unto you" counts as 6 no-count words.
- **a73 as a strong default:** a line ending on the frame scores −4 instead of being barred (`SEAM_A73_PEN`). The four a73 calibration verses still pass.
- **BOFM-R7 folded to any verb** sits behind `SEAM_W57D_R7FOLD`, off by default (see below).
- **Calibration (m23):** under the switch, the simulation refuses to report unless Mosiah 18:5's line and 18:28's 18-word line stay whole.

## Stan's anchors, oral band, against the current engine

| variant | changes to Stan's breaks, a19 joins and must-nots | 18:5 | 18:28 |
|---|---|---|---|
| V1 | splits the must-not 18:1 "who had fled" | whole | split |
| **V2** | none (1 Ne 19:10: one fewer break beyond Stan's) | whole | **split before "and to those priests"** |
| V2, no pressure at any phrase seam | loses 18:9 "even until death", 18:10 "as a witness before him", 18:16, 18:2 ×2, 18:1, 1 Ne 19:10 ×6 | whole | whole |
| V2, no phrase pressure past the outer bound | loses 18:9, 18:10, 1 Ne 19:10 ×6 | whole | whole |

**18:28, corrected (atu-nlp-wiki, 2026-12-03).** The line Stan ruled on under w59 is the 18-word *of their own free will and good desires towards God, / and to those priests that stood in need,* (wiki 5fb0a1c, Pending l.34).
- The split before *of their own free will*, which the preview and every variant make, is the one he approved. Skousen makes it too. (Its sign, D4 (i) "repeats 'of'", pairs two phrases with different jobs: the right outcome for a weak reason.)
- **The break w59 (a) rejects is the one before *and to those priests*.** V2 and the shipped preview both take it, at exactly the threshold:
  - the seam is a rank-0 phrase seam (it scores as 1);
  - D4 (ii) "series of three or more" adds +1 (*to God / to those priests / to every needy soul*);
  - size pressure adds +3 (an 18-word line);
  - total 5, the threshold.
- The w59 text Stan saw scored that break 4. The series sign has fired there since then.
- The calibration now asserts that line, and V2 fails it.
- **The open method question (atu-method):** may size pressure lift a phrase seam that carries one motivation? The two pressure-only readings above say no. They keep 18:28 whole but lose Stan's own breaks at 18:9, 18:10 and 1 Ne 19:10.

**BOFM-R7 folded to any verb** sits behind `SEAM_W57D_R7FOLD`, off by default (see below).
- **Calibration (m23):** under the switch, the simulation refuses to report unless Mosiah 18:5's line and 18:28's 18-word line stay whole.

## Stan's anchors, oral band, against the current engine

| variant | changes to Stan's breaks, a19 joins and must-nots | 18:5 | 18:28 |
|---|---|---|---|
| V1 | splits the must-not 18:1 "who had fled" | whole | split |
| **V2** | none (1 Ne 19:10: one fewer break beyond Stan's) | whole | **split before "and to those priests"** |
| V2, no pressure at any phrase seam | loses 18:9 "even until death", 18:10 "as a witness before him", 18:16, 18:2 ×2, 18:1, 1 Ne 19:10 ×6 | whole | whole |
| V2, no phrase pressure past the outer bound | loses 18:9, 18:10, 1 Ne 19:10 ×6 | whole | whole |

**Why 18:28 splits.** The cause is not the length cost.
- Its published line, *And thus they should impart of their substance of their own free will and good desires towards God, and to those priests that stood in need,*, is 26 words. That is past the outer bound, so a split is forced.
- The split takes the phrase seam that carries one motivation: D4 (i), "parallel member: repeats 'of' in the same function". That sign pairs the partitive *impart of their substance* with the manner phrase *of their own free will*, which do different jobs.
- The shipped preview has the same split today.
- The two readings of w59 that stop it also remove Stan's own phrase breaks in long lines.

So no length-only reading satisfies every anchor. What separates 18:28 from 18:9 and 18:10 is whether the sign is valid. **The fix is a class fix to D4 (i). It is a method call, put to atu-method.**

**BOFM-R7 folded to any verb** (`SEAM_W57D_R7FOLD=1`) breaks the audited non-case Mosiah 18:25. The gather/worship misparse reads *to assemble* as the purpose of *worship*, and that reading becomes a keep-reason. This matches the measured precision of the parse's purpose call: 56% for any verb, against 80% for R7's motion test (`w57d-purpose-call-on-gold-2026-12-03.md`). The fold stays off until m112 is ruled.

**BOFM-R21 (w66 (2))** is outside the simulation's reach. The simulation starts from lines that already carry R21's own-line layout from the v1 fabric, so making R21 a weight means changing the fabric.

**Reproduce:**
`SEAM_W57D=V2 PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/seam_sim.py <out> --anchors`.
For one verse with its reasons: `5-machinery/scripts/w57d_probe.py mosiah 18:28`.
