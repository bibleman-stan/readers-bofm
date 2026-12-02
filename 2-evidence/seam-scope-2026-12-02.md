# Seams and w37: what the parse can see, and what a simulation would take (2026-12-02)

**Asked by:** atu-nlp-wiki (w37, [the seam page](../../../work/atu-nlp-wiki/wiki/seam.md)), at Stan's request "so we're on the same page". This is scoping only. Nothing in the edition changes.
**Instrument:** `5-machinery/scripts/seam_probe.py`. It reads the v0 parse and the published lines. It is revised to the wiki's 2504cdf / 603d832 wording; the first counts are in commit f83e75a.

It is calibrated (m23). The calibration must:
- find all of Stan's own 1 Ne 19:10 breaks;
- find the four source disjuncts there;
- find **every one of Stan's anchor breaks** (1 Ne 19:10 layout 2, Mosiah 18:2) again in a parse with punctuation stripped, for all seam types (atu-nlp-wiki d802ab4). That check caught a second fault: a clause on *be* ("which should be a sign") has a noun as its head, and it was counted only by accident in the punctuated parse;
- not find "in a sepulchre" as a disjunct;
- find no seam inside "the resurrection of the dead" (Mosiah 18:2).

## What the parse shows inside today's lines

The counts are seams inside published lines, after the veto list. The veto list is: never right after a preposition, determiner or auxiliary that introduces a later word.

| Seam | Inside published lines |
|---|---:|
| S-a clause-like (incl. a clause on *be*: "which should be a sign") | 20,184 |
| S-b series member | 8,140 |
| S-c non-integrated: apposition, vocative, a disjunct from a closed list | 1,120 |
| S-d fronted | 2,721 |
| S-e regulatory (a stand-alone *behold* or *yea*) | 54 |
| S-f resumption after an S-c | 823 |
| S-g after a heavy subject (5+ words, or an indefinite subject) | 1,713 |

The edition has 19,388 lines and 267,113 words, 13.8 words per line.
- 2,001 lines are over 25 words. 1,997 of them have at least one seam, and 1,914 have a clause-like seam.
- So the outer bound could be met almost everywhere without a forbidden break.

**Stan's anchors** (his lines from atu-nlp-wiki session ae6672c8, 2026-12-02):
- **1 Ne 19:10, both layouts:** every break inside the long line falls on a detected seam, 8 in layout 1 and 11 in layout 2.
- **Mosiah 18:2:** each of his breaks is a seam:
  - "and the redemption", "and his resurrection" (S-b);
  - "which was to be brought to pass" (S-a).

## What the parse cannot see, and how S-c was settled

1. **S-c by structure failed. S-c by a closed disjunct list holds.**
   - Framework §2.1 gives punctuation zero force, including parse labels conditioned on it, so "punctuation-bounded insertion" cannot be used.
   - The first replacement was structural: an adjunct between its verb and a later dependent of that verb. It found Stan's aside but over-fired ("in a sepulchre").
   - It also **did not survive a parse with punctuation stripped.** Without commas the parser hangs "to be lifted up …" under "the words of the angel", and the interruption disappears. So that detector was riding on the commas through the parser, which is exactly what the framework's parse-substrate corollary forbids.
   - The wiki then limited S-c to disjuncts (Quirk-1985 §8.121; atu-nlp-wiki 603d832), plus apposition and vocative. The closed list [ours] has three members:
     - "according to the words of" + a speaker, BOFM-EP-1's source reading ("according to his word", a manner reading, is excluded);
     - *verily*;
     - an inverted *saith the Lord*.
   - The list is lexical, so it survives the stripped parse, and the calibration asserts that.
   - A source disjunct ends with its speaker's phrase. What follows is the host clause resuming (S-f), even where the parse hangs it on the disjunct ("into the hands of wicked men" under "words", a parse error in both parses).
2. **A trailing "according to the words of X" needs no type of its own.** It is the same disjunct wherever it stands, so Stan's second layout is reached too.
3. **Attachment errors move seams.**
   - Mosiah 18:2's "which" is hung on "people", not "redemption", which is harmless here.
   - The 2 Nephi parse restarts its token numbers, which makes cycles in the tree. The probe drops the back edge, but 2 Nephi seams can't be trusted until that is repaired (an open follow-up).
