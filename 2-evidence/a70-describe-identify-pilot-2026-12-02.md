# a70: describe or identify, the v3 pilot on Mosiah (2026-12-02)

**Decision:** a70, decided by Claude under Stan's delegation (2026-12-02; see `bofm-decision-log.md`). It works alongside atu-nlp-wiki **w47**, decided the same day under the same delegation. w47's grammar cues classify a relative or participle first, and a70's two readers settle what the cues leave open (atu-method m41: "in doubt → v3/v4").

## Order of tests in the simulation (`seam_sim.py`)

1. **Defines, a bar.** Any one of these is enough:
   - a *that* relative (Quirk §17.22 p.1258);
   - *when / where*;
   - a head led by *that / those / such*;
   - both readers said *identifies*.
2. **Describes, a seam.** Any one of these is enough:
   - the head is a name (Quirk §17.3 p.1239);
   - a perfective participle, "having been …" (Quirk §17.28 p.1264);
   - both readers said *describes*.
3. **Otherwise undecided.** The clause is not split, and it is listed as a review item on the chapter sheet.

**The comma cue is gone.** w47 first had a third cue: a *which / who* relative set off by a comma describes, weighted −1. atu-method m94 declined it, because framework §2 gives punctuation zero force, and the wiki withdrew it (eaa07e5). It stays in `seam_sim.py` behind `SEAM_W47_COMMA=1`, off, only so the measurement below can be rerun.

**Calibration items count as cases.** Both readers judged them blind, they agreed, and they passed. So Mosiah 18:2 "which was to be brought …" is settled as *describes* by v3, the review route m41 prescribes, not by punctuation.

## The pilot

- **Queue.** Every relative or participle that the simulation held as undecided in a read-aloud line over 13 words, across the whole book of Mosiah: 250 cases (`5-machinery/scripts/describe_queue.py`).
- **Settled from the words before the queue.** 106 cases: 85 *that* relatives and 21 relatives inside a subject (Croft via Scheppers-2011 p.29: "clause internal RCs are never separated from their head NPs").
- **Readers.** Two independent readers per case, 8 agents in all.
  - Neither reader was told anything about lines.
  - Reader A used the which-one test, reader B the removal test (Quirk §17.3).
  - The parse's noun was given as a hint and often corrected. For example, in Mosiah 18:13 "the redemption of Christ, whom …", the clause modifies *Christ*.
- **Calibration, mixed in blind: 7 of 7 held by both readers.**
  - Stan's own breaks came back *describes*: 18:2 "which was to be brought …" and 18:4 "having been infested …".
  - The blind grammar audit's restrictive cases came back *identifies*: 1 Ne 1:20, Mosiah 2:20, Alma 14:10 and Mosiah 7:19.
  - So did Mosiah 18:30 "them who there came …".
- **Agreement: 91.9%** (247 cases; first, punctuated run, superseded by the four-reader rule below).
  - Settled: 68 *describes*, 154 *identifies*.
  - Undecided: 25 (disagreement or *unsure*), which stay unsplit and are listed for review.
- **Written to** `data/text-files/v3-adjudication/describe-identify.json` (`5-machinery/scripts/describe_merge.py`). Both readers' verdicts, nouns and reasons are kept with each case.

## The unpunctuated rerun (atu-method m95; atu-nlp-wiki's check)

The first readers saw the edition's commas, so punctuation could still have reached a verdict through them. Framework §2 forbids that. Both readers were run again on every case with all punctuation stripped from the verse and the clause, using the same tests and the same calibration (8 more agents).

- **A case is now settled only where all four readers agree:** two that saw punctuation, two that did not.
- **The calibration is checked on that combined verdict.** Every expected *describes* must be settled *describes*, and no expected *identifies* may be.
  - Held, 7 of 7.
  - One single-reader slip, in the unpunctuated run: Alma 14:10 "which is in us", reader B said *describes*. The other reader said *identifies*, so the case is not settled and is not split.
- **Result:** 66 *describes*, 152 *identifies*, 34 undecided (four unpunctuated readers disagreed with the first pair).
- **Comma + which/who relatives:** 49 of 58 *describes* without punctuation, against 50 of 58 with it. So the comma was not doing the work.
- **Mosiah 18:2 "which was to be brought" and 18:4 "having been infested":** *describes* from all four readers.

## w47's comma cue, measured against the readers (first, punctuated run)

| comma + which/who relative | readers: describes | readers: identifies | undecided |
|---|---:|---:|---:|
| Mosiah, adjudicated | 50 | 5 | 3 |

The cue was right in **86%** of these cases, and wrong (an identifying clause) in **9%**. The 5 misses are mostly cases where the parse hung the clause on the wrong noun, as in Mosiah 15:14 "… peace, who have brought good tidings". This was the measurement the wiki asked for; the cue is now off (above).

## Mosiah 18, after this pass (read-aloud band, oral curve 0/2/3)

- **Lines and length.** 101 lines become 140; words per line fall from 13.7 to 9.9; the longest line falls from 43 words to 26.
- **Stan's own lines.** 18:2 and 18:4 come out 3 of 3, with no extra breaks.
- **Review items left unsplit and listed (w47).** 18:24 "the priests / whom he had ordained" and 18:32 "the day / that they were assembling".
- **Parse defects for a61's aimed check:**
  - **18:9.** "and in all things" hangs on *witnesses*, and "and in all places" is not coordinated at all. So the three-member series "at all times / and in all things, and in all places …" is invisible, and w48 cannot weight it.
  - **18:13.** "to serve" hangs on *entered* as a purpose, not on *covenant* as its complement. It is held unsplit by the "infinitive after a noun" rule (undecided; listed).

## Not done yet

- The readers' pass covers Mosiah only. The other books' queues come next, with the same calibration gate.
- None of this is published. It feeds the w37 engine (a68).
