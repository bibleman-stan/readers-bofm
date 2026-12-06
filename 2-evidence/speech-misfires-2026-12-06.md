# Lane B: SPEECH_ADVCL_MISFIRES and COMPLEMENT_BAR_SLOT_FILLED (2026-12-06)

These are two engine classes from atu-method's ledger, built under m147 (the release train), both in `seam_sim.py`'s `grammar_bar`.

The branch starts from main b14e71d, where `SEAM_SPEECH_ADVCL` is off. Main has since shipped it, in 25d7134.

This doc holds our own lines and counts only. The per-break packets, with Skousen marks, are in bom-reader-private `reviews/speech-misfires-2026-12-06/`.

**The default build is byte-identical in both bands** to the build made before the change. Both switches are default-off, and their calibrations pass with each switch on.

## A. SEAM_SPEECH_ADVCL: the gate's five held verses (atu-method gate section 13)

`_speech_advcl_misfire` names three shapes in which an *as*-clause after a speech frame is not a free adverbial. In each one the frame's bar stands.

| Shape | Test (structural, no word list) | Verse | Result |
|---|---|---|---|
| (a) | the hedge *as it were* read through a predicate noun: the parse makes *voice* the clause head and *were* its copula | Alma 36:7 *he spake unto us, as it were the voice of thunder* | published lines kept |
| (b) | an elliptical *as*-clause: its predicate is a bare *be* with nothing to complete it, so it is a comparative and not a temporal clause | Jacob 4:13 *speaketh of things as they really are*; 3 Ne 27:27 *Verily I say unto you, even as I am* | published lines kept |
| (c) | an interrupting *as*-clause: the frame verb's content clause (ccomp) comes after it, so a break before it leaves the frame's slot open | Alma 36:30 *ye ought to know as I do know, that inasmuch as …* | published lines kept, including the m119 (a) break *this is not all; / for ye ought to know* |

A temporal *as* always has a full predicate: *as he dwelt*, *as they went*, *as he touched them*, *as he taught them*. Those verses keep their breaks.

**Alma 36:26: the switch does not change the series seam.** Its only change is the break that section 13 called sound: *of which I have spoken, / as I do know*.

The join *born of God, and have tasted* comes from the default build, in both bands. The 2026-12-06 gate-misreads fixes put it there. Section 7 rejected it as "duo + 1 series", and since c25a3c8 switch-gate-held.txt has held the verse at v5.

The old packet's bullet list missed the join because it listed only default-to-on breaks, while it showed v5 lines against on-build lines. The new packet script, `misfire_switch_reach.py`, lists both: the switch's own breaks, and every v5-to-on break, each marked as the switch's or as the default build's (held).

The series join is a default-engine class. It is not this switch's, and it needs its own Lane B item: FW-SERIES-W48 under the gate-misreads change to W48_SERIES.

**Calibration:**
- Must-find: for each of the four verses, in both bands, the switch-on layout equals the switch-off layout, the bad line is absent, and the verse is read as its shape.
- Alma 36:26: the switch changes only *as I do know*.
- Must-not: the four released verses keep their gated breaks (1 Ne 11:11, Hel 9:1, 3 Ne 18:36, Moroni 7:1), and the existing 1 Ne 9:1 must-find and 1 Ne 15:12 must-not still pass.

**Reach against the default build:**

