# Design note: re-weigh input breaks at ruled join-default sites (§7.3 gate before code)

**Why.** atu-method 009daf8 (filed under UNLICENSED_INPUT_BREAK): *"While input breaks are never re-weighed, no join-default ruling (w115 (a), w121 (b), w118, w123 (a)) can join a break already on the page."* The case that showed it is 1 Ne 3:5. Under SEAM_W121 the seam "saying / it is a hard thing which I have required of them" is weighed, not barred; the content clause is short and its witness (Skousen) joins it. But the published break is the generator's input break, and the engine keeps it.

**What the engine does now** (`seam_sim.py`, read this day): `_simulate_once` (l.5804) lays out each input line on its own. It calls `split_line(v, a, b, band)` on that line's span and only ever adds breaks inside it. A break between two input lines is never a candidate, so no weight, join-default or ruling can remove it.

## Proposal

**One switch, `SEAM_REWEIGH_JD`, default off.**

**What it does.** A pre-pass in `_simulate_once`, before the per-line layout. For each input break *k* between lines *Lᵢ* and *Lᵢ₊₁*:
1. Score the seam at *k* inside the joined span *Lᵢ + Lᵢ₊₁*, with the same `score()` and the same switches as any seam.
2. **Join the two lines** only if all of these hold:
   - **(a)** the seam's reasons carry a **ruled join-default**: w115 (a) performative, w121 (b) indirect speech, a21 / JD_PURPOSE as kept by m119 (a) and m122, w123 (a)'s trailing reason or purpose phrase, and w118 once built;
   - **(b)** that join-default **holds** at the joined span under FW-CALIB's mechanism, the same test `split_line` applies (l.4613-4641): the positive signs fall short of 2, or of 1 past `JD_ONSET`, and for JD_PURPOSE m122's whole-line ceiling is not passed;
   - **(c)** the joined line is within the outer bound (`OUTER`; W102's syllable count when that ships);
   - **(d)** the verse is not held: no final pin, DRIFT_HELD entry, edition-flags hold, DASH_HELD, w102 review or w111 entry (holds still restore at publish).
3. The joined line is then laid out by `split_line` as usual, so any other licensed seam inside it is weighed as now.

**What it never does.**
- It never joins at a bar site, at an unlicensed input break (the rest of UNLICENSED_INPUT_BREAK, a separate fix), or at a seam with no ruled join-default.
- It never joins two sentences: the a51 "a frame that opens a new sentence inside a line still starts a line" stays.
- It never acts in a held verse.

**Order.** One pass, left to right, rejoining pairwise. A chain of three lines can collapse only if each break meets (a) to (d) on the span then current, and the outer bound stops it.

## Calibration (in-script; a failure refuses the run)

**Must-find:** with SEAM_W121 also on, 1 Ne 3:5 lays out "And now, behold thy brothers murmur, saying it is a hard thing which I have required of them;" on one line (its witness, Skousen, joins it).

**Must-nots:**
- an input break at a seam with no join-default stays;
- an input break at a bar site stays;
- a held verse's input break stays;
- Ether 13:20, past the outer bound, is not joined by this pass;
- a join-default the positive signs release stays broken: one of today's live released joins, named in the build note.

## Reach report

- The switch alone, against the shipped edition.
- Each join-default switch with it on and off: W115A, W121, and W118 once built.
- Every newly joined line is listed for the over-merge lens, with Skousen counts (his lines kept private) and the deciding join-default per line, from `reach_decider.py`.
- Provisional until the parse corrections fold in.

## Questions for the gate

1. a21 / JD_PURPOSE is included because m119 (a) and m122 keep it a ruled join-default. Should the pass reach every live purpose input break now? That could be a large reach. Or should it wait for W114's graded release?
2. The order is pairwise, left to right, on the span then current. Is that acceptable, or should each input break be judged once, on its own two lines only?
