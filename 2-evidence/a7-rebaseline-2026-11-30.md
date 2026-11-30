# a7 re-baseline — 2026-11-30

The commit gate (`run_all.py --baseline-check`) compares one count per validator, so a
fix and a new break cancel out. Decision **a7**: build a per-violation comparison first,
then re-baseline from a known state. This is that record.

## What was compared

- **Deployed text** (before this commit) vs the **regenerated text** under Stan's
  2026-11-30 decisions (a1–a29), with the decisions **on** and, separately, **off**.
- Tool: `5-machinery/scripts/violation_diff.py`. Each violation is identified by
  validator + its record with the location turned into a **verse reference** (line
  numbers shift once lines are added; without that, every record read as
  cleared-and-new). Calibrated: deployed vs itself = 0 new / 0 cleared.
- Attribution: a violation new with the decisions on but absent with them off is
  **decision-caused**; one new in both is **code drift** since the deployed text was last
  generated (atu-method m15 scheduled this one-time regeneration).

## Findings

| class | where | verdict |
|---|---|---|
| Rule 6 (because) | 45 cleared, 2 new | improvement |
| Rule 17 (complement integrity) | 6 → 3, none new | improvement |
| Rule 7 (purpose clauses break) | 60 new | **drift** — present with decisions off too; the validator also predates a21 (trailing purpose joins by default) |
| insomuch-that, Rule 5 (equivalence *or*) | mostly drift | drift |
| Rule 23 date formulas | 6 new | **validator line-mapping artifacts** — the lines are whole (Mormon 2:16, 4:1 checked) |
| Rule 17_ud (3 new) | 1 Ne 2:2, 4:33; Alma 13:27 | **intended** — a2/a18 interjection ("commanded my father, / even in a dream, / that he should …") |
| if-frames, wo/even markers, amplifier close | Alma 22:18, 33:21; Ether 8:24; Mosiah 7:21, 27:6, 27:10; Alma 61:3 | **intended** (a12/a27, a2/a4, a18) |
| decision-caused defects | Mosiah 2:33 ("a / wo"), Mormon 9:11 (triad split), Alma 7:17 (pronoun *that* moved), Alma 46:18 (because inside a relative clause) | **fixed** in code before this commit |

## Parse repair (same commit)

The live parse (`data/parses/v0-cache/`) had 106 damaged sentence trees from the June
lever-2 waves (12 head loops, 94 with ≠ 1 root; counted independently here and in
atu-method). Repaired:

- **12 loops** — the head edits on each cycle reverted to the pre-lever-2 parse
  (45278ed), matched by character position. Verses that had shattered one word per line
  render whole again (2 Ne 27:3, 3 Ne 6:14, 3 Ne 20:45).
- **55 merged multi-root sentences** whose parts are continuous — split back into one
  sentence per root. Rendering-neutral in testing.
- **40 interleaved multi-root sentences — left as they are.** Every repair tried
  (re-attaching roots; cutting at the old boundaries; restoring the old sentences)
  merged lines somewhere (3 Ne 13:25, Mosiah 20:25, Ether 14:17). They render correctly
  today. Listed for atu-method.

Shipped renderings the repair moves: 2 Ne 27:3 (23 one-word fragments → 10 lines),
Helaman 13:19 ("… unto me / save it be the righteous").

## Measured effect of the regeneration

Lines 16,512 → 16,987; about 1,280 of 6,604 verses change; verses gaining lines
outnumber those losing lines about 2 : 1. Gold yardstick (rules alone, 177 verses):
F1 0.727 → 0.764, over-merge 165 → 134 — see `gold-score-2026-11-30.md`.

## Then

`run_all.py --update-baseline` was run on this text; the validators print every record
under `BOFM_FULL_REPORT=1` so the next comparison can diff them individually.
