# The frame batch: SEAM_FRAME_JOIN and SEAM_SYLLABLE_BOUND (2026-12-06)

atu-method ledger rows `W98_FRAME_JOIN_NOT_BUILT` and `W101_FRONTED_FRAMES_JOIN`
(`atu-method/2-evidence/bofm-cleared-switches.json`), built as one frame mechanism. The canon is framework.md FW-KEEP-JD,
FW-MOT-D3 (w98 (f)), FW-KEEP-CEIL and FW-SIZE-OUTER: w98, w101 (a), w106 (f), w100 (a), w137 (b), w138 (c) and w139 (a).
Both switches are **default off**. The default build is byte-identical to main's at 934b404: every output file of a
default run matches main's own engine, run on the same data.

Nothing here changes the published edition. This is a reach report for atu-method's two-lens gate.

## Summary

- **SEAM_FRAME_JOIN** joins every fronted frame clause to its main clause below the outer bound. That covers temporal,
  conditional (including inverted conditionals), causal, concessive, every fronted *as* (proportional, oath, temporal),
  *whether*, free-choice and fronted purpose frames. After *And it came / shall come to pass*, any circumstance joins
  (w98 (2)). There is no content release, and length never lowers the join below the bound.
  - **Reach, read-aloud band:** 950 verses change. 1,342 breaks are removed, 1,252 of them published.
  - **Silent band:** 832 verses change.
  - **Held at v5:** 275 of the 950 read-aloud verses keep their published lines at publish (pin, UD-fold hold,
    switch-gate hold, edition hold, or engine review). The other 675 would get new lines.
- **SEAM_SYLLABLE_BOUND** counts the outer bound in syllables (35), which retires the 25-word proxy's forced split. In
  the read-aloud band 75 verses change and 82 breaks are removed (67 published). The review list does not change (873).
- **Calibration:** the full calibration passes with every shipped flag in three runs: FRAME_JOIN on, SYLLABLE_BOUND on,
  and both on. The default build is byte-identical.
- **Must-finds:** all of them join in the engine. Five still publish v5 because of an existing hold (the table below).
  Alma 49:5's break is **not** an input break: the engine already joins it, and review plus a switch-gate hold keep v5.

## Mechanism (5-machinery/scripts/seam_sim.py)

| piece | line | what it does |
|---|---|---|
| `FRAME_JOIN`, `SYLLABLE_BOUND` | 3863 | the two switches, with the canon block above them |
| `frame_kind` | 3881 | Types a frame by its own subordinator. The closed class is `_FJ_MARK` (temporal *when / while / after / before / until / till / ere*, *as*, *if*, *inasmuch*, *because*, *though / although / notwithstanding*, *whether*, *lest*, *to*). Other frames are a *that* + *may / might* purpose, a free-choice pronoun (`_FJ_FREE`: *whoso, whosoever, whomsoever, whatsoever, however*), a subject-auxiliary inversion (*had we remained*, *were it not for*), or *as much as* heading a clausal phrase. Not reached (`_FJ_NOT`): *since, where, save, except, unless, insomuch (as), for, by, without, instead*, a participle |
| `_fj_formula` | 3922 | w98 (2): the clause *it came to pass* (or *it shall come to pass*, where SEAM_FRAME_FUTURE applies) introduces |
| `frame_join_site` | 3941 | The site. The frame stands wholly before its predicate, which is finite. Nothing of the clause comes before the frame except connectives and other frames. Between them stand only the subject, auxiliaries, connectives, adverbs, an address, phrase frames and other reached frames. A break anywhere from the frame's first word to the predicate is a site, **inside the frame too** (w137 (b) "no part of a frame closes"; w138 (c)). Not a site: a clause whose own subordinator follows the break (Alma 9:18, 2 Ne 20:2), an interposed clause the class does not reach (2 Ne 9:16's *for*-clause), or a trailing clause |
| `frame_input_join` | 4018 | joins an input break (v4-assembled) at a site; the engine otherwise never re-judges input breaks |
| `score` | 4757, ~5014 | Adds `join-default: a fronted frame joins its main clause (<type>)` (-2) plus the `FRAME_JD` tag. It suppresses D3a / D3b at the site (w97). a21's reason / purpose join stays off a frame seam when the clause's own subordinator is on the line before (4995; Alma 38:2) |
| `split_line` | 5706 | at a `FRAME_JD` seam the join-default needs 2 positive signs: the long-line lowering (JD_LOW) does not apply, because length never releases it (FW-KEEP-CEIL) |
| `split_line` | 5652 | in the proxy band (past 25 words, within 35 syllables) the forced split yields from a frame seam to any other |
| `split_line` | 5582 | SEAM_SYLLABLE_BOUND: within 35 syllables (frame-marker not counted) the line keeps the top pressure and is never forced |
| `simulate` | 6315 | **displacement veto, [ours]**, carried from m106's pair veto: below the bound the frame join closes breaks and never moves one elsewhere. If the switch's layout adds a break, the layout without the switch is taken with only its frame-site breaks closed, unless a closed line is past the bound, where the switch's own layout (OUTER_ATU) stands |
| `m107_split` | 7327; `_w84_apply` 7486 | below the bound, the m107 pair split and the alike split do not cut a frame (Mormon 9:29 *if ye do this, / and endure to the end, ye will …*) |
| calibration | 10638, 10705, 8830, the COMPOUND_SUB block | the must-finds and must-nots below; GATE_20261206's kept lines read with their frame breaks joined; COMPOUND_SUB's 1 Ne 2:20 must-not read on the joined line |

