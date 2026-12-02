# Seams and w37: what the parse can see, and what a simulation would take (2026-12-02)

**Asked by:** atu-nlp-wiki (w37, `wiki/seam.md` dff7264/cdaefc5), at Stan's request "so we're on the same page". This is scoping only. Nothing in the edition changes.
**Instrument:** `5-machinery/scripts/seam_probe.py`. It reads the v0 parse and the published lines and is calibrated (m23):
- must find the seams on Stan's own 1 Ne 19:10 lines;
- must find none inside the phrase "the resurrection of the dead" (Mosiah 18:2).

## What the parse shows inside today's lines

The counts are seams inside published lines, after the veto list. The veto list is: never right after a preposition, determiner or auxiliary that introduces a later word.

| Seam | Inside published lines |
|---|---:|
| S-a clause-like | 17,700 |
| S-b series member | 8,140 |
| S-c non-integrated (incl. S-h) | 4,940 |
| S-d fronted | 2,721 |
| S-e regulatory (behold, it came to pass, I say unto you) | 1,467 |
| S-f resumption | 3,441 |
| S-g after a heavy subject (4+ words) | 2,172 |
| S-h interposed adjunct (proposed here) | 3,190 |

The edition has 19,388 lines and 267,113 words, 13.8 words per line.
- 2,001 lines are over 25 words. 1,998 of them have at least one seam, and 1,860 have a clause-like seam.
- So the outer bound could be met almost everywhere without a forbidden break.

**Stan's anchors** (his lines from atu-nlp-wiki session ae6672c8, 2026-12-02):
- **1 Ne 19:10, layout 1:** all 8 of his breaks inside the long line fall on detected seams.
- **Layout 2:** it misses 2, the trailing "according to the words of Neum / of Zenos".
- **Mosiah 18:2:** each of his breaks is a seam:
  - "and the redemption", "and his resurrection" (S-b);
  - "which was to be brought to pass" (S-a).

## Seams the parse does not see reliably

1. **S-c's "punctuation-bounded insertion" cannot be used.** Framework §2.1 gives punctuation zero force, including parse labels conditioned on it. The probe replaces it with **S-h**, a structural test [ours]. S-h is an adjunct of 3+ words that stands between its verb and a later dependent of the same verb: "yieldeth himself, *according to the words of the angel*, as a man". It finds Stan's aside with no comma. It also over-fires ("in a sepulchre", "of his death"), so it needs tuning on the anchors.
2. **A trailing adjunct is not a seam type.** Stan's second layout puts each trailing "according to the words of X" on its own line. A seam at every trailing prepositional phrase would fire everywhere. The canon already has the narrower rule: BOFM-EP-1 says a *source* reading of *according to* splits and a *manner* reading merges, Category B (judgment). A simulation could use EP-1's complement-noun diagnostic as a motivation, not as a seam.
3. **Attachment errors move seams.**
   - Mosiah 18:2's "which" is hung on "people", not "redemption", which is harmless here.
   - The 2 Nephi parse restarts its token numbers, which makes cycles in the tree. The probe drops the back edge, but 2 Nephi seams can't be trusted until that is repaired (an open follow-up).
4. **"Heavy" (S-g) needs a number.** The probe uses 4+ words. Chafe's own case shows a short, wholly new subject can also take a break, and the parse can't see newness.
5. **S-e's "I say unto you"** conflicts with the framework's performative rule: the phrase binds what it introduces. It would need atu-method's ruling.

## A simulation of w37 (b)

**Inputs.**
- **Seams:** this probe, with rank (Levelt-1989 p.304): clause end, then subject or predicate end, then phrase end.
- **Motivations:**
  - from the matrix's graders: D3, D4 (in any register, under w37), D5;
  - interruption: S-c / S-h;
  - information load: a new referent, read as an indefinite noun phrase or a name not yet in the chapter;
  - prominence is not computable and is left out;
  - intelligibility is a constant.
- **Counterforces:**
  - continuity: D6, computable; D7 is not, so it goes to review;
  - binding: the BOFM-R19 noun-head review set;
  - too short: under 3 words;
  - balance: the difference in half lengths.
- **Size:** pressure grows with words past the span, and a line past the outer bound (25 words) must split at its best seam.

**Procedure.** Split each line at its best seam while its score clears the threshold, then repeat on each half. Tie-breaks follow the wiki: higher rank, then balance, then the earlier seam.

**Outputs:**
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

**The main calibration question.** Stan's a19 marks joined lines of 9–17 words and found no length number ("Length was never the decider"). A span of 4.5–6.6 words would push on every one of those lines. Either the pressure must stay weak until well past the span, or the oral-reading span is not the right measure for a reading edition's line. The a19 anchors decide which.

## What would move

- **The 14-word ceiling (a5, w36 (b))** would be replaced by the span plus the outer bound.
- **a56** (15 verses, clause seams with a camera-angle cue) is consistent with w37 and would be absorbed. Switching it on now conflicts with nothing.
- **a57** (m45 asides) would be absorbed as S-a, and Mosiah 18:4's two later asides become reachable.
- **a58** (4,457 unruled joins) would be absorbed: its sheet would be the simulation's sheet.
- **atu-method:** the guard narrows to the veto list. That also affects:
  - w21's "length never licenses";
  - the performative rule;
  - restrictive-relative binding, which becomes a counterforce;
  - the m37 (b) remnant floor and the m40 subject bar;
  - BOFM-EP-1;
  - the m84 class-2 redraft, which S-b may make unnecessary.

Decisions: readers-bofm **a59**, **a60** (cross-referenced to atu-nlp-wiki w37).
