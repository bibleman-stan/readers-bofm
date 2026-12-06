# W114 design note, revision 2: graded keep-cost (FW-KEEP-CEIL as amended by w114 (a)). For atu-method's two-lens gate; no code yet

**Ruling.** atu-nlp-wiki w114 (a), Stan 2026-12-05: *"w114 - a"*. FW-KEEP-CEIL l.185: the line splits "where that seam's score plus the length cost (FW-SIZE's curve) beats the keep weight … A former ceiling (m122's 17 for purpose) is a calibration point … not a cut-off."

**Revision 1 failed the gate** (atu-method, both lenses, 2026-12-05): faithful release rule, but no variant passed its own anchors. This revision makes each of the gate's ten changes; the numbered items below follow them.

**New since revision 1:** Stan ruled atu-nlp-wiki w122 (0562ac3). On Jarom 1:14: *"is 'according to the writings of the kings' able to be defended as an ATU? i would say, no, i cannot be"*. w59 (a) stands, and w117 is withdrawn.

## 1. Scope

- **K acts only at a held, ratified join-default at a clause seam (S-a)** (FW-KEEP-SCOPE l.194). These are a21 purpose, w54 frame, and w115 (a) performative.
- **Nowhere else does length change.** Revision 1's "elsewhere, the same take rule with C in place of the steps" is dropped: length never reaches a sub-clausal seam (FW-GAUGE l.172, FW-KEEP-SCOPE l.194). A global curve change would need its own switch and gate.
- **Out of scope:**
  - w118's S-c join is excluded from K until it is scoped.
  - w98 (3) frames have no K at all. The build must exempt them explicitly; no w98 code exists today.

## 2. The line length *n*

*n* is **the joined line counted whole** (M122_WHOLE semantics). The purpose clause is counted to its end, not the span being split, and a ratified frame-marker's words are not counted (FW-SIZE-FRAMECOUNT).

Revision 1's span count released the R5 must-nots inside longer spans: 1 Ne 16:17, 2 Ne 27:22, Jacob 5:4, 5:20, Mosiah 2:3, 2:41, Alma 26:25, 30:23, 1 Ne 3:25, 3 Ne 12:16. They are now must-holds (§8).

## 3. The release rule and the fit

At a held site: **release iff `score(o) + C_band(n) > K(r)`**, with a strict ">" (the ruling says "beats").
- `score(o)` is the seam's score with the join-default's own weight removed. The positive signs (D3a / D3b / D4 / D5) stay in it at their present weights.

**C and K are fitted jointly; K is never anchored by an identity.** Revision 1's `K = s̄ + C(n*)` wrote the ceiling back in, and was off by one at n\*.

| Input | Role |
|---|---|
| Stan's lines (m92) | **Hard constraints**: every Stan line in the anchor set holds |
| Today's three behaviours: 2 signs release at any length; 1 sign releases past 14 words (FW-SIZE-JDSIGNS); 0 signs release past 17 (purpose) | **No-regression constraints** at every site they decide today, not inputs |
| Skousen's sense lines, fit half (FW-GAUGE's frozen book split) | **Fit target**: maximize agreement at held sites, subject to the constraints |
| NTN (w113) | **Unseen test witness** at the check half's pilot places |

**Reported for each keep-reason:**
- its implied release length (the *n* at which an average-scoring seam first beats K);
- **the release-spread diagnostic** on the check half: the distribution of *n* at which held sites actually release. If it collapses to one or two values, the design is a ceiling under another name, and a further term is required before ship.

## 4. The curve (replaces V1–V3)

**The design: one shared monotone C per band, piecewise-linear, with a knot at the silent band's span** (13 words: FW-SIZE l.154, "Pressure begins past the governing band's span, stays weak through the silent band, and grows past it").
- In each band, C is 0 to the band's span, a shallow slope to the knot, then a steeper slope.
- K is one offset per keep-reason.
- **The performative's K is pooled toward the mean of the others** until it has enough held sites to fit its own (w115 (a) is new).
- The constraint "silent C below oral C at n\*" is asserted in-script.

