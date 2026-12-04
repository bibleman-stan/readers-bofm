# w75 group A, part 1: offering the seams the framework licenses (`SEAM_CANDS`, 2026-12-03)

**Root cause: punctuation decided which clause boundaries existed.** Candidates were built inside each parsed sentence only, and the parser splits sentences at . ? ! (and at some ;). So a sentence boundary inside a verse was never offered as a seam. That breaks the zero-force rule: punctuation is never a criterion, in any corpus.

The second cause has the same mechanism as the *insomuch* strand. **A clause's seam was placed where the parse starts its span, not at the clause's own opener.** The parse often hangs the material before a clause on that clause's verb ("…in one body, and they did fear", 3 Ne 3:25: "in one body" hangs on *fear*). So the span-start seam falls before that material, and the clause's own edge is never offered.

**Diagnosis per break:** `5-machinery/scripts/no_seam_diagnose.py` (the 35 valid no-seam breaks; atu-nlp-wiki's sort, ed0feff).

## The parts

`SEAM_CANDS=1` turns on all four. `SEAM_CANDS_PARTS` selects parts for measurement only.

1. **sent: across sentences.** The first word of every parsed sentence after a verse's first is an S-a candidate.
2. **open: the clause's own opener.**
   - From each clause's verb, the walk goes left over its core dependents' subtrees: subject, auxiliary, copula, subordinator, coordinator, adverb, discourse word, punctuation, and a nominal predicate's own determiners and modifiers.
   - The walk stops at the first other phrase, or at a second subject, coordinator or subordinator (a clause has one of each: Alma 11:39's misparsed second subject).
   - If the edge it reaches is the clause's own coordinator or subordinator, and that edge lies after the parse's span start, a seam is offered there: S-b for a conjunct, S-a otherwise.
   - "insomuch that" / "inasmuch as" counts as one marker, as in MARK. The parse hangs the adverb on the clause before.
   - **Measured, unnarrowed** (the edge allowed to be the subject): 676 oral verses, Skousen 324 toward / 494 away. That form split genuine fronted adverbials from their own clause, so the edge is now the coordinator or subordinator only.
3. **front: a fronted adverbial clause inside any clause.** It offers S-d. seam_probe's S-d is for the sentence root only.
4. **restate: a restated coordinated pair** (Quirk §17.80 (c), p.1312). A prepositional phrase repeating the preposition of a coordinated phrase just before it: "between the righteous and the wicked, / between him that serveth God". *of* never counts.
   - **Measured, unnarrowed** (any repeated preposition): 406 verses, 97 toward / 431 away.

Offered, never forced: scoring and every bar still decide.

## Results, against flag off

| part alone | oral verses | Skousen toward / away |
|---|---|---|
| sent | 7 | 10 / 0 |
| open | 117 | 122 / 37 |
| front | 1 | no net change |
| restate | 8 | 11 / 4 |

**All four together:**

| band | verses | breaks | Skousen toward / away |
|---|---|---|---|
| oral | 132 | +136 / −57 | 143 / 41 (78% toward); 6 overridden or pinned left out |
| silent | 75 | +77 / −51 | 94 / 29; 3 left out |

- **No verse loses a break without gaining one:** 0 net merges. All 53 oral verses with a removal also gain a break, so their breaks move.
- Text integrity: 0 verses differ (both bands).
- The default output is byte-identical.

**Calibration** (in the script):
- must offer: Alma 42:2 (sentence), 3 Ne 3:25 (opener), Alma 61:7 (insomuch), 3 Ne 24:18 (restatement);
- must not take: Mosiah 18:3's fronted object (m104) stays whole.

## The no-seam breaks

**Offered now: 15 of the 23 in-scope breaks** (the wiki's groups 1, 2, 5 and 6, less the withdrawn Jacob 3:3). Not offered, with the reasons:
- **Parse errors:**
  - Ether 10:1: "for Heth had perished", with *for* tagged ADP;
  - 2 Ne 9:53: "and because of his greatness" hung as a conjunct of *men*;
  - 2 Ne 13:24: "and instead of …" hung as nmod.
- **The parenthesis in 3 Ne 12:1 (two breaks):** the parse makes *number* dislocated, so no clause is seen.
- **S-h, 2 cases:**
  - 2 Ne 16:13 "as a teil tree": only an adjective dependent, and adjectives count only under the undecided m84 switch;
  - Mosiah 28:17 "at the time …": hung on the noun *tower*.
- **1 Ne 21:9:** a couplet member whose twin phrase is not adjacent.
- **Subject-led clauses after a semicolon,** where the material before is not marked as stray (the narrowing gives these up): Alma 11:39, 2 Ne 24:31, and Alma 32:41's fronted *if*-clause.

**Outside group A's part 1, per the wiki's sort:**
- quotation onsets (group 4): 1 Ne 3:15, Alma 17:25, Mosiah 19:7;
- off-by-one generator breaks (group 3, part 2: the move): Alma 32:13, Alma 12:15, Hel 12:2;
- placement (group 8): Alma 12:21, 2 Ne 28:21;
- the presented referent (group 7, a new seam type): Alma 63:4.

**Changed verses** (oral): 1_nephi 7:14 (+1/-1), 1_nephi 7:19 (+1/-0), 1_nephi 8:23 (+1/-0), 1_nephi 15:25 (+1/-0), 1_nephi 16:23 (+1/-1), 1_nephi 16:25 (+1/-1), 1_nephi 16:31 (+1/-1), 1_nephi 17:47 (+1/-1), 1_nephi 17:52 (+1/-1), 1_nephi 18:6 (+1/-0), 1_nephi 18:9 (+1/-1), 1_nephi 18:12 (+1/-0), 1_nephi 18:20 (+1/-1), 2_nephi 2:22 (+1/-0), 2_nephi 3:12 (+1/-1), 2_nephi 5:18 (+1/-0), 2_nephi 8:12 (+1/-0), 2_nephi 9:41 (+1/-1), 2_nephi 9:53 (+1/-1), 2_nephi 15:14 (+1/-0), 2_nephi 18:4 (+2/-0), 2_nephi 24:4 (+1/-0), 2_nephi 29:11 (+1/-0), jacob 1:2 (+1/-1), jacob 2:23 (+1/-0), jacob 4:6 (+1/-0), jacob 5:30 (+1/-0), jacob 7:3 (+1/-1), jacob 7:8 (+1/-1), jacob 7:15 (+1/-1), enos 1:25 (+1/-0), jarom 1:8 (+1/-2), jarom 1:13 (+1/-1), omni 1:3 (+1/-0), mosiah 1:10 (+1/-0), mosiah 2:1 (+1/-0), mosiah 4:11 (+1/-0), mosiah 5:12 (+1/-1), mosiah 9:9 (+1/-1), mosiah 9:16 (+2/-1), mosiah 12:29 (+1/-0), mosiah 13:30 (+1/-0), mosiah 15:21 (+1/-1), mosiah 15:22 (+1/-0), mosiah 25:13 (+1/-1), alma 1:32 (+1/-1), alma 2:31 (+1/-0), alma 3:14 (+1/-1), alma 3:20 (+1/-0), alma 5:24 (+1/-2), alma 5:43 (+1/-0), alma 8:3 (+1/-0), alma 8:31 (+1/-0), alma 13:5 (+1/-0), alma 16:5 (+1/-1), alma 17:27 (+1/-0), alma 17:36 (+1/-1), alma 19:15 (+1/-0), alma 21:8 (+1/-0), alma 22:1 (+1/-0), alma 22:31 (+1/-0), alma 43:51 (+1/-0), alma 45:2 (+1/-0), alma 45:19 (+1/-0), alma 47:10 (+1/-0), alma 48:3 (+1/-2), alma 48:15 (+1/-0), alma 49:21 (+1/-1), alma 51:11 (+1/-1), alma 55:16 (+1/-0), alma 58:17 (+1/-0), alma 58:19 (+1/-1), alma 60:10 (+1/-0), alma 60:16 (+1/-0), alma 62:7 (+1/-1), alma 62:30 (+1/-0), alma 62:36 (+1/-1), alma 63:4 (+1/-0), helaman 1:14 (+1/-0), helaman 1:22 (+1/-0), helaman 1:30 (+1/-0), helaman 3:8 (+1/-0), helaman 3:14 (+1/-1), helaman 3:24 (+1/-1), helaman 4:3 (+1/-0), helaman 6:2 (+1/-1), helaman 6:21 (+1/-0), helaman 6:39 (+1/-0), helaman 7:3 (+1/-1), helaman 7:22 (+1/-0), helaman 8:10 (+1/-1), helaman 8:11 (+1/-1), helaman 9:4 (+1/-0), helaman 9:14 (+1/-0), helaman 9:15 (+1/-1), helaman 9:32 (+1/-0), helaman 9:38 (+1/-0), helaman 10:18 (+1/-0), helaman 11:10 (+1/-1), helaman 11:23 (+1/-0), helaman 13:5 (+1/-0), 3_nephi 4:6 (+1/-1), 3_nephi 4:12 (+1/-1), 3_nephi 4:20 (+1/-0), 3_nephi 5:4 (+1/-0), 3_nephi 7:7 (+1/-0), 3_nephi 8:6 (+1/-0), 3_nephi 9:5 (+2/-1), 3_nephi 10:12 (+1/-0), 3_nephi 10:18 (+1/-0), 3_nephi 11:36 (+1/-0), 3_nephi 13:18 (+1/-0), 3_nephi 16:9 (+2/-1), 3_nephi 16:10 (+1/-0), 3_nephi 17:10 (+1/-1), 3_nephi 20:23 (+1/-0), 4_nephi 1:5 (+1/-0), 4_nephi 1:23 (+1/-0), mormon 2:2 (+1/-0), mormon 2:3 (+1/-1), mormon 2:9 (+1/-2), mormon 2:24 (+1/-1), mormon 4:20 (+1/-1), mormon 6:5 (+1/-0), mormon 6:11 (+1/-0), mormon 8:15 (+1/-1), mormon 9:12 (+1/-0), ether 1:33 (+1/-0), ether 3:2 (+1/-0), ether 6:22 (+1/-0), ether 9:16 (+1/-1), ether 13:11 (+1/-1)

Default off. To atu-method's two-lens audit. Part 2, moving off-by-one generator breaks to a licensed seam within two words, follows.

## Part 2: moving a generator break that has no seam (`SEAM_GEN_MOVE`), measured and not recommended

**The wiki's step 2:** when a generator break has no seam, look for a licensed seam within two words and move the break there.

**Built as specified** (`move_gen_breaks`):
- the nearest licensed seam (offered, and not barred in the two-line window) within two words, nearest first, with a tie going forward;
- it respects a73's frame and leaves an "And it came to pass" line to the AICTP join (Alma 56:39 is the calibration that caught the first form);
- the text is re-split, never changed (integrity 0).

**The wiki's three off-by-one cases are not off-by-one generator breaks.**
- Alma 32:13 and Alma 12:15: the generator makes no break near either place; those layouts were the engine's own.
- Hel 12:2 is a parse error. *art* (craft) is tagged AUX, so the "sparing their lives" seam is vetoed. The generator's "kind / and art" break is an S-b seam already.

**Measured against Skousen:**

| run | breaks moved | Skousen toward / away |
|---|---|---|
| move alone | 215 in 208 verses | 25 / 360 |
| move with SEAM_CANDS on (the wiki's order) | 45 in 45 verses | 15 / 53 |

- **Alone**, it pushes correct sentence breaks one word on ("…the words of the prophets. Wherefore, / if my father …", 1 Ne 3:18), because without part 1 a sentence boundary is no candidate.
- **With SEAM_CANDS**, most moves are at quotation onsets. "And he read, saying: / Wo, wo, unto Jerusalem" becomes "And he read, / saying: Wo, wo …" (1 Ne 1:13), because the quotation onset has no seam (the wiki's group 4, ungraded).

**Reading it.** A generator break where the engine opens no seam is usually the right break. The gap is in the engine's seam inventory, as the no-seam class already showed: Skousen sided with the override 29 / 6. Moving such breaks does harm. **Recommendation: do not proceed with step 2 as specified.**
- Once the quotation onset is graded (group 4) and the parse classes above are fixed, re-measure.
- Step 3 (testing every generator break) should treat a no-seam generator break as a question for the seam inventory, not as a defect.

The flag stays in the code as measurement only. Default off.

## Verdict and corrections (2026-12-03)

**atu-method's two-lens verdict on 421e214: FAIL as one flag. Three parts are clean.**
- **Cleared:** `sent` (7), `front` (1), and the *insomuch / inasmuch* reach-back (58; now its own part, `insomuch`).
- **Held:**
  - the general opener: 23 of 57 breaks are fragments;
  - `restate`: only 1 of its 8 breaks is a restatement.

**The default part set is now the cleared subset (49c58ec).** atu-method matched every subset change to a graded run: oral 66 of 66, silent 33 of 33. MARK stays separate: on top of the subset, 23 oral / 17 silent lines still end on a bare *insomuch*.

**Corrections to the text above:**
- **"143 toward" should be 138.** Five of those breaks are ones the guard forbids (2 Ne 3:12, Hel 7:22, 3 Ne 10:18, Alma 62:30, Ether 6:22); under l.128 they are witness divergence, not agreement.
- **"0 net merges" was false.** In the oral band, Jarom 1:8, Alma 5:24, Alma 48:3 and Mormon 2:9 each go +1 / −2. In the silent band, Alma 16:5 and Mormon 6:11 net-merge too. My check counted verses with any added break, not verses where breaks fell overall.
- **Quirk §17.80 (c), p.1312, has no coordinated-pair condition.** The pair rule was ours, so restate's basis is gone. It stays held until it detects a reformulation, not a repeated preposition.
- **Part 2's wording, per the wiki's w76 audit:**
  - breaks 2 and 20 sit two words off, not one, and break 20's engine break is itself an S-b seam;
  - the 45-move run had SEAM_CANDS on with all four parts (15 of the 23 in-scope breaks offered);
  - the order's steps 4 and 5 were swapped in my text.
- **w76 (audited, atu-nlp-wiki 4c20951) drops step 2.** SEAM_GEN_MOVE stays measurement only. In step 3, a generator break with no seam is listed for the wiki to sort, not removed or kept on that ground.

**The general opener's failure classes, for its later rework.** The left edge landed on:
- a coordinator inside a numeral;
- a coordinator inside a coordinated subject;
- the *that* of a complement clause;
- mistagged words;
- a bare-name subject (m117);
- a bare "and this";
- markers and addresses left alone.

It also dropped licensed far-edge S-a breaks (Jacob 1:2, 3 Ne 5:4).

Alma 48:3 and Hel 8:11 are not questions for Stan: m119 and m105 govern them.
