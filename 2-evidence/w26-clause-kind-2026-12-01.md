# w26 — graded clause kind and continuity at join-default sites (held-out half)

**Agreement with Stan's marks, gold version d2c7adc74072** (sha256 of the yardstick file, as re-marked 2026-12-01) — not accuracy (w27). Tune = even refs, test = odd refs (88 verses); length is no term (w21).

| condition | fitted on the tune half | held-out F1 | WindowDiff (lower is better) | over-split | over-merge |
|---|---|---:|---:|---:|---:|
| rules alone | - | 0.779 | 0.164 | 30 | 61 |
| matrix 5a as drafted (theta fit) | W={} theta=4 | 0.780 | 0.163 | 31 | 60 |
| (a) graded D1 | W={'PARATACTIC': -1, 'ENHANCING': -1, 'ELABORATING': 2} theta=3 | 0.786 | 0.159 | 31 | 58 |
| (b) D6 in 5a | W={} theta=4 | 0.780 | 0.163 | 31 | 60 |
| (c) graded D1 + D6 | W={'PARATACTIC': 1, 'ENHANCING': -1, 'ELABORATING': 2} theta=3 | 0.786 | 0.159 | 31 | 58 |

Bootstrap (2,000 resamples of the 88 held-out verses, seed 20261201): F1(graded D1) − F1(rules) = +0.007, 95% interval **[-0.002, +0.019]**; the difference is positive in 91% of resamples.