| Former variant | Fate |
|---|---|
| V1 (the step kept) | **Ablation only.** It is a 14-word cut-off (C(14) = C(17) = C(25)), reported beside the design and never shipped |
| V2 (linear past the span) | **Dropped.** The tactical lens found no α, K and sign weight that satisfy the 2-sign / 1-sign / 0-sign points together. I record that finding here. If you want it shown on the record, I'll run the infeasibility check as a small linear program over the anchor constraints and attach it |
| V3 (Skousen-gauged curve) | **Folded into the fit.** Skousen enters as the fit target, not as the curve's units. C is in score points, the same units as `score(o)` and K, and the fit chooses the knot slopes and K offsets that maximize agreement with Skousen's breaks at held sites. No rate-to-points conversion is needed |

## 5. The w54 frame

JD_ONSET 14 is FW-SIZE-JDSIGNS's sign rule, from w37, **not a w54 release ceiling**. So revision 1's n\* = 14 for w54 is dropped. "One sign suffices from 14" stays as a no-regression constraint (§3). Changing it would need a canon amendment through the wiki.

## 6. Balance

Balance is **one-sided, release only**: a term `+β·balance(o)` may help a release.
- It never holds a seam that step 3 takes today (FW-CF l.147, m88).
- It stays out of seam choice, where balance is already the third key (`split_line`'s `key`, l.4459).
- The fit is reported with β = 0 and with β fitted.

## 7. Held-out discipline

- **Select within the fit half** (FW-GAUGE l.173-176) by leave-one-book-out, choosing the knot position and whether β enters.
- **Freeze the choice, then open the check half once.** The swapped fold is reported beside it.
- **Anchors are constraints, never evidence.** Anchor verses are excluded from every Skousen cell.
- **NTN stays unseen** until the check-half pilot places are scored.
- **Binning.** FW-GAUGE bins by words already on the line (1–3 … 17+), and C is over total *n*. The report gives both: FW-GAUGE's table, binned as the canon says, for comparability; and a second table binned by total *n*, the quantity C acts on. A release is scored in both.

## 8. Anchors (asserted on engine output BEFORE pins, with SEAM_STAN_OV off)

**Must-hold (stay joined or whole):**
- Mosiah 18:5 (23 words) and 18:28 (18 words): FW-KEEP-SCOPE, m92.
- **Jarom 1:14** (w122: S-h, score 1, no keep-reason, the same inputs as 18:5 and 18:28). It stays whole.
- Mosiah 26:17 (13 words, joined) and Mosiah 18:32 (17 words, joined).
- Silent Mosiah 18:12 and silent 1 Ne 4:36 stay joined.
- The R5 must-nots of §2.
- **A w98 (3) frame after "And it came to pass"**: never released by length. Revision 1 named 1 Ne 4:20, which is **w98 (1)** (FW-MOT-D3 l.105, a wholly-given temporal clause) and is unbuilt. The anchor will be a real w98 (3) site taken from the w98 reach (readers-bofm `w98-reach-2026-12-04.md`). I'll name the verse in the build note with its line, and confirm it with you before I assert it.

**Must-release:**
- Mosiah 18:12 and 18:26 (split before *that*, m122);
- 1 Ne 7:16;
- Ether 5:1;
- 1 Ne 4:36 in the read-aloud band (the whole clause);
- one short release with 2 positive signs, chosen at build from today's 2-sign releases and named in the build note.

**Removed as trivially satisfied:** Alma 12:15 and 12:17 (Stan overrides), Alma 38:5 and 1 Ne 5:6 (final pins). They are reported, not asserted. Asserting before pins with STAN_OV off makes the remaining anchors real.

## 9. Mosiah 18:12 against 1 Ne 5:6

Both are an oral purpose join at *n* 19, score 3, with no signs. Mosiah 18:12 must split, while 1 Ne 5:6 is a pin, held. No K / C can separate the two on these inputs. 1 Ne 5:6 is therefore out of the asserted set, and the report shows the difference. Whether an infinitival purpose differs from a finite one is atu-method's measurement (m122 against l.186).

## 10. Reach report

- Every line W114 newly joins and every line it newly splits, both bands, with Skousen counts and the anchor checks.
- The newly joined lines are listed apart for the over-merge lens, which clears each one.
- The ablation (V1) is reported beside it.

## Build (only after this note passes)

- One switch, `SEAM_W114`, default off.
- The release rule acts only at held S-a join-defaults.
- A small `K` table in `seam_sim.py` gives each entry its fit provenance, alongside the two-segment `C` per band.
- The w98 (3) path and the outer bound are untouched.
- `JD_ONSET` and `W57D_PURPOSE_CEIL` stay for the switch-off path until fold.