4. **"Heavy" (S-g)** means 5+ words, the wiki's number, to be tuned. An indefinite subject stands in for "completely new" (Chafe-1988 p.421). The chapter-new-name proxy is not built yet.
5. **S-e** is only a stand-alone *behold* or *yea* (wiki 2504cdf). "I say unto you, that …" is a verb with its complement, held by the framework's performative rule.

## A simulation of w37 (b)

**Inputs.**
- **Seams:** this probe, with rank (Levelt-1989 p.304): clause end, then subject or predicate end, then phrase end.
- **Motivations:**
  - from the matrix's graders: D3, D4 (in any register, under w37), D5;
  - interruption: S-c;
  - information load: a new referent, read as an indefinite noun phrase or a name not yet in the chapter;
  - prominence is not computable and is left out;
  - intelligibility is a constant.
- **Counterforces:**
  - continuity: D6, computable; D7 is not, so it goes to review;
  - binding, the strongest counterforce: complements and restrictive relatives (the BOFM-R19 noun-head review set);
  - backward containment: a guard with a tuned reach;
  - too short: under 3 words;
  - balance: the difference in half lengths.
- **Size:** pressure follows the wiki's curve below, and a line past the outer bound (25 words) must split at its best seam.
- **Under the span:** clause seams keep framework step 3's default (break), and only sub-clausal seams need a motivation (atu-method m87).

**Procedure.** Split each line at its best seam while its score clears the threshold, then repeat on each half. Tie-breaks follow the wiki: higher rank, then balance, then the earlier seam.

**Outputs** (both bands, from one run — atu-nlp-wiki w40):
- the **oral band** (pressure from about 6 words) and the **silent band** (pressure from about 13), side by side on the sheet, so Stan sees the same verses in both layouts;
- each break's strength (seam rank and score), so w40 (c) — one edition with a toggle for the finer breaks — can be judged from the same run;
- candidate v5 files (offline);
- a sheet of changed verses, each change showing its seam, motivations and pressure;
- words per line and lines over 25 words;
- the self-consistency audit;
- a blind two-lens audit, as for a56.

**Anchors.**

Must split:
- 1 Ne 19:10, layout 1 or layout 2 (several valid outputs);
- Mosiah 18:2 (Stan's lines);
- Mosiah 18:4's three asides.

Must not split:
- **the a19 joins** (Stan's own marks, 2026-11-30: joins of 9–17 words);
- the m84 audit's five (2 Ne 2:11, Alma 34:21, …);
- a bare "and" or "wherefore" (round 3);
- Mosiah 2:21 "may live and move";
- "them that oppress thee".

**The main calibration question.** Stan's a19 marks joined lines of 9–17 words and found no length number ("Length was never the decider").

The wiki's answer (603d832): Chafe measured two bands.
- An **oral** band of 4.5–6.6 words per unit, 5.7 overall (p.407).
- A **silent** band: repunctuators averaged 9.4–10.6, and 5.6–13.2 by passage, with "no ceiling effect" (p.411).

The proposed pressure curve, to be fit on the a19 anchors:
- none below about 6 words;
- weak to about 13;
- strong past about 13;
- forced past about 25 (Marschall L2).

The 14–17-word a19 joins are the real test. Which band governs, for speech-paced readers or fluent silent readers, is an audience call. It is Stan's, inside w37.

## What would move

- **The 14-word ceiling (a5, w36 (b))** would be replaced by the pressure curve and the outer bound.
- **a56** (15 verses, clause seams with a camera-angle cue) is consistent with w37 and would be absorbed. Switching it on now conflicts with nothing.
- **a57** (m45 asides) would be absorbed as S-a, and Mosiah 18:4's two later asides become reachable.
- **a58** (4,457 unruled joins) would be absorbed: its sheet would be the simulation's sheet.
- **atu-method** has filed the framework side as m86 (roll-out), m87 (default under span) and m88 (new join grounds against m27). The map is `atu-method/2-evidence/w37-seam-model-framework-map-2026-12-02.md`.
- **BOFM-EP-1** would be partly mechanized through the disjunct list. That belongs on the simulation's sheet.

Decisions: readers-bofm **a59**, **a60** (cross-referenced to atu-nlp-wiki w37).
