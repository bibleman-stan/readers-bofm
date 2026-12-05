# W114 design note: graded keep-cost (FW-KEEP-CEIL as amended by w114 (a)). For atu-method's two-lens gate; no code yet

**Ruling.** atu-nlp-wiki w114 (a), Stan 2026-12-05: *"w114 - a"*. Stan's question it answered: *"did we not say there is no arbitrary limit to length? the weights should increasingly penalize it so that it has to be legitimate per other criteria, but tehre's nothing magical abt 17 words, is there? just a tendency?"*

FW-KEEP-CEIL l.185: *"Each keep-reason has a weight, and length adds a growing cost … The line splits at its best licensed, guarded seam where that seam's score plus the length cost (FW-SIZE's curve) beats the keep weight … A former ceiling (m122's 17 for purpose) is a calibration point, the length at which an average alternative break wins, not a cut-off."*

## 1. What the engine does now (read in `seam_sim.py` this day)

| Piece | Where | What it does |
|---|---|---|
| Length pressure | `pressure()` l.237, `BANDS` l.58 | A step curve. Oral: 0 to 6 words 0; to 13 words 2; to 25 words 3. Silent: 0 / 1 (to 19) / 3. Past `OUTER` = 25 words it returns None (forced split; W102 measures 35 syllables) |
| Take rule | `split_line` l.4442 | A seam is taken if its score + p ≥ `THRESHOLD` (5). Rank first, then score |
| Join-default hold | `split_line` l.4413-4441 | At a seam carrying `join-default: …` (w54 frame -2, a21 reason / purpose -2, a27 fronted if -2, w115 (a) performative -2), the join holds unless the positive signs (D3a / D3b / D4 / D5) reach 2, or 1 once the line passes `JD_ONSET` = 14 words (FW-SIZE-JDSIGNS). **Length enters only as that one step** |
| Purpose ceiling | l.4435, `W57D_PURPOSE_CEIL` = 17 (l.4149) | M119 R5: a purpose join's line past 17 words is released. **A cut-off** |
| w98 (3) frame | FW-KEEP-CEIL "save one" | Never released by length; past the outer bound, it goes to review |
| Outer bound | `OUTER`, W102 | Untouched by w114 (FW-SIZE-OUTER) |

So two fixed ceilings stand in for a graded cost: `JD_ONSET` 14 (signs needed falls from 2 to 1) and 17 (the purpose join released).

## 2. The proposal: three terms