Past the bound, nothing new was added. OUTER_ATU's `outer_open` (3) already keeps a frame with its clause, and its review
rule governs.

## Must-finds: engine before and after (read-aloud band; both switches on)

| verse | engine default | switches on | at publish |
|---|---|---|---|
| 1 Ne 7:15 (Stan) | *…return unto Jerusalem / ye shall also perish*; *…that if ye go / ye will also perish* | both joined | new lines |
| Mosiah 2:22 (Stan) | *…keep his commandments / ye should prosper*; *…if ye do keep his commandments / he doth bless you* | both joined; *he doth bless you and prosper you* kept (displacement veto) | new lines |
| 1 Ne 7:6 (Stan) | *…in the wilderness, behold Laman and Lemuel, / and two of the daughters …* | frame + whole clause on one line (29 words past the frame-marker, past the bound) → **review** | UD-fold held + review: v5 kept |
| 1 Ne 4:20 | *And after I had done this, / I went forth* | joined | new lines |
| Alma 1:2 | joined (w54) | joined | unchanged |
| 1 Ne 2:20 | *…keep my commandments, / ye shall prosper* | joined | new lines |
| Alma 38:5 | *…trust in God / even so much / ye shall be delivered …* (input breaks) | both input breaks joined; past the bound → **review** | pinned + UD-fold held: v5 / pin kept |
| 1 Ne 4:32 | *…hearken unto our words, / we would spare his life* | joined | new lines |
| 1 Ne 21:5 | *though Israel be not gathered, / yet shall I be glorious* | joined | UD-fold held: v5 kept |
| Hel 11:9 | *…in sackcloth, / he cried* | *when Nephi saw … sackcloth, he cried again unto the Lord, saying:* | switch-gate held: v5 kept |
| Alma 38:2 | *…the Lord your God, / even so I hope* | Joined, by the frame rule (asserted: no a21 reason join at that seam). With FRAME_JOIN alone, its 27-word line is still force-split by the word proxy | new lines |
| 3 Ne 27:7 | *whatsoever ye shall do, / ye shall do it in my name* | joined (oral) | new lines |
| 2 Ne 9:15 | position: a **fronted** *insomuch as* ('since', not reached alone), after *And it shall come to pass*, so w98 (2) reaches it | joined line past the bound → review (as in the default) | UD-fold held + review |
| Alma 49:5 (Stan, via coordinator) | One line already: *Now at this time the chief captains …* (26 words / 43 syllables) | unchanged | switch-gate held **and** in review (past the bound, no complete-ATU seam): v5 *Now at this time /* is kept |
| 1 Ne 7:12 (SYLLABLE_BOUND) | *…his will, / for the children of men, / if it so be …* | *…his will, for the children of men, / if it so be …* (the 45-syllable line's split stays at the trailing *if*) | new lines |
| 1 Ne 6:6 (SYLLABLE_BOUND) | forced *…these plates / with things …* | one line (35 syllables = within) | pinned |

**Alma 49:5, as the coordinator asked.** The published break is **not** an input break: v4-assembled holds the verse as one
26-word line. The engine's default layout is one line too, and so is its layout with this batch. That line is 43 syllables, past the bound.
Its only seams are the frame seam and *exceedingly, / because of the wisdom* (a trailing phrase). OUTER_ATU shuts both,
so the verse goes to review, and publish keeps v5's layout, which dates from before OUTER_ATU. The verse is also on
switch-gate-held.txt. No engine switch reaches it, because a review or switch-gate hold restores v5 whole. It can be
fixed by a review decision (keep the whole line, or a pin), or by a hold rule that a kept layout may not keep a break
the canon forbids (the increment-17 precedent: "a hold may not keep a line the canon forbids"). That is atu-method's
call, not built here.

## Must-nots

- Trailing clauses keep their breaks. These are asserted as no frame seam: 1 Ne 2:11, 3:6 (*because*), 1 Ne 4:33, 7:12,
  10:18, 14:6 (*if*). The reach removes no trailing-clause break: every removed break is typed by `frame_join_site`, and
  the side effects are listed separately.
- 2 Ne 9:16's *as the Lord liveth, / for the Lord God hath spoken it* is not a site: the interposed *for*-clause is an
  interrupting piece. It is unchanged.
- Alma 9:18's *if ye persist in your wickedness / that your days* is not a site: the clause's own subordinator follows the break.
- Ether 1:43 (30 syllables) gets no past-bound treatment under SYLLABLE_BOUND: no forced *upon*. Stan's w73 line is
  carried by its pin (asserted).
- Pinned verses keep their pins, because publish applies final-pins.json after the simulation. 3 pinned verses in the
  read-aloud reach (5 with both switches), Alma 38:5 and 1 Ne 6:6 among them, stay as pinned.

## Reach by frame type (read-aloud band, SEAM_FRAME_JOIN alone; Skousen as counts)

| frame type | verses | frame breaks removed | published | inside the frame | Skousen breaks there | Skousen joins there | verses kept at v5 |
|---|---|---|---|---|---|---|---|
| temporal | 465 | 584 | 569 | 118 | 506 | 77 | 96 |
| conditional (if, inasmuch, inverted) | 294 | 433 | 398 | 112 | 318 | 115 | 106 |
| as (proportional, oath, temporal) | 96 | 130 | 120 | 37 | 104 | 26 | 31 |
| causal (because) | 49 | 68 | 55 | 19 | 57 | 10 | 20 |
| free-choice | 34 | 48 | 46 | 32 | 35 | 13 | 13 |
| purpose (fronted) | 12 | 19 | 15 | 9 | 16 | 3 | 10 |
| concessive | 14 | 18 | 16 | 5 | 15 | 3 | 5 |
| whether | 4 | 6 | 5 | 3 | 4 | 2 | 1 |
| w98 (2): participle / dislocated / phrase / by after the formula | 16 | 26 | 20 | 7 | 22 | 4 | 11 |

A verse with two frame types is counted under each. Seams between the frame and its predicate only, inside-frame breaks
left out (published / removed): temporal 458 / 466, conditional 298 / 321, as 87 / 93, causal 38 / 49, free-choice 16 /
16, concessive 13 / 13, purpose 8 / 10, whether 3 / 3.

- **Silent band:** 832 verses change and 1,125 breaks are removed (1,069 published). By type: temporal 491, conditional
  371, as 105, causal 54, free-choice 39, purpose 18, concessive 16.
- **Both switches together:** 1,031 read-aloud verses change, 1,446 breaks are removed (1,339 published) and 7 are
  added. The silent band changes 929 verses.
- **Side effects** (breaks that are not frame seams, FRAME_JOIN alone, read-aloud): 10 removed and 22 added. All the
  additions are in verses where the frame-joined line is past the bound, so OUTER_ATU's complete-ATU split governs: for
  example 1 Ne 17:11's purpose clauses, Alma 54:18 and Jacob 5:75. In the silent band, 48 are added (29 of them
  published breaks).
- **Displacement veto:** 83 verse-bands under FRAME_JOIN (94 with both switches) took the closed-only layout.
- **Review list:** it grows from 873 to 995 verses (+122, all of them frame-joined lines past the bound with no
  complete-ATU seam). Each keeps its published layout until it is read (m41).
- **Frame seams still broken with both switches** (read-aloud): 36.
  - 33 are in review verses (layout kept).
  - 1 is past the bound (Alma 32:24).
  - 2 are open: Jacob 5:11, a stacked purpose inside a purpose frame, and Alma 33:21, a purpose clause inside a
    conditional. Both are inside-frame breaks before a *that* + *might* purpose, where a21's purpose join and the frame
    join meet. They are left for atu-method.

**Against the 2026-12-04 reach.** That reach counted 288 published breaks at a fronted circumstance under w98 (1) / (2),
of which 180 would join. Its rule (1) was limited to wholly given frames. w106 (f) now joins every fronted temporal
clause, so the temporal frame-to-clause seams alone come to 466 removed, 458 of them published. The ledger's "338 of 424
fronted if published with the break" compares to 298 published conditional frame-to-clause breaks removed here (321 in
all). The rest stay where publish holds them, or sit inside the inverted and *inasmuch* counts.

**SEAM_SYLLABLE_BOUND alone** changes 75 read-aloud verses: 82 breaks are removed (67 published) and 5 added. 3 of the
removed breaks are frame seams that the proxy had forced. Mosiah 13:18's hold (*OUTER_BOUND_WORD_PROXY owed*) does not
move: its lines are the same with the switch.

Per-verse lists, with published and new lines and each verse's hold status:
`2-evidence/frame-batch-2026-12-06-reach-frame-join.md` and `…-reach-syllable-bound.md`. Skousen's per-break marks, the
both-switches list, the seam logs and the scripts are in
`bom-reader-private/reviews/frame-batch-2026-12-06/`.

## What I judge wrong or open (for atu-method)

1. **Inside-frame seams are held** (w137 (b) / w138 (c) read as "no part of a frame closes"). This reaches a27's own
   non-site, Mosiah 2:33 *if he listeth to obey him, / and remaineth and dieth in his sins*. That verse now joins the
   whole frame to its clause (atu-method on 98b2327 said the inside seam is not **a27's** site; the frame rule is wider).
   118 of the 584 temporal removals are inside-frame.
2. **The displacement veto is ours.** It is m106's veto carried to the frame join. Without it, a longer line breaks
   elsewhere: Ether 7:4 *…father, / and went over / and dwelt* (CONJ_CLAUSE class (a)'s must-not), and Mosiah 2:22 *he
   doth bless you / and prosper you*. FW-KEEP-CEIL would let the line's other seams be weighed; the veto chose the
   smaller blast radius.
3. **The frame join outranks m107's pair split and w84's alike split inside a frame** below the bound (Mormon 9:29 and 24
   others). This is a ranking the canon does not state.
4. **Not reached, by the canon's "not ruled":** fronted *since*, *where*, *save*. I read *except / unless* with *save*
   and *insomuch as* with *since*. A fronted participle or *by* + *-ing* is reached only after the formula. In the
   survey of published breaks these were: *except* 35, *unless* 3, *since* 6, *where* 2, *by* + *-ing* 13, participles
   about 60.
5. **The anacoluthic *that*** (Alma 9:18, Alma 48:15 *if …, / that he would prosper*) stays outside the site. That keeps
   frame_edge_at's calibrated exclusion, though the resumptive *that* arguably makes the if-clause frame that clause.
6. **The *whether* frames** reached include complement-like ones (Alma 18:3 *whether he be …, / we know not*), where the
   parse makes the object clause an advcl. Joining is harmless there.
7. **1 Ne 7:6 and Alma 38:5, two of Stan's flags,** are canon-correct as review: the frame plus its clause is past the
   bound with no complete-ATU seam. The published frame-alone line stays until review reads it.
8. **Alma 49:5:** a review or switch-gate hold keeps a frame-alone line that the canon forbids (see above).

Third-party rule: Skousen appears in git as counts only.
