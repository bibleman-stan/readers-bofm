# SEAM_W48_CLAUSE reach: a series member's clausal content, and clause conjuncts out of the w48 pool (default off)

**Origin.** Stan's flag on Omni 1:26 (2026-12-05): *"and offer your whole souls as an offering to him, / and continue in fasting and praying"*. The trace (a scratchpad trace script, also kept in Stan's private scripts folder) showed two things.
- "/ and continue" lost on "[ours w48] all or none: a member cannot stand as a line (-2)", tripped by "ye will be saved". That is a conjunct with its own subject, sitting in the series pool.
- It also missed the own-dependent +1 and a67's +1, because its content "in fasting and praying" is a clause (advcl).

**What atu-method cleared** (2026-12-05), as mode (a), both parts behind one switch:
- **(a)** A verbal member's advcl / xcomp / ccomp counts as its own content in three tests: w48's phrase test, the own-dependent +1, and a67. Grounds: FW-WT-PAIR "an object, oblique or clausal complement"; a67 "a coordinated verb with its own new idea".
- **(b)** A conjunct with its own nsubj / nsubj:pass / expl leaves the w48 pool. Grounds: atu-method's 2026-12-04 ruling under CLAUSE_SEAM_TYPED_AS_MEMBER.

**Calibration** (in-script, switch on):
- Must-find: Omni 1:26 (oral) takes "/ and continue" and not "/ as an offering".
- Must-nots:
  - Mosiah 2:21 "may live and move and do according to your own will" stays one line, both bands (m37 (c)).
  - FW-WT-PAIR's own case, Mosiah 18:16 "and were baptized in the waters of Mormon, / and were filled with the grace of God", still splits in the read-aloud band (Stan's line; the silent band already joins it with the switch off).
  - Alma 22:19 is unchanged, both bands.

**An interaction found while calibrating.** With this switch on and CONJ_PART off, Alma 22:19 breaks "Aaron and his brethren / standing as though they had been the cause of his fall". That cuts a perception verb's predicative participle (l.75), which no bar catches on this parse.
- With the shipped CONJ_PART on, the verse is unchanged.
- CONJ_PART's own calibration now compares with this switch held off. This switch asserts the verse unchanged.
- The bar's miss is queued as its own row (class queue 16c).

**Default run:** identical to the edition, 0 verses (both bands).

## Reach (switch off vs on)

| Band | Verses | Breaks added | Breaks removed | Skousen: toward / away |
|---|---|---|---|---|
| oral | 65 | 67 | 8 | 26 / 49 |
| silent | 36 | 34 | 11 | 28 / 17 |

**Over 50 verses, so a two-lens audit** (over-merge + atomicity) before any fold. Every changed line, before and after, both bands, is in `w48-clause-reach-lines-2026-12-05.txt`. Skousen's lines are in Stan's private folder (`reviews/w48-clause-reach-skousen-*`).

### What the oral lines show (read in full)

- **Most added breaks are verb pairs under one subject, each verb carrying an object or complement.** Examples:
  - "he was filled with the Spirit, / and began to prophesy";
  - "hath stretched forth his hand against them, / and hath smitten them";
  - "did visit them / and prosper them";
  - "blessed the sabbath day, / and hallowed it";
  - "lift up your heads / and be comforted";
  - "come upon them / and destroy them".

  These follow FW-WT-PAIR's m107 sentence ("Two verbs that each carry an object, oblique or clausal complement still split"). Before, they were held only by the w48 hold, which clause conjuncts later in the sentence had tripped. Skousen mostly joins them, which is why the oral column runs away.
- **Series of infinitives or alternatives now break:** "to preach / or to teach" (Mosiah 23:17), "whether to do evil / or to do good" (Alma 12:31), "Are you priests, / and pretend to teach this people". These look like over-breaks: short members under one governor (FW-WT-PAIR (2), each within 6 words). **For the lenses.**
- **Knock-ons:** Alma 1:30 loses its break after the frame "And thus, in their prosperous circumstances," as the series breaks redistribute. Mosiah 27:19 moves "/ even until he was laid" to "/ and carried helpless, even until…". **For the lenses.**
- **Omni 1:26 (the must-find):** "and offer your whole souls as an offering unto him, / and continue in fasting and praying," which is Stan's line.

**My read:** part (b) does what the ruling says. But it exposes that the w48 hold had been standing in for FW-WT-PAIR (2)'s six-word pair join, and that join does not fire at these pairs. The over-breaks above suggest the switch should not ship without that check. The lenses decide.