| Band | Verses changed | Syllables (whole verses) | Would publish after pins and holds |
|---|---|---|---|
| read-aloud | 6 | 412 | 4: 1 Ne 11:11, Hel 9:1, 3 Ne 18:36, Moroni 7:1 (the gate's releases) |
| silent | 3 | 246 | 1: Moroni 7:1 |

The two read-aloud verses that do not publish are Alma 23:6 (review tier, UD-fold held, switch-gate held) and Alma 36:26 (switch-gate held).

Against the pre-fix switch, exactly Jacob 4:13, Alma 36:7, Alma 36:30 and 3 Ne 27:27 change, and each goes back to the default layout. On main after 25d7134, all four are on switch-gate-held.txt, so v5 does not move.

**Left for atu-method:** Alma 23:6 *yea, I say unto you, / as the Lord liveth, as many …* has the same shape as (c), an oath before the content. The parse makes *say* a parataxis of the content's root *fall*, so there is no ccomp for the test to see. The verse is in the review tier, so publish keeps v5. This is a parse item, not a word list.

## B. SEAM_SLOT_FILLED (new, default off): ledger COMPLEMENT_BAR_SLOT_FILLED

FW-BAR-COMP says: "A break between coordinated complements, with the first kept on its head's line, is an S-b seam, not a cut."

Under the switch, a verb's later ccomp, where an earlier ccomp of the same verb ends before the seam, is treated as a restating member:
- its seam is typed S-b, not S-a;
- the complement-cut bar stands aside.

The test reuses `para_slot_filled` with a new `clause_only` mode. Only a content clause fills the slot: an addressee object does not, as `said_slot_filled` reads Alma 44:17.

**Narrowed on the first build.** An earlier "ccomp" that opens on an adverbial subordinator is a fronted frame the parse hung on the verb. The later *that* resumes the one content clause, so the earlier clause must carry no subordinator but *that*.

The first build had opened *it came to pass that after king Benjamin had made an end of teaching his sons, / that he waxed old* (Mosiah 1:9), and also Mosiah 1:15 and 1 Ne 22:7. All three are now must-nots.

**Must-find: 1 Ne 10:9, read-aloud, on the engine's own output.**

    and he also said he should baptize with water;
    even that he should baptize the Messiah with water.

The seam is an open S-b. In the silent band the verse stays one line, below the bound. The pin can drop when this switch ships.

**Must-not:**
- A single content clause keeps its bar: 1 Ne 10:9 *and he also said / he should baptize* (the speech frame), and Alma 36:30 *ye ought to know also, / that inasmuch as* (the complement bar).
- The 12 other *even that* lines and the three resumptive-*that* verses are unchanged.

**The 12 other *even that* lines:**
- None is a second content clause. In 11 of them the parse makes the clause an advcl or parataxis of a verb with no earlier ccomp. In Ether 2:17 it is an acl of *manner*.
- So the switch changes none of them, in either band.
- **Input breaks (5):** 1 Ne 12:3, 1 Ne 18:9, Alma 29:10, Ether 2:17, Ether 12:25. The v4 input line opens on *(yea,) even that*.
- **Engine breaks (7):** 1 Ne 1:8, 2 Ne 26:15, 2 Ne 26:24, Jacob 5:40, Mosiah 27:19, Alma 58:41, Alma 62:38. The default build already breaks before *even that* in both bands, except Mosiah 27:19, which is silent-band joined.

**Reach against the default build:**

| Band | Verses changed | Syllables (whole verses) | Would publish after pins and holds |
|---|---|---|---|
| read-aloud | 6 | 301 | 2: 3 Ne 15:23, 3 Ne 17:2 |
| silent | 5 | 257 | 2: 3 Ne 15:23, 3 Ne 17:2 |

The changed verses:
- 1 Ne 10:9 (pinned);
- Alma 6:5 (switch-gate held);
- Alma 40:5 (UD-fold held);
- Alma 62:50 (switch-gate held);
- 3 Ne 15:23;
- 3 Ne 17:2.

Every change adds one break before the later *that* clause:
- *know that this is the case-- / that there is a time appointed*;
- *remember how great things the Lord had done for them, / that he had delivered them*;
- *understood me not that the Gentiles should not … hear my voice-- / that I should not manifest myself*.

**For the lenses:** in Alma 6:5 (*liberal unto all, / that none were deprived*) and 3 Ne 17:2 (*ye are weak, / that ye cannot understand*), the later *that* clause may be a result clause on the adjective rather than a second content clause of *understand* or *perceive*. On either reading the break is at a clause seam, not a cut.