At a seam *o* on a line of *n* counted words (a frame-marker's words not counted, FW-SIZE-FRAMECOUNT):

**release the keep iff `score(o) + C(n) ≥ K(r)`**

- **`score(o)`**: the seam's score as now, the positive signs included (D3a / D3b / D4 / D5 already add to it), and the join-default's own weight removed. The hold moves into K.
- **`C(n)`**: the length cost, FW-SIZE's curve made graded. It is zero up to the band's span (oral 6, silent 13: FW-SIZE l.153, l.160), then rises with *n*. It replaces both the step pressure and the 14 / 17 cut-offs.
- **`K(r)`**: the keep weight of keep-reason *r*: a21 purpose, w54 frame, w115 (a) performative, and any later ratified join-default. Each reason has one number, set by calibration. w98 (3) has no K: it is not released by length.

**Where it acts.** Only at seams where a ratified join-default holds (FW-KEEP-SCOPE: clause seams, S-a). Everywhere else the take rule stays `score + C(n) ≥ THRESHOLD`, with the new C in place of the step pressure. Size never creates a seam, crosses a guard or joins (FW-SIZE l.152): C enters only where a seam already exists and is licensed and guarded.

**Balance of the halves** (FW-KEEP-CEIL: "a candidate term"). This would add `−β·|n₁−n₂|/n` to the release side. It is proposed **off** in the first fit and measured as a variant, because it is a candidate, not ruled.

## 3. The curve: three variants, all simulated (no serial iteration)

- **V1, the step kept.** C = the present `BANDS` values. Only the cut-offs become K. This isolates the effect of the ceilings → K change.
- **V2, linear past the span.** `C(n) = α·max(0, n − span)`, one α per band.
- **V3, a Skousen-gauged curve** (FW-GAUGE, w85). C is fitted so the engine's break rate by length band follows Skousen's shape on the fit half. It is monotone; a logistic is the candidate form.

## 4. Calibration points: how the old ceilings map

A former ceiling is "the length at which an **average** alternative break wins". So for each keep-reason *r*:

- **`K(r) = s̄(r) + C(n*_r)`**, where *n\** is the old ceiling and *s̄(r)* is the mean score, with no join-default weight, of the licensed, guarded seams at *r*'s held sites in the oral band, fit half (FW-GAUGE's frozen split).
  - **a21 purpose:** n\* = 17 (m122; finest ceiling holding Stan's lines, Q1 re-confirmed under the whole measure).
  - **w54 frame:** n\* = 14 (`JD_ONSET`, the w36 BoFM ceiling FW-SIZE-JDSIGNS names).
  - **w115 (a) performative:** no ceiling ever existed, so it is fitted directly (§5).
- **Positive signs.** Today 2 signs, or 1 past 14 words, release a join-default. Under the graded form, a sign is +1 in `score(o)`, so 2 signs release at short lengths if K(r) − C(short) ≤ s̄ + 2. That is checked as an identity: at n ≤ 13, the K / C fit must reproduce today's 2-sign release on every Stan anchor. Otherwise the sign weights are refit, not K.

## 5. Calibration set and anchors

These are weights, not a pass test (w113):
- Stan's approved joins (m92);
- Skousen's sense lines (FW-GAUGE's hold-out split);
- the w113 pilot readings (Stan, NTN, Skousen at 160 places).

**Must-hold anchors** (asserted in-script; a failed one refuses the run):
- Mosiah 18:5 (23 words) and 18:28 (18 words) stay whole (FW-KEEP-SCOPE, m92);
- Stan's joined purpose lines through 17 words stay joined (the m122 anchor set), and 1 Ne 4:36 and 1 Ne 5:6 stay as Stan's lines;
- Mosiah 18:12 and 18:26 split before *that* (m122);
- Alma 38:5's second line, Alma 12:15 and Alma 12:17 hold at the outer bound (FW-SIZE-OUTER);
- the w98 (3) frame at 1 Ne 4:20 is never released by length.

**Must-release:**
- Jarom 1:14 "are engraven, / according to the writings of the kings" (w117, unaudited: an S-h seam with no keep-reason should release by 18 words). Today it scores 1 + p 3 = 4 < 5, so **the present curve fails this anchor**. It is the clearest evidence that C must keep rising past 13.

**Pilot weights:** report agreement at the 160 places, per witness, for each variant.

## 6. Report (FW-GAUGE format)

- Construction × words-already-on-the-line band (1–3, 4–6, 7–9, 10–12, 13–16, 17+): n, Skousen's rate and the engine's rate, fit and check halves, swapped fold beside it, overall F1.
- Plus a reach report of every changed line against the shipped edition, with Skousen counts.
- **Pass:** on the check half, the curve has Skousen's shape and no construction's agreement falls below the shipped engine's; every anchor holds.
- Variants V1–V3, with balance off and on, are reported side by side. atu-method chooses.

## 7. Build (after the gate)

- One switch, `SEAM_W114`, default off.
- C replaces `pressure()` only under the switch.
- K(r) is read from a small table in `seam_sim.py`, with its calibration provenance per entry.
- `JD_ONSET` and `W57D_PURPOSE_CEIL` stay for the switch-off path, and are retired only at fold.
- The w98 (3) path and the outer bound are untouched.

## 8. Open questions for the gate

1. *s̄(r)* as the "average alternative break": the mean over held sites (proposed), or over every licensed seam on lines carrying *r*?
2. Should K differ by band (oral and silent), or should one K with band-specific C suffice? Proposed: one K, band C.
3. Does the balance term enter the release side only, or also seam choice?
