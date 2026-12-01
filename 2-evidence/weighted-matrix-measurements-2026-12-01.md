# Weighted-model and boundary-matrix measurements — 2026-12-01

Workshop records for atu-nlp-wiki w20 and atu-method m46/m47/m49/m50. Offline only: nothing
here changed the published text.

**Gold:** the yardstick as re-marked by Stan on 2026-12-01 (documented in c607bc9;
`2-evidence/gold-remarks-2026-12-01.md`). **Rules:** the code at 70dcf32.

## 1. `weighted_model.py` — where may weights act?

- Split: verses sorted by reference; tune = even positions (89), test = odd positions (88).
  No random seed.
- Weights: equal, over CL, FO, VA, PA, AM, RC, LN, RG (definitions in `gold_revisit.py`).
- Threshold: tuned on the tune half only; θ = 3 for both A and B.

| condition (held-out half) | F1 | over-split | over-merge |
|---|---:|---:|---:|
| rules alone | 0.779 | 30 | 61 |
| A: weights act only at join-default sites | **0.793** | 36 | 52 |
| B: weights act at every licensed site | 0.592 | 193 | 47 |

## 2. `boundary_matrix.py gold` — the wiki's D1–D6 as graded from the parse

Full gold (177 verses): the matrix's thresholds are the wiki's proposals, not tuned, so no
split is needed. 1,012 sites graded: 351 at 5a, 360 at 5b, 301 outside the matrix.

| condition | F1 | over-split | over-merge |
|---|---:|---:|---:|
| rules alone | 0.785 | 73 | 113 |
| matrix (5a + 5b) | 0.783 | 114 | 88 |
| 5a alone | 0.783 | 114 | 88 |
| 5b tail-join as defined (D6 and D7, nothing positive beyond D1) | 0.785 | 73 | 113 — **never fires** |
| 5b one-sign tail-join (D6 alone; forbidden by m27) | 0.755 | 66 | 138 |

Findings:
- **The 5b tail-join as defined is empty.** D7 is not computable from the parse, and D2 (own
  content) is both a positive dimension and part of the guard, so no guarded site has
  "nothing positive beyond D1". Measured, the one-sign join loses 25 gold breaks: m27's
  ban is supported.
- **The register test is too broad.** 140 of the 177 gold verses read HEIGHTENED; the
  "direct address" feature fires on any *ye / thou* in reported speech. D4 then weighs 2
  almost everywhere, and the matrix gains 25 gold breaks while adding 41 the gold lacks.
  The definition is the wiki's to revise.
- Dimension fire rates at graded sites: D1 75%, D2 85%, D3 32%, D4 24%, D5 6%, D6 38%.
