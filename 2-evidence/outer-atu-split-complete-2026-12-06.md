# SEAM_OUTER_ATU: each part must predicate and close (2026-12-06)

atu-method's two-lens gate of set D (SEAM_OUTER_ATU + SEAM_PARA_FRAME + SEAM_GAP_FLOOR, readers-bofm 91fa6c4) rejected 25
verses. The record is atu-method `atu-method/2-evidence/bofm-gates-2026-12-05.md` section 5, with the ledger entry
`OUTER_ATU_SPLIT_NOT_COMPLETE` in `atu-method/2-evidence/bofm-cleared-switches.json`. The 25 are the D rejects in
`atu-method/2-evidence/bofm-gate-2026-12-06-release.json` `hold_at_default`; they were read from the gate run wf_4bf0cced-c16, whose 12 other
rejects are its planted decoys. Most of the 25 are splits past the bound that leave a part which is not a complete ATU.
FW-SIZE-OUTER (framework l.162, w103 (d) / w134 (a)) allows the forced split "only at a licensed, guarded seam where both
parts predicate and close, each a complete ATU". It also says: "a seam before a trailing phrase is not open"; "a frame
never leaves its main clause"; "nothing is cut inside a constituent"; and "where no such seam exists, the line stays long
and goes to review with its published layout kept".

Nothing here changes the published edition. SEAM_OUTER_ATU stays default off, and the default build is byte-identical.

## Summary

- **The 25 rejects:** 20 now go to review, which keeps their published lines at publish. The other 5 are caused by other
  switches, not by the outer test, and are routed below: Alma 27:24, Helaman 14:20, 3 Ne 5:7, Mormon 9:31, Ether 9:3.
- **The cost:** the outer-review list grows from 618 to 873 read-aloud verses (256 added, 1 removed). Of the 256, 113 had
  twelve-on lines different from v5. Those changes are now withheld and the verse keeps v5. 14 of them are verses the
  2026-12-06 release cleared (listed below), so those cleared lines would not be produced.
- **Other moves:** 15 verses change lines outside review. Most are purpose or reason clauses rejoined by w102 (5). Two
  look worse (Alma 1:27, 2 Ne 26:20); both come from the in-bound and word-proxy engine, not from the outer test. One
  verse comes out of review: Helaman 15:3, whose *wo unto* clause now predicates.
- **Gate D's cleared verses:** 6 of the 32 now go to review, Alma 52:17 returns to the default lines, and 25 keep the
  lines the gate cleared (three of those are asserted). Of the 11 doubted verses, 4 go to review.

## Cause

`outer_open` (seam_sim.py, at e65c9a6 l.4769-4818) only tested that each part held SOME predicate at its top. Its
`tops()` kept a word only if it was a predicate (l.4806), and the seam was open as soon as each side had one (l.4810). No
other word of a part was ever looked at. So a part passed in three bad cases:

- it also held a phrase hung on a word across the seam: 2 Ne 3:24 "great / in the sight of God, unto the bringing to pass
  …", where *bringing*, a verb inside a prepositional phrase, counted as the part's predicate;
- it held a member of a pair or series: Mormon 2:8 "there was blood / and carnage spread …", where *spread*, a participle
  on *blood*, counted;
- it held a fronted frame whose head is across the seam: Alma 34:33 "if we do not improve our time … / then cometh the
  night", where *improve* counted as the first part's predicate although it depends on *cometh*.

## Fix (seam_sim.py, SEAM_OUTER_ATU only)

`outer_open` (l.4770) now reads every TOP of each part: a word whose head stands outside the part, or the root. The a73
frame verb, coordinators, discourse words and punctuation are not counted. A predicate is a verb, a main-verb auxiliary,
a head with its own copula, or a verbless clause's nominal head with its own subject (l.4843; *wo unto them*, CONJ_CLAUSE
(6), as `repair_wo_clause` shapes it). The seam is open only if each part holds a predicate and every top is a clause
the part closes:

1. **No top that predicates nothing (l.4865).** A top hung on a word across the seam must predicate. That shuts a
   trailing adjunct phrase, a noun member of a pair or series, a single remnant, a fronted frame phrase, and a subject
   cut from its verb.
2. **Clause relations only (l.4867).** A predicate top hung across the seam must hang by a clause relation: conj,
   parataxis, advcl, ccomp, acl or list. It may not hang as a nominal (an *-ing* as a prepositional object) or as a
   required complement (xcomp, csubj).
3. **No fronted frame cut from its clause (l.4869).** The first part holds no clause that depends on the second, so a
   fronted adverbial clause never leaves its main clause (w101 (a), w106 (f)). A fronted parataxis may stand.
4. **No member cut from its sisters (l.4872, l.4881).** A subjectless verb conjunct in the second part is a member, unless
   it is w83's clause conjunct (`sp.clause_conjunct`) or a gapped conjoin with two remnants, which counts as a clause.
   - A BARE member, with nothing of its own but function words, is not cut from its sisters ("whom they saw / and
     heard", "to mourn / and to fast").
   - Nor is a member of a relative series on a noun, whose subject is a relative pronoun (Mosiah 15:21).
   - Nor is a seam open that FW-WT-PAIR keeps closed. This is read by the engine's own `pair_site`, which is called and
     not changed (Alma 32:19, w131's must-join).

A top hung on a word outside the line being split (l.4860) is the line's own state, not the seam's doing. It is not
judged, and it is no predicate. This covers an earlier line's phrase that the input layout already set apart: Alma
40:2's "until after the coming of Christ" after its dashed aside. The w135 hold on a trailing infinitive of purpose is
unchanged.

`split_line` has one change (l.5212-5217, under `outer_past` only). Past the bound a ratified join-default no longer holds
its seam, because the pressure there is None. By w102 (5), though, "a seam a weight leans against yields to a neutral
one", so an open seam that no join-default holds is now taken first. Without this, the stricter test moved 2 Ne 27:22's
forced split onto the purpose join "/ that I may preserve the words" and broke M119 R5's must-not.

**Functions touched:**

- `outer_open`: rewritten.
- `split_line`: the comment at the outer_open call, and the key prefix at l.5212. Both are inside `outer_past`, which is
  false when the switch is off.
- `main`: clears the new diagnostic with the other OUTER logs (l.9916).
- `calibrate_new`: the SEAM_OUTER_ATU block, plus two OUTER-gated lines in other blocks (below).

The new module dict is `OUTER_WHY` (l.4767): (verse, band, offset) maps to the first test that shut the seam. Nothing in
the conj / pair / series code was edited.

## Calibration (`calibrate_new`, SEAM_OUTER_ATU block, l.8030-8066)

- **Must-find:** each of these goes to review in both bands with no such split. The asserts read the published lines,
  where review keeps them.
  - 2 Ne 3:24: no line opens "in the sight of God".
  - Alma 35:15: no line opens "among all the people in every city".
  - Helaman 9:10: no line opens "and to fast".
  - Mormon 2:8: no line ends "there was blood".
  - 1 Ne 15:11: no line opens "surely these things shall be made known".
  - Alma 34:33: no line opens "then cometh the night of darkness".
- **Must-not:** these existing checks still hold.
  - Alma 52:19 still goes to review and keeps "/ or that they might".
  - Mormon 3:4 still goes to review.
  - Moroni 7:14 still opens no line on its remnant.
  - Mosiah 7:1 still splits at its clause seam.
- **Must-not:** three verses the gate cleared keep their lines.
  - Mosiah 25:13: "/ and this because the kingdom".
  - Alma 51:6: "/ and thus was the division among them".
  - Mormon 9:20: "And the reason why he ceaseth … is because that they dwindle in unbelief,".
  - Alma 52:17, the first pick, now returns to the default lines; see below.

**Changed assertions, for atu-method to confirm:**

- **Mosiah 7:1.** The old must-find asserted a line opening "he was desirous to know". That is the frame–clause cut,
  "after king Mosiah had had continual peace … / he was desirous". The wiki places Mosiah 7:1's seam outside the frame:
  "A line with a seam outside the frame splits there only if each part is a complete ATU (Mosiah 7:1, at a clause
  seam)" (atu-nlp-wiki's boundary decision matrix page, l.51; w103 (d), w106 (f)). It now must split at "/ for his people
  had heard nothing" and must not cut "/ he was desirous". Its first line is past the bound with no complete-ATU seam,
  so the verse goes to review.
- **M119 R4, Mosiah 25:13 (l.8998).** This is asserted on its frozen pre-fold tree. In that tree *this* is conj of
  *Nephites*, a noun member, which the outer test (by that tree) never cuts from its sister. With SEAM_OUTER_ATU on, R4
  is asserted on the LIVE verse instead. There the parse audit's orphan shape reads as a closed elliptical clause, and
  the line opens on "and this because the kingdom".
- **COMPOUND_SUB x INSOMUCH_MARK, 2 Ne 9:15 (l.9708).** On its fixture tree the 28-word line (about 45 syllables) is
  past the bound, and its two fronted clauses may not leave their main clause. The verse therefore goes to review, and
  its published lines carry the must-find ("…unto life, / insomuch as they have become immortal, / they must appear").
  With SEAM_OUTER_ATU on, the must-find is asserted on those published lines when the verse is in review.

## Verification

- **Default build** (no SEAM_* env): byte-identical to the pre-fix default. That covers all 15 book files in each band,
  plus the review-held output, changed-oral.json and changed-silent.json. It was compared against the default build of this
  branch's base, made in this session.
- **Full calibration with all twelve switches on** (SEAM_CONJ_CLAUSE SEAM_M107_SPLIT SEAM_W141 SEAM_W48_CLAUSE
  SEAM_PAIR_OWN_SUBJ SEAM_W131 SEAM_PAIR_HOST SEAM_W48_SERIES SEAM_REMNANT_SIM SEAM_OUTER_ATU SEAM_PARA_FRAME
  SEAM_GAP_FLOOR = 1): passes, and the full build exits 0. The tail of the log:

      SEAM_OUTER_ATU: 873 verses with a read-aloud line past the bound and no complete-ATU seam (review, layout kept; the outer-review output); 2721 verse-bands had a licensed seam shut
      …
      class check INV_COP (live v5 cuts, fronted predicate / inverted copula): 1 - alma 26:5 …
      exit 0

- **Other calibration runs:** also pass with set D alone (OUTER_ATU + PARA_FRAME + GAP_FLOOR) and with no switches.

## The 25 rejects

| verse | gate's shape | after |
|---|---|---|
| 1 Ne 15:11 | frame from clause | review; test (3): *harden* (advcl) depends on the second part |
| 1 Ne 22:3 | inside the aside "sooner / or later" | review |
| 2 Ne 3:24 | before a trailing phrase | review; (1): *sight* obl across the seam |
| 2 Ne 31:13 | before a trailing phrase | review |
| 2 Ne 31:21 | inside a series | review; (1): *Ghost* conj |
| Mosiah 3:11 | before a trailing phrase | review |
| Mosiah 15:21 | relative series 2 + 1 | review; (4): relative-series member |
| Alma 7:20 | verb from its *from*-phrase | review |
| **Alma 27:24** | "to assist us / that we may maintain" | **unchanged: routed** |
| Alma 34:33 | frame from clause | review |
| Alma 35:15 | before a trailing phrase | review |
| Alma 49:27 | remnant "and also Moroni" | review |
| Alma 49:28 | frame + trailing reason phrase | review |
| Helaman 3:13 | before a by-agent | review |
| Helaman 9:10 | pair "to mourn and to fast" | review; (4): bare member |
| **Helaman 14:20** | frame from clause | **unchanged: routed** |
| Helaman 16:5 | verb from its complement | review |
| **3 Ne 5:7** | series 3 + 1 (a join) | **unchanged: routed** |
| 3 Ne 6:28 | before a by-agent | review |
| Mormon 2:8 | inside a pair | review |
| Mormon 3:21 | pair "saw / and heard" | review; (4): bare member |
| Mormon 8:37 | inside a pair | review |
| **Mormon 9:31** | series duo + 1 (a join) | **unchanged: routed** |
| **Ether 9:3** | gapped conjoin joined | **unchanged: routed** |
| Ether 13:18 | before a by-agent | review |

### Review keeps v5, and v5 already carries four of the rejected breaks

For each of the 20 review verses, the breaks the gated lines added (against the default build) were checked against
v5. In 16, v5 lacks the break. In four, v5 already carries it, so review keeps a break the gate rejected. These are
live-edition defects, not something this switch introduces:

| verse | the rejected break that v5 carries |
|---|---|
| 1 Ne 15:11 | "…keeping my commandments, / surely these things shall be made known" (frame from clause) |
| Mosiah 3:11 | "…of those who have fallen / by the transgression of Adam" (a trailing phrase) |
| Alma 34:33 | "…while in this life, / then cometh the night" (frame from clause) |
| Alma 49:28 | "…the Lord their God, / because of his matchless power …" (a trailing reason phrase) |

Owner: atu-method's review queue. The outer test sends them to review, and review keeps the published layout.

### Routed, not this class

Each of these was traced with switch subsets, the probe script (listed under scripts below).

- **Helaman 14:20, 3 Ne 5:7, Mormon 9:31 and Ether 9:3: SEAM_GAP_FLOOR.** Each of the four changes with SEAM_GAP_FLOOR
  alone and does not change with SEAM_OUTER_ATU alone.
  - 3 Ne 5:7, Mormon 9:31 and Ether 9:3 are joins. The single-remnant bar closes a member seam: "and the twenty and
    third year also"; "neither them …"; and "and from thence eastward", which the gate reads as two remnants (ledger
    PARSE_FOLD_1NE_ENGINE_MISREADS (1)).
  - Helaman 14:20: with "and also the moon and the stars" barred from opening a line, the line "behold, in that day …
    and the stars;" grows to 29 words and exactly 35 syllables. That is within the bound, so the word proxy's forced
    split (the W102 (B) interim) cuts the frame "in that day that he shall suffer death /" from its clause. The outer
    test never sees that line.
  - Owner: SEAM_GAP_FLOOR (its member-series reach), and the W102 (B) interim, which lets the proxy band cut a frame.
- **Alma 27:24: the proxy band.** SEAM_OUTER_ATU alone makes this change.
  - Past the bound, the only open seam is "/ that we may maintain our armies". That is a finite purpose clause on
    *assist*, and a complete ATU. The seam before "to assist us" is held by w135.
  - The 27-word left part (within 35 syllables) then gets the word proxy's forced split, at that same w135 seam. The
    result is "to assist us" on a 3-word line.
  - Carrying the w135 hold into the parts of the line was tried and reverted. The `skip` set does not reach
    grandchildren, so it moved the break to "/ on condition that" and still cut "to assist us".
  - Owner: w135 (is a trailing infinitive of purpose a complete part?) and the W102 (B) interim.

## Gate D's cleared and doubted verses

**Cleared (32):**

- **25 keep the lines the gate cleared.** Three of them are asserted: Mosiah 25:13, Alma 51:6 and Mormon 9:20.
- **6 now go to review**, which keeps their published lines:
  - 1 Ne 3:24: "engraven / upon the plates of brass" is a trailing phrase (w126).
  - Jacob 2:2: the fronted "according to …, to magnify …, and that I might rid …" is cut from "I come up".
  - Jacob 2:7: "concerning you, / before your wives" is a trailing phrase.
  - Alma 11:44: "the bar of Christ the Son, and God the Father, and the Holy Spirit" is a series; the gate cleared the
    one-per-line layout.
  - Alma 27:25: "he returned …, into the wilderness, where they had pitched their tents," is a past-bound line whose
    only seams are before trailing phrases.
  - 3 Ne 16:7: the fronted "because of their belief … because of the unbelief of you" never leaves "shall the truth
    come".
  - Alma 40:2 is not among them: it keeps its cleared lines with all twelve switches on, though it goes to review
    with SEAM_OUTER_ATU alone.
- **Alma 52:17 returns to the default build's lines**: "and returned again to the city Bountiful, / to wait for the
  coming of Moroni, that he might receive strength to his army." The gated "/ that he might receive" was a forced split
  at the M119 purpose join, which now yields to a neutral seam (w102 (5)). It was the first must-not pick and was
  replaced.

**Doubted (11):** Alma 1:30, Alma 12:4, Alma 16:18 and 3 Ne 17:9 go to review. The other 7 are unchanged.

**Cleared by the 2026-12-06 release, now to review (14):** 1 Ne 3:24, 3 Ne 16:7, Alma 11:44, Alma 22:19, Alma 27:25,
Alma 34:30, Alma 58:15, Alma 58:29, Alma 60:29, Enos 1:13, Ether 13:16, Jacob 2:2, Jacob 2:7, Mosiah 27:10. Alma 58:15
is one of W141's size must-splits; it is now held at its published lines.

## Reach (the twelve-on build before vs after this fix, read-aloud)

345 verses change their lines or their review status:

| what changed | verses |
|---|---|
| newly to review | 256 |
| out of review | 1 |
| lines changed outside review | 15 |
| in review both ways, only the engine's unpublished layout differs | 73 |

At publish, a newly reviewed verse keeps its v5 lines. Of the 256, 113 had twelve-on lines that differed from v5; that
is the improvement withheld. 40 of the 256 differed from the default build.

**The 15 changes outside review, and Helaman 15:3:**

- **A purpose or reason clause rejoined:** 2 Ne 1:21, 2 Ne 8:16, 2 Ne 25:8, Alma 13:13, Alma 14:8, Alma 43:29, Alma
  52:17, Helaman 7:5, 3 Ne 18:8, Moroni 7:27. This is w102 (5): past the bound a join-default seam yields to a neutral one,
  and the rest is laid out as the default build lays it out.
- **Split at a complete-ATU seam where the old split was a frame cut:**
  - 1 Ne 16:17: the purpose clause "/ that we might again rest" is now the line's only open seam.
  - Alma 18:36: "/ and rehearsed and laid before him".
  - Alma 58:24: "/ lest there was a plan".
- **Looks worse, from engines outside the outer test:**
  - Alma 1:27: "the sick, / and the afflicted" (3 + 1). The 27-word / 31-syllable line is within the bound, so the
    word proxy's forced split and W48_SERIES weights take it. The old outer split of the 40-word span used to pre-empt
    it at "/ and the needy".
  - 2 Ne 26:20: "their own wisdom / and their own learning". The in-bound engine splits this 17-word line inside the
    pair after the outer split moved.
  - Owner: the W102 (B) interim and the pair / series engine (the sibling worktree's code). This fix does not touch
    them.
- **Out of review:** Helaman 15:3 now splits "Yea, wo unto this people who are called the people of Nephi / except they
  shall repent, / when they shall see …", because a *wo unto* clause predicates (CONJ_CLAUSE (6)).

**Scripts** (bom-reader-private `05-scripts/outer-atu-split-2026-12-06/`):

- the run script: a build with or without the twelve switches.
- the probe script / the probe script / the probe_env script: lay out named verses with a switch set, printing the review flag and
  OUTER_WHY.
- the calib_only script: the calibrations alone.
- the compare script and the reach_md script: the reach tables.
- The data is in bom-reader-private `02-research/outer-atu-split-2026-12-06/` (the reach output, the rejects output with the
  gate's 25 reasons).


## Appendix A: the 25 rejects, line by line

Before is the twelve-on build at e65c9a6, which gives the lines the gate rejected. After is the published lines where the verse now goes to review, else the new lines. "@offset" is the character offset of a seam the outer test shut, with the first test it failed (OUTER_WHY).

**1nephi 15:11** - after: review, published lines kept

before (twelve-on, the gated lines):

    Do ye not remember the things which the Lord hath said?--If ye will not harden your hearts,
    and ask me in faith, believing that ye shall receive, with diligence in keeping my commandments,
    surely these things shall be made known unto you.

after (published lines, kept at review):

    Do ye not remember the things which the Lord hath said?--If ye will not harden your hearts,
    and ask me in faith,
    believing that ye shall receive, with diligence in keeping my commandments,
    surely these things shall be made known unto you.

seams the outer test shut: @71 (3) the first part's 'harden' (advcl) depends on the second; @113 (3) the first part's 'harden' (advcl) depends on the second; @149 (3) the first part's 'harden' (advcl) depends on the second

**1nephi 22:3** - after: review, published lines kept

before (twelve-on, the gated lines):

    Wherefore, the things of which I have read are things pertaining to things both temporal and spiritual;
    for it appears that the house of Israel, sooner
    or later, will be scattered upon all the face of the earth, and also among all nations.

after (published lines, kept at review):

    Wherefore, the things of which I have read are things pertaining to things both temporal and spiritual;
    for it appears that the house of Israel, sooner or later, will be scattered upon all the face of the earth,
    and also among all nations.

seams the outer test shut: @73 (1) a top that predicates nothing: 'spiritual' conj; @123 (1) a top that predicates nothing: 'that' mark; @145 (1) a top that predicates nothing: 'face' obl; @169 (1) a top that predicates nothing: 'nations' conj

**2nephi 3:24** - after: review, published lines kept

before (twelve-on, the gated lines):

    And there shall rise up one mighty among them, who shall do much good, both in word and in deed,
    being an instrument in the hands of God, with exceeding faith, to work mighty wonders,
    and do that thing which is great
    in the sight of God, unto the bringing to pass much restoration unto the house of Israel, and unto the seed of thy brethren.

after (published lines, kept at review):

    And there shall rise up one mighty among them, who shall do much good, both in word and in deed,
    being an instrument in the hands of God, with exceeding faith, to work mighty wonders,
    and do that thing which is great in the sight of God, unto the bringing to pass much restoration unto the house of Israel,
    and unto the seed of thy brethren.

seams the outer test shut: @65 (1) a top that predicates nothing: 'deed' conj; @169 (1) a top that predicates nothing: 'sight' obl; @240 (1) a top that predicates nothing: 'seed' conj

**2nephi 31:13** - after: review, published lines kept

before (twelve-on, the gated lines):

    Wherefore, my beloved brethren, I know that if ye shall follow the Son,
    with full purpose of heart, acting no hypocrisy and no deception before God,
    but with real intent, repenting of your sins,
    witnessing unto the Father that ye are willing to take upon you the name of Christ, by baptism--
    yea, by following your Lord and your Savior down into the water,
    according to his word,
    behold, then shall ye receive the Holy Ghost;
    yea, then cometh the baptism of fire and of the Holy Ghost;
    and then can ye speak with the tongue of angels, and shout praises unto the Holy One of Israel.

after (published lines, kept at review):

    Wherefore, my beloved brethren, I know that if ye shall follow the Son, with full purpose of heart,
    acting no hypocrisy and no deception before God,
    but with real intent,
    repenting of your sins,
    witnessing unto the Father that ye are willing to take upon you the name of Christ, by baptism--
    yea, by following your Lord and your Savior down into the water,
    according to his word,
    behold, then shall ye receive the Holy Ghost;
    yea, then cometh the baptism of fire and of the Holy Ghost;
    and then can ye speak with the tongue of angels, and shout praises unto the Holy One of Israel.

seams the outer test shut: @56 (1) a top that predicates nothing: 'purpose' obl; @95 (1) a top that predicates nothing: 'deception' conj

**2nephi 31:21** - after: review, published lines kept

before (twelve-on, the gated lines):

    And now, behold, my beloved brethren, this is the way;
    and there is none other way nor name given under heaven whereby man can be saved in the kingdom of God.
    And now, behold, this is the doctrine of Christ,
    and the only and true doctrine of the Father, and of the Son,
    and of the Holy Ghost, which is one God, without end.
    Amen.

after (published lines, kept at review):

    And now, behold, my beloved brethren, this is the way;
    and there is none other way nor name given under heaven
    whereby man can be saved in the kingdom of God.
    And now, behold, this is the doctrine of Christ,
    and the only and true doctrine of the Father, and of the Son, and of the Holy Ghost,
    which is one God, without end.
    Amen.

seams the outer test shut: @160 (1) a top that predicates nothing: 'doctrine' conj; @196 (1) a top that predicates nothing: 'Son' conj; @207 (1) a top that predicates nothing: 'Ghost' conj

**mosiah 3:11** - after: review, published lines kept

before (twelve-on, the gated lines):

    For behold, and also his blood atoneth
    for the sins of those who have fallen
    by the transgression of Adam, who have died not knowing the will of God concerning them,
    or who have ignorantly sinned.

after (published lines, kept at review):

    For behold, and also his blood atoneth for the sins of those who have fallen
    by the transgression of Adam, who have died not knowing the will of God concerning them,
    or who have ignorantly sinned.

seams the outer test shut: @31 (1) a top that predicates nothing: 'sins' obl; @61 (1) a top that predicates nothing: 'transgression' obl

**mosiah 15:21** - after: review, published lines kept

before (twelve-on, the gated lines):

    And there cometh a resurrection,
    even a first resurrection;
    yea, even a resurrection of those that have been, and who are,
    and who shall be, even until the resurrection of Christ--
    for so shall he be called.

after (published lines, kept at review):

    And there cometh a resurrection,
    even a first resurrection;
    yea, even a resurrection of those that have been, and who are, and who shall be, even until the resurrection of Christ--
    for so shall he be called.

seams the outer test shut: @27 (1) a top that predicates nothing: 'resurrection' appos; @49 (1) a top that predicates nothing: 'resurrection' appos; @97 (4) a bare or relative-series member cut from its sister: 'been' / 'be'

**alma 7:20** - after: review, published lines kept

before (twelve-on, the gated lines):

    I perceive that it has been made known unto you, by the testimony of his word, that he cannot walk in crooked paths;
    neither doth he vary
    from that which he hath said; neither hath he a shadow of turning from the right to the left,
    or from that which is right
    to that which is wrong;
    therefore, his course is one eternal round.

after (published lines, kept at review):

    I perceive that it has been made known unto you, by the testimony of his word, that he cannot walk in crooked paths;
    neither doth he vary from that which he hath said; neither hath he a shadow of turning from the right to the left,
    or from that which is right to that which is wrong;
    therefore, his course is one eternal round.

seams the outer test shut: @108 (1) a top that predicates nothing: 'that' obl; @172 (1) a top that predicates nothing: 'left' obl; @181 (1) a top that predicates nothing: 'that' conj; @203 (1) a top that predicates nothing: 'that' conj

**alma 27:24** - after: unchanged by this fix

before (twelve-on, the gated lines):

    And now behold, this will we do unto our brethren, that they may inherit the land Jershon;
    and we will guard them from their enemies with our armies, on condition that they will give us a portion of their substance
    to assist us
    that we may maintain our armies.

after:

    And now behold, this will we do unto our brethren, that they may inherit the land Jershon;
    and we will guard them from their enemies with our armies, on condition that they will give us a portion of their substance
    to assist us
    that we may maintain our armies.

seams the outer test shut: @118 (1) a top that predicates nothing: 'condition' obl; @171 w135: a trailing infinitive of purpose

**alma 34:33** - after: review, published lines kept

before (twelve-on, the gated lines):

    And now, as I said unto you before, as ye have had so many witnesses,
    therefore, I beseech of you that ye do not procrastinate the day of your repentance until the end;
    for after this day of life, which is given us to prepare for eternity,
    behold, if we do not improve our time while in this life,
    then cometh the night of darkness wherein there can be no labor performed.

after (published lines, kept at review):

    And now, as I said unto you before, as ye have had so many witnesses,
    therefore, I beseech of you that ye do not procrastinate the day of your repentance until the end;
    for after this day of life, which is given us to prepare for eternity,
    behold, if we do not improve our time while in this life,
    then cometh the night of darkness
    wherein there can be no labor performed.

seams the outer test shut: @52 (1) a top that predicates nothing: 'now' advmod; @186 (1) a top that predicates nothing: 'for' mark; @230 (1) a top that predicates nothing: 'for' mark

**alma 35:15** - after: review, published lines kept

before (twelve-on, the gated lines):

    Now Alma, being grieved for the iniquity of his people,
    yea for the wars,
    and the bloodsheds, and the contentions which were among them;
    and having been to declare the word, or sent to declare the word,
    among all the people in every city;
    and seeing that the hearts of the people began to wax hard,
    and that they began to be offended because of the strictness of the word,
    his heart was exceedingly sorrowful.

after (published lines, kept at review):

    Now Alma, being grieved for the iniquity of his people,
    yea for the wars,
    and the bloodsheds, and the contentions which were among them;
    and having been to declare the word, or sent to declare the word, among all the people in every city;
    and seeing that the hearts of the people began to wax hard,
    and that they began to be offended because of the strictness of the word,
    his heart was exceedingly sorrowful.

seams the outer test shut: @73 no predicate; @108 no predicate; @137 (1) a top that predicates nothing: 'people' obl

**alma 49:27** - after: review, published lines kept

before (twelve-on, the gated lines):

    Yea, he was exceedingly wroth,
    and he did curse God,
    and also Moroni, swearing with an oath that he would drink his blood;
    and this because Moroni had kept the commandments of God
    in preparing for the safety of his people.

after (published lines, kept at review):

    Yea, he was exceedingly wroth,
    and he did curse God, and also Moroni,
    swearing with an oath that he would drink his blood;
    and this because Moroni had kept the commandments of God
    in preparing for the safety of his people.

seams the outer test shut: @40 (1) a top that predicates nothing: 'Moroni' conj; @95 no predicate; @153 (1) a top that predicates nothing: 'safety' obl

**alma 49:28** - after: review, published lines kept

before (twelve-on, the gated lines):

    And it came to pass, that on the other hand,
    the people of Nephi did thank the Lord their God,
    because of his matchless power in delivering them from the hands of their enemies.

after (published lines, kept at review):

    And it came to pass, that on the other hand, the people of Nephi did thank the Lord their God,
    because of his matchless power in delivering them from the hands of their enemies.

seams the outer test shut: @33 (1) a top that predicates nothing: 'that' mark; @64 (1) a top that predicates nothing: 'God' appos; @72 (1) a top that predicates nothing: 'power' obl

**helaman 3:13** - after: review, published lines kept

before (twelve-on, the gated lines):

    And now there are many records kept of the proceedings of this people,
    by many of this people, which are particular and very large, concerning them.

after (published lines, kept at review):

    And now there are many records kept of the proceedings of this people, by many of this people, which are particular
    and very large, concerning them.

seams the outer test shut: @29 (1) a top that predicates nothing: 'proceedings' obl; @57 (1) a top that predicates nothing: 'many' obl:agent; @93 (1) a top that predicates nothing: 'large' conj

**helaman 9:10** - after: review, published lines kept

before (twelve-on, the gated lines):

    And it came to pass that on the morrow the people did assemble themselves together to mourn and to fast,
    at the burial of the great chief judge who had been slain.

after (published lines, kept at review):

    And it came to pass that on the morrow the people did assemble themselves together
    to mourn and to fast,
    at the burial of the great chief judge who had been slain.

seams the outer test shut: @30 (1) a top that predicates nothing: 'that' mark; @68 (1) a top that predicates nothing: 'burial' obl; @75 (4) a bare or relative-series member cut from its sister: 'mourn' / 'fast'; @84 (1) a top that predicates nothing: 'burial' obl

**helaman 14:20** - after: unchanged by this fix

before (twelve-on, the gated lines):

    But behold, as I said unto you concerning another sign,
    a sign of his death,
    behold, in that day that he shall suffer death
    the sun shall be darkened and refuse to give his light unto you; and also the moon and the stars;
    and there shall be no light upon the face of this land,
    even from the time that he shall suffer death, for the space of three days,
    to the time that he shall rise again from the dead.

after:

    But behold, as I said unto you concerning another sign,
    a sign of his death,
    behold, in that day that he shall suffer death
    the sun shall be darkened and refuse to give his light unto you; and also the moon and the stars;
    and there shall be no light upon the face of this land,
    even from the time that he shall suffer death, for the space of three days,
    to the time that he shall rise again from the dead.

seams the outer test shut: @96 (1) a top that predicates nothing: 'day' obl; @161 (1) a top that predicates nothing: 'stars' conj

**helaman 16:5** - after: review, published lines kept

before (twelve-on, the gated lines):

    Telling them of things which must shortly come,
    that they might know and remember
    at the time of their coming
    that they had been made known unto them beforehand,
    to the intent that they might believe;
    therefore as many as believed on the words of Samuel went forth unto him to be baptized,
    for they came repenting and confessing their sins.

after (published lines, kept at review):

    Telling them of things which must shortly come,
    that they might know and remember at the time of their coming that they had been made known unto them beforehand,
    to the intent that they might believe;
    therefore as many as believed on the words of Samuel went forth unto him to be baptized,
    for they came repenting
    and confessing their sins.

seams the outer test shut: @67 (1) a top that predicates nothing: 'time' obl; @131 (1) a top that predicates nothing: 'intent' obl

**3nephi 5:7** - after: unchanged by this fix

before (twelve-on, the gated lines):

    And thus had the twenty and second year passed away, and the twenty and third year also, and the twenty and fourth,
    and the twenty and fifth;
    and thus had twenty and five years passed away.

after:

    And thus had the twenty and second year passed away, and the twenty and third year also, and the twenty and fourth,
    and the twenty and fifth;
    and thus had twenty and five years passed away.

**3nephi 6:28** - after: review, published lines kept

before (twelve-on, the gated lines):

    And they did enter into a covenant one with another,
    yea, even into that covenant which was given
    by them of old, which covenant was given and administered by the devil,
    to combine against all righteousness.

after (published lines, kept at review):

    And they did enter into a covenant one with another,
    yea, even into that covenant which was given by them of old, which covenant was given and administered by the devil,
    to combine against all righteousness.

seams the outer test shut: @42 (1) a top that predicates nothing: 'covenant' obl; @78 (1) a top that predicates nothing: 'them' obl:agent; @135 w135: a trailing infinitive of purpose

**mormon 2:8** - after: review, published lines kept

before (twelve-on, the gated lines):

    But behold, the land was filled with robbers and with Lamanites;
    and notwithstanding the great destruction which hung over my people, they did not repent of their evil doings;
    therefore there was blood
    and carnage spread throughout all the face of the land, both on the part of the Nephites
    and also on the part of the Lamanites;
    and it was one complete revolution throughout all the face of the land.

after (published lines, kept at review):

    But behold, the land was filled with robbers and with Lamanites;
    and notwithstanding the great destruction which hung over my people, they did not repent of their evil doings;
    therefore there was blood and carnage spread throughout all the face of the land, both on the part of the Nephites
    and also on the part of the Lamanites;
    and it was one complete revolution throughout all the face of the land.

seams the outer test shut: @165 (1) a top that predicates nothing: 'carnage' conj; @181 (1) a top that predicates nothing: 'face' obl; @210 (1) a top that predicates nothing: 'part' obl; @236 (1) a top that predicates nothing: 'part' conj

**mormon 3:21** - after: review, published lines kept

before (twelve-on, the gated lines):

    And also that ye may believe the gospel of Jesus Christ, which ye shall have among you;
    and also that the Jews, the covenant people of the Lord,
    shall have other witness besides him whom they saw
    and heard, that Jesus, whom they slew, was the very Christ
    and the very God.

after (published lines, kept at review):

    And also that ye may believe the gospel of Jesus Christ, which ye shall have among you;
    and also that the Jews, the covenant people of the Lord,
    shall have other witness besides him whom they saw and heard, that Jesus, whom they slew, was the very Christ
    and the very God.

seams the outer test shut: @113 (1) a top that predicates nothing: 'also' advmod; @155 (4) a bare or relative-series member cut from its sister: 'saw' / 'heard'; @200 (1) a top that predicates nothing: 'God' conj

**mormon 8:37** - after: review, published lines kept

before (twelve-on, the gated lines):

    For behold, ye do love money, and your substance, and your fine apparel, and the adorning of your churches, more than ye love the poor
    and the needy, the sick and the afflicted.

after (published lines, kept at review):

    For behold, ye do love money, and your substance,
    and your fine apparel,
    and the adorning of your churches, more than ye love the poor and the needy, the sick and the afflicted.

seams the outer test shut: @22 (1) a top that predicates nothing: 'substance' conj; @38 (1) a top that predicates nothing: 'apparel' conj; @56 (1) a top that predicates nothing: 'adorning' conj; @105 (1) a top that predicates nothing: 'needy' conj; @116 (1) a top that predicates nothing: 'sick' conj

**mormon 9:31** - after: unchanged by this fix

before (twelve-on, the gated lines):

    Condemn me not because of mine imperfection,
    neither my father, because of his imperfection, neither them who have written before him;
    but rather give thanks unto God
    that he hath made manifest unto you our imperfections,
    that ye may learn to be more wise than we have been.

after:

    Condemn me not because of mine imperfection,
    neither my father, because of his imperfection, neither them who have written before him;
    but rather give thanks unto God
    that he hath made manifest unto you our imperfections,
    that ye may learn to be more wise than we have been.

seams the outer test shut: @37 (1) a top that predicates nothing: 'them' conj

**ether 9:3** - after: unchanged by this fix

before (twelve-on, the gated lines):

    And the Lord warned Omer in a dream that he should depart out of the land;
    wherefore Omer departed out of the land with his family,
    and traveled many days, and came over
    and passed by the hill of Shim,
    and came over by the place where the Nephites were destroyed, and from thence eastward,
    and came to a place which was called Ablom, by the seashore,
    and there he pitched his tent, and also his sons and his daughters, and all his household,
    save it were Jared and his family.

after:

    And the Lord warned Omer in a dream that he should depart out of the land;
    wherefore Omer departed out of the land with his family,
    and traveled many days, and came over
    and passed by the hill of Shim,
    and came over by the place where the Nephites were destroyed, and from thence eastward,
    and came to a place which was called Ablom, by the seashore,
    and there he pitched his tent, and also his sons and his daughters, and all his household,
    save it were Jared and his family.

**ether 13:18** - after: review, published lines kept

before (twelve-on, the gated lines):

    Wherefore, it came to pass that in the first year that Ether dwelt in the cavity of a rock,
    there were many people who were slain
    by the sword of those secret combinations, fighting against Coriantumr
    that they might obtain the kingdom.

after (published lines, kept at review):

    Wherefore, it came to pass that in the first year that Ether dwelt in the cavity of a rock,
    there were many people who were slain by the sword of those secret combinations, fighting against Coriantumr
    that they might obtain the kingdom.

seams the outer test shut: @71 (1) a top that predicates nothing: 'that' mark; @102 (1) a top that predicates nothing: 'sword' obl:agent

## Appendix B: the reach, verse by verse (read-aloud band)

### Newly to review: the published lines are kept at publish: 256

**1nephi 1:4**

before:

    For it came to pass in the commencement of the first year of the reign of Zedekiah,
    king of Judah,
    (my father, Lehi, having dwelt at Jerusalem in all his days);
    and in that same year there came many prophets, prophesying unto the people that they must repent,
    or the great city Jerusalem must be destroyed.

after (review: published lines):

    For it came to pass in the commencement of the first year of the reign of Zedekiah, king of Judah,
    (my father, Lehi, having dwelt at Jerusalem in all his days);
    and in that same year there came many prophets, prophesying unto the people
    that they must repent, or the great city Jerusalem must be destroyed.

**1nephi 1:19**

before:

    And it came to pass that the Jews did mock him because of the things which he testified of them;
    for he truly testified of their wickedness and their abominations;
    and he testified that the things which he saw and heard,
    and also the things which he read in the book, manifested plainly of the coming of a Messiah,
    and also the redemption of the world.

after (review: published lines):

    And it came to pass that the Jews did mock him because of the things which he testified of them;
    for he truly testified of their wickedness and their abominations;
    and he testified that the things which he saw and heard,
    and also the things which he read in the book, manifested plainly of the coming of a Messiah,
    and also the redemption of the world.

**1nephi 2:16**

before:

    And it came to pass that I, Nephi,
    being exceedingly young,
    nevertheless being large in stature,
    and also having great desires to know of the mysteries of God, wherefore, I did cry unto the Lord;
    and behold he did visit me,
    and did soften my heart
    that I did believe all the words which had been spoken by my father;
    wherefore, I did not rebel against him like unto my brothers.

after (review: published lines):

    And it came to pass that I, Nephi, being exceedingly young, nevertheless being large in stature,
    and also having great desires to know of the mysteries of God, wherefore, I did cry unto the Lord;
    and behold he did visit me,
    and did soften my heart that I did believe all the words which had been spoken by my father;
    wherefore, I did not rebel against him like unto my brothers.

**1nephi 3:24**

before:

    And it came to pass that we went in unto Laban,
    and desired him that he would give unto us the records which were engraven
    upon the plates of brass, for which we would give unto him our gold, and our silver, and all our precious things.

after (review: published lines):

    And it came to pass that we went in unto Laban,
    and desired him that he would give unto us the records which were engraven
    upon the plates of brass, for which we would give unto him our gold,
    and our silver,
    and all our precious things.

**1nephi 6:4**

before:

    For the fulness of mine intent is that I may persuade men to come unto the God of Abraham,
    and the God of Isaac,
    and the God of Jacob, and be saved.

after (review: published lines):

    For the fulness of mine intent is that I may persuade men to come unto the God of Abraham,
    and the God of Isaac,
    and the God of Jacob,
    and be saved.

**1nephi 7:1**

before:

    And now I would that ye might know, that after my father, Lehi, had made an end of prophesying concerning his seed,
    it came to pass that the Lord spake unto him again,
    saying that it was not meet for him,
    Lehi, that he should take his family into the wilderness alone;
    but that his sons should take daughters to wife,
    that they might raise up seed unto the Lord in the land of promise.

after (review: published lines):

    And now I would that ye might know, that after my father, Lehi, had made an end of prophesying concerning his seed,
    it came to pass that the Lord spake unto him again,
    saying that it was not meet for him,
    Lehi, that he should take his family into the wilderness alone;
    but that his sons should take daughters to wife,
    that they might raise up seed unto the Lord in the land of promise.

**1nephi 7:22**

before:

    And it came to pass that we did come down unto the tent of our father.
    And after I and my brethren and all the house of Ishmael had come down unto the tent of my father,
    they did give thanks unto the Lord their God;
    and they did offer sacrifice and burnt offerings unto him.

after (review: published lines):

    And it came to pass that we did come down unto the tent of our father.
    And after I and my brethren and all the house of Ishmael had come down unto the tent of my father,
    they did give thanks unto the Lord their God;
    and they did offer sacrifice and burnt offerings unto him.

**1nephi 8:8**

before:

    And after I had traveled for the space of many hours in darkness,
    I began to pray unto the Lord that he would have mercy on me, according to the multitude of his tender mercies.

after (review: published lines):

    And after I had traveled for the space of many hours in darkness,
    I began to pray unto the Lord that he would have mercy on me, according to the multitude of his tender mercies.

**1nephi 11:1**

before:

    For it came to pass after I had desired to know the things that my father had seen,
    and believing that the Lord was able to make them known unto me, as I sat pondering in mine heart
    I was caught away in the Spirit of the Lord,
    yea, into an exceedingly high mountain, which I never had before seen,
    and upon which I never had before set my foot.

after (review: published lines):

    For it came to pass after I had desired to know the things that my father had seen,
    and believing that the Lord was able to make them known unto me, as I sat pondering in mine heart
    I was caught away in the Spirit of the Lord,
    yea, into an exceedingly high mountain, which I never had before seen,
    and upon which I never had before set my foot.

**1nephi 11:7**

before:

    And behold this thing shall be given unto thee
    for a sign, that after thou hast beheld the tree which bore the fruit which thy father tasted,
    thou shalt also behold a man descending out of heaven,
    and him shall ye witness;
    and after ye have witnessed him
    ye shall bear record that it is the Son of God.

after (review: published lines):

    And behold this thing shall be given unto thee for a sign, that after thou hast beheld the tree which bore the fruit which thy father tasted,
    thou shalt also behold a man descending out of heaven,
    and him shall ye witness;
    and after ye have witnessed him
    ye shall bear record that it is the Son of God.

**1nephi 13:24**

before:

    And the angel of the Lord said unto me:
    Thou hast beheld that the book proceeded forth from the mouth of a Jew;
    and when it proceeded forth from the mouth of a Jew
    it contained the fulness of the gospel of the Lord, of whom the twelve apostles bear record;
    and they bear record according to the truth which is in the Lamb of God.

after (review: published lines):

    And the angel of the Lord said unto me:
    Thou hast beheld that the book proceeded forth from the mouth of a Jew;
    and when it proceeded forth from the mouth of a Jew
    it contained the fulness of the gospel of the Lord, of whom the twelve apostles bear record;
    and they bear record according to the truth which is in the Lamb of God.

**1nephi 13:26**

before:

    And after they go forth by the hand of the twelve apostles of the Lamb, from the Jews unto the Gentiles,
    thou seest the formation of that great and abominable church, which is most abominable above all other churches;
    for behold, they have taken away from the gospel of the Lamb many parts which are plain and most precious;
    and also many covenants of the Lord have they taken away.

after (review: published lines):

    And after they go forth by the hand of the twelve apostles of the Lamb, from the Jews unto the Gentiles,
    thou seest the formation of that great and abominable church, which is most abominable above all other churches;
    for behold, they have taken away from the gospel of the Lamb many parts which are plain and most precious;
    and also many covenants of the Lord have they taken away.

**1nephi 13:35**

before:

    For, behold, saith the Lamb:
    I will manifest myself unto thy seed,
    that they shall write many things which I shall minister unto them, which shall be plain and precious;
    and after thy seed shall be destroyed, and dwindle in unbelief, and also the seed of thy brethren,
    behold, these things shall be hid up, to come forth unto the Gentiles, by the gift and power of the Lamb.

after (review: published lines):

    For, behold, saith the Lamb:
    I will manifest myself unto thy seed,
    that they shall write many things which I shall minister unto them, which shall be plain and precious;
    and after thy seed shall be destroyed, and dwindle in unbelief, and also the seed of thy brethren,
    behold, these things shall be hid up, to come forth unto the Gentiles, by the gift and power of the Lamb.

**1nephi 13:42**

before:

    And the time cometh that he shall manifest himself unto all nations, both unto the Jews and also unto the Gentiles;
    and after he has manifested himself unto the Jews and also unto the Gentiles,
    then he shall manifest himself unto the Gentiles and also unto the Jews,
    and the last shall be first,
    and the first shall be last.

after (review: published lines):

    And the time cometh that he shall manifest himself unto all nations, both unto the Jews and also unto the Gentiles;
    and after he has manifested himself unto the Jews and also unto the Gentiles,
    then he shall manifest himself unto the Gentiles and also unto the Jews,
    and the last shall be first,
    and the first shall be last.

**1nephi 14:16**

before:

    And as there began to be wars and rumors of wars among all the nations which belonged to the mother of abominations,
    the angel spake unto me, saying:
    Behold, the wrath of God is upon the mother of harlots;
    and behold, thou seest all these things--

after (review: published lines):

    And as there began to be wars and rumors of wars among all the nations which belonged to the mother of abominations,
    the angel spake unto me, saying:
    Behold, the wrath of God is upon the mother of harlots;
    and behold, thou seest all these things--

**1nephi 15:11**

before:

    Do ye not remember the things which the Lord hath said?--If ye will not harden your hearts,
    and ask me in faith, believing that ye shall receive, with diligence in keeping my commandments,
    surely these things shall be made known unto you.

after (review: published lines):

    Do ye not remember the things which the Lord hath said?--If ye will not harden your hearts,
    and ask me in faith,
    believing that ye shall receive, with diligence in keeping my commandments,
    surely these things shall be made known unto you.

**1nephi 16:3**

before:

    And now my brethren, if ye were righteous
    and were willing to hearken to the truth,
    and give heed unto it, that ye might walk uprightly before God,
    then ye would not murmur because of the truth, and say:
    Thou speakest hard things against us.

after (review: published lines):

    And now my brethren, if ye were righteous
    and were willing to hearken to the truth,
    and give heed unto it, that ye might walk uprightly before God,
    then ye would not murmur because of the truth, and say:
    Thou speakest hard things against us.

**1nephi 16:10**

before:

    And it came to pass that as my father arose in the morning,
    and went forth to the tent door,
    to his great astonishment he beheld upon the ground a round ball of curious workmanship;
    and it was of fine brass.
    And within the ball were two spindles;
    and the one pointed the way whither we should go into the wilderness.

after (review: published lines):

    And it came to pass that as my father arose in the morning,
    and went forth to the tent door,
    to his great astonishment he beheld upon the ground a round ball of curious workmanship;
    and it was of fine brass.
    And within the ball were two spindles;
    and the one pointed the way whither we should go into the wilderness.

**1nephi 16:27**

before:

    And it came to pass that when my father beheld the things which were written upon the ball,
    he did fear and tremble exceedingly, and also my brethren and the sons of Ishmael and our wives.

after (review: published lines):

    And it came to pass that when my father beheld the things which were written upon the ball,
    he did fear and tremble exceedingly, and also my brethren and the sons of Ishmael and our wives.

**1nephi 16:37**

before:

    And Laman said unto Lemuel and also unto the sons of Ishmael:
    Behold, let us slay our father, and also our brother Nephi, who has taken it upon him to be our ruler
    and our teacher, who are his elder brethren.

after (review: published lines):

    And Laman said unto Lemuel and also unto the sons of Ishmael:
    Behold, let us slay our father, and also our brother Nephi, who has taken it upon him to be our ruler
    and our teacher, who are his elder brethren.

**1nephi 18:15**

before:

    And it came to pass that we were about to be swallowed up in the depths of the sea.
    And after we had been driven back upon the waters for the space of four days,
    my brethren began to see that the judgments of God were upon them,
    and that they must perish
    save that they should repent of their iniquities;
    wherefore, they came unto me,
    and loosed the bands which were upon my wrists,
    and behold they had swollen exceedingly;
    and also mine ankles were much swollen,
    and great was the soreness thereof.

after (review: published lines):

    And it came to pass that we were about to be swallowed up in the depths of the sea.
    And after we had been driven back upon the waters for the space of four days,
    my brethren began to see that the judgments of God were upon them,
    and that they must perish
    save that they should repent of their iniquities;
    wherefore, they came unto me,
    and loosed the bands which were upon my wrists,
    and behold they had swollen exceedingly;
    and also mine ankles were much swollen,
    and great was the soreness thereof.

**1nephi 19:4**

before:

    Wherefore, I, Nephi, did make a record upon the other plates, which gives an account,
    or which gives a greater account of the wars and contentions and destructions of my people.
    And this have I done, and commanded my people what they should do
    after I was gone;
    and that these plates should be handed down from one generation to another, or from one prophet to another, until further commandments of the Lord.

after (review: published lines):

    Wherefore, I, Nephi, did make a record upon the other plates, which gives an account,
    or which gives a greater account of the wars and contentions and destructions of my people.
    And this have I done, and commanded my people what they should do
    after I was gone;
    and that these plates should be handed down from one generation to another, or from one prophet to another, until further commandments of the Lord.

**1nephi 19:15**

before:

    Nevertheless, when that day cometh, saith the prophet, that they no more turn aside their hearts against the Holy One of Israel,
    then will he remember the covenants which he made to their fathers.

after (review: published lines):

    Nevertheless, when that day cometh,
    saith the prophet, that they no more turn aside their hearts against the Holy One of Israel, then will he remember the covenants which he made to their fathers.

**1nephi 19:23**

before:

    And I did read many things unto them which were written in the books of Moses;
    but that I might more fully persuade them to believe in the Lord their Redeemer
    I did read unto them that which was written by the prophet Isaiah;
    for I did liken all scriptures unto us, that it might be for our profit and learning.

after (review: published lines):

    And I did read many things unto them which were written in the books of Moses;
    but that I might more fully persuade them to believe in the Lord their Redeemer
    I did read unto them that which was written by the prophet Isaiah;
    for I did liken all scriptures unto us, that it might be for our profit and learning.

**1nephi 20:1**

before:

    Hearken and hear this,
    O house of Jacob, who are called by the name of Israel,
    and are come forth out of the waters of Judah,
    or out of the waters of baptism, who swear by the name of the Lord, and make mention of the God of Israel,
    yet they swear not in truth nor in righteousness.

after (review: published lines):

    Hearken and hear this,
    O house of Jacob, who are called by the name of Israel,
    and are come forth out of the waters of Judah,
    or out of the waters of baptism, who swear by the name of the Lord, and make mention of the God of Israel,
    yet they swear not in truth nor in righteousness.

**1nephi 22:3**

before:

    Wherefore, the things of which I have read are things pertaining to things both temporal and spiritual;
    for it appears that the house of Israel, sooner
    or later, will be scattered upon all the face of the earth, and also among all nations.

after (review: published lines):

    Wherefore, the things of which I have read are things pertaining to things both temporal and spiritual;
    for it appears that the house of Israel, sooner or later, will be scattered upon all the face of the earth,
    and also among all nations.

**1nephi 22:22**

before:

    And the righteous need not fear,
    for they are those who shall not be confounded.
    But it is the kingdom of the devil, which shall be built up
    among the children of men, which kingdom is established
    among them which are in the flesh--

after (review: published lines):

    And the righteous need not fear,
    for they are those who shall not be confounded.
    But it is the kingdom of the devil, which shall be built up
    among the children of men, which kingdom is established
    among them which are in the flesh--

**2nephi 1:32**

before:

    Wherefore, if ye shall keep the commandments of the Lord,
    the Lord hath consecrated this land for the security of thy seed with the seed of my son.

after (review: published lines):

    Wherefore, if ye shall keep the commandments of the Lord,
    the Lord hath consecrated this land for the security of thy seed with the seed of my son.

**2nephi 2:11**

before:

    For it must needs be,
    that there is an opposition in all things.
    If not so, my firstborn in the wilderness,
    righteousness could not be brought to pass, neither wickedness, neither holiness nor misery, neither good nor bad.
    Wherefore, all things must needs be a compound in one;
    wherefore, if it should be one body
    it must needs remain as dead, having no life neither death, nor corruption nor incorruption, happiness nor misery, neither sense nor insensibility.

after (review: published lines):

    For it must needs be,
    that there is an opposition in all things.
    If not so, my firstborn in the wilderness, righteousness could not be brought to pass,
    neither wickedness, neither holiness nor misery,
    neither good nor bad.
    Wherefore, all things must needs be a compound in one;
    wherefore, if it should be one body
    it must needs remain as dead,
    having no life neither death, nor corruption nor incorruption, happiness nor misery, neither sense nor insensibility.

**2nephi 2:15**

before:

    And to bring about his eternal purposes in the end of man,
    after he had created our first parents,
    and the beasts of the field
    and the fowls of the air,
    and in fine, all things which are created,
    it must needs be that there was an opposition;
    even the forbidden fruit in opposition to the tree of life;
    the one being sweet and the other bitter.

after (review: published lines):

    And to bring about his eternal purposes in the end of man,
    after he had created our first parents,
    and the beasts of the field
    and the fowls of the air,
    and in fine, all things which are created,
    it must needs be that there was an opposition;
    even the forbidden fruit in opposition to the tree of life;
    the one being sweet and the other bitter.

**2nephi 3:24**

before:

    And there shall rise up one mighty among them, who shall do much good, both in word and in deed,
    being an instrument in the hands of God, with exceeding faith, to work mighty wonders,
    and do that thing which is great
    in the sight of God, unto the bringing to pass much restoration unto the house of Israel, and unto the seed of thy brethren.

after (review: published lines):

    And there shall rise up one mighty among them, who shall do much good, both in word and in deed,
    being an instrument in the hands of God, with exceeding faith, to work mighty wonders,
    and do that thing which is great in the sight of God, unto the bringing to pass much restoration unto the house of Israel,
    and unto the seed of thy brethren.

**2nephi 4:3**

before:

    Wherefore, after my father had made an end of speaking concerning the prophecies of Joseph,
    he called the children of Laman, his sons, and his daughters, and said unto them:
    Behold, my sons, and my daughters, who are the sons and the daughters of my firstborn,
    I would that ye should give ear unto my words.

after (review: published lines):

    Wherefore, after my father had made an end of speaking concerning the prophecies of Joseph,
    he called the children of Laman, his sons, and his daughters, and said unto them:
    Behold, my sons, and my daughters, who are the sons and the daughters of my firstborn, I would that ye should give ear unto my words.

**2nephi 4:8**

before:

    And it came to pass that after my father had made an end of speaking to the sons and daughters of Laman,
    he caused the sons and daughters of Lemuel to be brought before him.

after (review: published lines):

    And it came to pass that after my father had made an end of speaking to the sons and daughters of Laman,
    he caused the sons and daughters of Lemuel to be brought before him.

**2nephi 4:12**

before:

    And it came to pass after my father, Lehi, had spoken unto all his household, according to the feelings of his heart and the Spirit of the Lord
    which was in him,
    he waxed old.
    And it came to pass that he died, and was buried.

after (review: published lines):

    And it came to pass after my father, Lehi, had spoken unto all his household, according to the feelings of his heart and the Spirit of the Lord which was in him,
    he waxed old.
    And it came to pass that he died, and was buried.

**2nephi 6:11**

before:

    Wherefore, after they are driven to and fro,
    for thus saith the angel, many shall be afflicted in the flesh,
    and shall not be suffered to perish,
    because of the prayers of the faithful;
    they shall be scattered, and smitten, and hated;
    nevertheless, the Lord will be merciful unto them, that when they shall come to the knowledge of their Redeemer,
    they shall be gathered together again to the lands of their inheritance.

after (review: published lines):

    Wherefore, after they are driven to and fro, for thus saith the angel,
    many shall be afflicted in the flesh,
    and shall not be suffered to perish,
    because of the prayers of the faithful;
    they shall be scattered, and smitten, and hated;
    nevertheless, the Lord will be merciful unto them, that when they shall come to the knowledge of their Redeemer,
    they shall be gathered together again to the lands of their inheritance.

**2nephi 6:14**

before:

    And behold, according to the words of the prophet,
    the Messiah will set himself again the second time to recover them;
    wherefore, he will manifest himself unto them in power
    and great glory, unto the destruction of their enemies, when that day cometh when they shall believe in him;
    and none will he destroy that believe in him.

after (review: published lines):

    And behold, according to the words of the prophet,
    the Messiah will set himself again the second time to recover them;
    wherefore, he will manifest himself unto them in power
    and great glory, unto the destruction of their enemies, when that day cometh when they shall believe in him;
    and none will he destroy that believe in him.

**2nephi 9:15**

before:

    And it shall come to pass that when all men shall have passed from this first death unto life, insomuch as they have become immortal,
    they must appear before the judgment-seat of the Holy One of Israel;
    and then cometh the judgment,
    and then must they be judged according to the holy judgment of God.

after (review: published lines):

    And it shall come to pass that when all men shall have passed from this first death unto life,
    insomuch as they have become immortal,
    they must appear before the judgment-seat of the Holy One of Israel;
    and then cometh the judgment,
    and then must they be judged according to the holy judgment of God.

**2nephi 10:2**

before:

    For behold, the promises which we have obtained are promises unto us according to the flesh;
    wherefore, as it has been shown unto me that many of our children shall perish in the flesh because of unbelief, nevertheless,
    God will be merciful unto many;
    and our children shall be restored,
    that they may come to that which will give them the true knowledge of their Redeemer.

after (review: published lines):

    For behold, the promises which we have obtained are promises unto us according to the flesh;
    wherefore, as it has been shown unto me that many of our children shall perish in the flesh because of unbelief, nevertheless,
    God will be merciful unto many;
    and our children shall be restored,
    that they may come to that which will give them the true knowledge of their Redeemer.

**2nephi 10:3**

before:

    Wherefore, as I said unto you, it must needs be expedient that Christ--
    for in the last night the angel spake unto me that this should be his name--
    should come among the Jews, among those who are the more wicked part of the world;
    and they shall crucify him--
    for thus it behooveth our God,
    and there is none other nation on earth that would crucify their God.

after (review: published lines):

    Wherefore, as I said unto you, it must needs be expedient that Christ--for in the last night the angel spake unto me that this should be his name--should come among the Jews,
    among those who are the more wicked part of the world;
    and they shall crucify him--
    for thus it behooveth our God,
    and there is none other nation on earth that would crucify their God.

**2nephi 20:12**

before:

    Wherefore it shall come to pass that when the Lord hath performed his whole work upon Mount Zion and upon Jerusalem,
    I will punish the fruit of the stout heart of the king of Assyria,
    and the glory of his high looks.

after (review: published lines):

    Wherefore it shall come to pass that when the Lord hath performed his whole work upon Mount Zion and upon Jerusalem,
    I will punish the fruit of the stout heart of the king of Assyria,
    and the glory of his high looks.

**2nephi 25:4**

before:

    Wherefore, hearken, O my people, which are of the house of Israel,
    and give ear unto my words;
    for because the words of Isaiah are not plain unto you,
    nevertheless they are plain unto all those that are filled with the spirit of prophecy.
    But I give unto you a prophecy, according to the spirit which is in me;
    wherefore I shall prophesy according to the plainness which hath been with me from the time that I came out from Jerusalem with my father;
    for behold, my soul delighteth in plainness unto my people, that they may learn.

after (review: published lines):

    Wherefore, hearken, O my people, which are of the house of Israel,
    and give ear unto my words;
    for because the words of Isaiah are not plain unto you,
    nevertheless they are plain unto all those that are filled with the spirit of prophecy.
    But I give unto you a prophecy, according to the spirit which is in me;
    wherefore I shall prophesy according to the plainness which hath been with me from the time that I came out from Jerusalem with my father;
    for behold, my soul delighteth in plainness unto my people, that they may learn.

**2nephi 25:9**

before:

    And as one generation hath been destroyed among the Jews because of iniquity,
    even so have they been destroyed from generation to generation according to their iniquities;
    and never hath any of them been destroyed save it were foretold them by the prophets of the Lord.

after (review: published lines):

    And as one generation hath been destroyed among the Jews because of iniquity,
    even so have they been destroyed from generation to generation according to their iniquities;
    and never hath any of them been destroyed save it were foretold them by the prophets of the Lord.

**2nephi 25:14**

before:

    And behold it shall come to pass that after the Messiah hath risen from the dead,
    and hath manifested himself unto his people, unto as many as will believe on his name,
    behold, Jerusalem shall be destroyed again;
    for wo unto them that fight against God and the people of his church.

after (review: published lines):

    And behold it shall come to pass that after the Messiah hath risen from the dead,
    and hath manifested himself unto his people, unto as many as will believe on his name,
    behold, Jerusalem shall be destroyed again;
    for wo unto them that fight against God and the people of his church.

**2nephi 26:6**

before:

    And they shall be visited with thunderings,
    and lightnings, and earthquakes,
    and all manner of destructions, for the fire of the anger of the Lord shall be kindled against them,
    and they shall be as stubble,
    and the day that cometh shall consume them,
    saith the Lord of Hosts.

after (review: published lines):

    And they shall be visited with thunderings, and lightnings,
    and earthquakes, and all manner of destructions, for the fire of the anger of the Lord shall be kindled against them,
    and they shall be as stubble,
    and the day that cometh shall consume them,
    saith the Lord of Hosts.

**2nephi 26:12**

before:

    And as I spake concerning the convincing of the Jews, that Jesus is the very Christ,
    it must needs be that the Gentiles be convinced also that Jesus is the Christ,
    the Eternal God;

after (review: published lines):

    And as I spake concerning the convincing of the Jews, that Jesus is the very Christ,
    it must needs be that the Gentiles be convinced also that Jesus is the Christ,
    the Eternal God;

**2nephi 27:22**

before:

    Wherefore, when thou hast read the words which I have commanded thee, and obtained the witnesses which I have promised unto thee,
    then shalt thou seal up the book again,
    and hide it up unto me, that I may preserve the words which thou hast not read,
    until I shall see fit in mine own wisdom to reveal all things unto the children of men.

after (review: published lines):

    Wherefore, when thou hast read the words which I have commanded thee, and obtained the witnesses which I have promised unto thee,
    then shalt thou seal up the book again,
    and hide it up unto me, that I may preserve the words which thou hast not read,
    until I shall see fit in mine own wisdom to reveal all things unto the children of men.

**2nephi 30:3**

before:

    And now, I would prophesy somewhat more concerning the Jews and the Gentiles.
    For after the book of which I have spoken shall come forth,
    and be written unto the Gentiles,
    and sealed up again unto the Lord, there shall be many which shall believe the words which are written;
    and they shall carry them forth unto the remnant of our seed.

after (review: published lines):

    And now, I would prophesy somewhat more concerning the Jews and the Gentiles.
    For after the book of which I have spoken shall come forth,
    and be written unto the Gentiles,
    and sealed up again unto the Lord, there shall be many which shall believe the words which are written;
    and they shall carry them forth unto the remnant of our seed.

**2nephi 31:5**

before:

    And now, if the Lamb of God,
    he being holy,
    should have need to be baptized by water, to fulfil all righteousness,
    O then, how much more need have we,
    being unholy, to be baptized,
    yea, even by water!

after (review: published lines):

    And now, if the Lamb of God, he being holy,
    should have need to be baptized by water,
    to fulfil all righteousness, O then,
    how much more need have we, being unholy, to be baptized,
    yea, even by water!

**2nephi 31:13**

before:

    Wherefore, my beloved brethren, I know that if ye shall follow the Son,
    with full purpose of heart, acting no hypocrisy and no deception before God,
    but with real intent, repenting of your sins,
    witnessing unto the Father that ye are willing to take upon you the name of Christ, by baptism--
    yea, by following your Lord and your Savior down into the water,
    according to his word,
    behold, then shall ye receive the Holy Ghost;
    yea, then cometh the baptism of fire and of the Holy Ghost;
    and then can ye speak with the tongue of angels, and shout praises unto the Holy One of Israel.

after (review: published lines):

    Wherefore, my beloved brethren, I know that if ye shall follow the Son, with full purpose of heart,
    acting no hypocrisy and no deception before God,
    but with real intent,
    repenting of your sins,
    witnessing unto the Father that ye are willing to take upon you the name of Christ, by baptism--
    yea, by following your Lord and your Savior down into the water,
    according to his word,
    behold, then shall ye receive the Holy Ghost;
    yea, then cometh the baptism of fire and of the Holy Ghost;
    and then can ye speak with the tongue of angels, and shout praises unto the Holy One of Israel.

**2nephi 31:18**

before:

    And then are ye in this strait and narrow path which leads to eternal life;
    yea, ye have entered in by the gate;
    ye have done according to the commandments of the Father and the Son;
    and ye have received the Holy Ghost,
    which witnesses of the Father
    and the Son, unto the fulfilling of the promise which he hath made, that if ye entered in by the way
    ye should receive.

after (review: published lines):

    And then are ye in this strait and narrow path which leads to eternal life;
    yea, ye have entered in by the gate;
    ye have done according to the commandments of the Father and the Son;
    and ye have received the Holy Ghost, which witnesses of the Father and the Son, unto the fulfilling of the promise which he hath made,
    that if ye entered in by the way ye should receive.

**2nephi 31:21**

before:

    And now, behold, my beloved brethren, this is the way;
    and there is none other way nor name given under heaven whereby man can be saved in the kingdom of God.
    And now, behold, this is the doctrine of Christ,
    and the only and true doctrine of the Father, and of the Son,
    and of the Holy Ghost, which is one God, without end.
    Amen.

after (review: published lines):

    And now, behold, my beloved brethren, this is the way;
    and there is none other way nor name given under heaven
    whereby man can be saved in the kingdom of God.
    And now, behold, this is the doctrine of Christ,
    and the only and true doctrine of the Father, and of the Son, and of the Holy Ghost,
    which is one God, without end.
    Amen.

**2nephi 32:5**

before:

    For behold, again I say unto you that if ye will enter in by the way,
    and receive the Holy Ghost,
    it will show unto you all things what ye should do.

after (review: published lines):

    For behold, again I say unto you that if ye will enter in by the way,
    and receive the Holy Ghost,
    it will show unto you all things what ye should do.

**2nephi 33:1**

before:

    And now I, Nephi, cannot write all the things which were taught among my people;
    neither am I mighty in writing, like unto speaking;
    for when a man speaketh by the power of the Holy Ghost
    the power of the Holy Ghost carrieth it unto the hearts of the children of men.

after (review: published lines):

    And now I, Nephi, cannot write all the things which were taught among my people;
    neither am I mighty in writing, like unto speaking;
    for when a man speaketh by the power of the Holy Ghost
    the power of the Holy Ghost carrieth it unto the hearts of the children of men.

**jacob 1:4**

before:

    And if there were preaching which was sacred, or revelation which was great, or prophesying,
    that I should engraven the heads of them upon these plates,
    and touch upon them as much as it were possible,
    for Christ's sake, and for the sake of our people.

after (review: published lines):

    And if there were preaching which was sacred, or revelation which was great, or prophesying,
    that I should engraven the heads of them upon these plates,
    and touch upon them as much as it were possible,
    for Christ's sake, and for the sake of our people.

**jacob 2:2**

before:

    Now, my beloved brethren, I, Jacob, according to the responsibility which I am under to God,
    to magnify mine office with soberness,
    and that I might rid my garments of your sins,
    I come up into the temple this day
    that I might declare unto you the word of God.

after (review: published lines):

    Now, my beloved brethren, I, Jacob, according to the responsibility which I am under to God, to magnify mine office with soberness, and that I might rid my garments of your sins,
    I come up into the temple this day
    that I might declare unto you the word of God.

**jacob 2:5**

before:

    But behold, hearken ye unto me,
    and know that by the help of the all-powerful Creator of heaven
    and earth I can tell you concerning your thoughts, how that ye are beginning to labor in sin, which sin appeareth very abominable unto me,
    yea, and abominable unto God.

after (review: published lines):

    But behold, hearken ye unto me,
    and know that by the help of the all-powerful Creator of heaven
    and earth I can tell you concerning your thoughts, how that ye are beginning to labor in sin, which sin appeareth very abominable unto me,
    yea, and abominable unto God.

**jacob 2:6**

before:

    Yea, it grieveth my soul
    and causeth me to shrink with shame before the presence of my Maker,
    that I must testify unto you concerning the wickedness of your hearts.

after (review: published lines):

    Yea, it grieveth my soul
    and causeth me to shrink with shame before the presence of my Maker,
    that I must testify unto you concerning the wickedness of your hearts.

**jacob 2:7**

before:

    And also it grieveth me that I must use so much boldness of speech concerning you, before your wives
    and your children, many of whose feelings are exceedingly tender and chaste and delicate before God,
    which thing is pleasing unto God;

after (review: published lines):

    And also it grieveth me that I must use so much boldness of speech concerning you,
    before your wives and your children, many of whose feelings are exceedingly tender and chaste and delicate before God,
    which thing is pleasing unto God;

**jacob 6:10**

before:

    And according to the power of justice, for justice cannot be denied,
    ye must go away into that lake of fire and brimstone, whose flames are unquenchable,
    and whose smoke ascendeth up forever
    and ever, which lake of fire and brimstone is endless torment.

after (review: published lines):

    And according to the power of justice,
    for justice cannot be denied,
    ye must go away into that lake of fire and brimstone, whose flames are unquenchable,
    and whose smoke ascendeth up forever
    and ever, which lake of fire and brimstone is endless torment.

**enos 1:13**

before:

    And now behold, this was the desire which I desired of him--that if it should so be, that my people, the Nephites,
    should fall into transgression,
    and by any means be destroyed,
    and the Lamanites should not be destroyed,
    that the Lord God would preserve a record of my people, the Nephites;
    even if it so be by the power of his holy arm,
    that it might be brought forth at some future day unto the Lamanites,
    that, perhaps, they might be brought unto salvation--

after (review: published lines):

    And now behold, this was the desire which I desired of him--
    that if it should so be, that my people, the Nephites, should fall into transgression,
    and by any means be destroyed,
    and the Lamanites should not be destroyed,
    that the Lord God would preserve a record of my people, the Nephites;
    even if it so be by the power of his holy arm,
    that it might be brought forth at some future day unto the Lamanites,
    that, perhaps, they might be brought unto salvation--

**enos 1:14**

before:

    For at the present our strugglings were vain in restoring them to the true faith.
    And they swore in their wrath that, if it were possible,
    they would destroy our records and us,
    and also all the traditions of our fathers.

after (review: published lines):

    For at the present our strugglings were vain in restoring them to the true faith.
    And they swore in their wrath that, if it were possible,
    they would destroy our records and us,
    and also all the traditions of our fathers.

**jarom 1:10**

before:

    And it came to pass that the prophets of the Lord did threaten the people of Nephi, according to the word of God, that if they did not keep the commandments,
    but should fall into transgression,
    they should be destroyed from off the face of the land.

after (review: published lines):

    And it came to pass that the prophets of the Lord did threaten the people of Nephi,
    according to the word of God,
    that if they did not keep the commandments,
    but should fall into transgression,
    they should be destroyed from off the face of the land.

**omni 1:15**

before:

    Behold, it came to pass that Mosiah discovered that the people of Zarahemla came out from Jerusalem at the time that Zedekiah, king of Judah,
    was carried away captive into Babylon.

after (review: published lines):

    Behold, it came to pass that Mosiah discovered that the people of Zarahemla came out from Jerusalem at the time that Zedekiah, king of Judah,
    was carried away captive into Babylon.

**words-of-mormon 1:18**

before:

    Wherefore, with the help of these, king Benjamin,
    by laboring with all the might of his body
    and the faculty of his whole soul, and also the prophets,
    did once more establish peace in the land.

after (review: published lines):

    Wherefore, with the help of these, king Benjamin,
    by laboring with all the might of his body and the faculty of his whole soul, and also the prophets,
    did once more establish peace in the land.

**mosiah 1:13**

before:

    Yea, and moreover I say unto you, that if this highly favored people of the Lord should fall into transgression,
    and become a wicked and an adulterous people,
    that the Lord will deliver them up,
    that thereby they become weak like unto their brethren;
    and he will no more preserve them by his matchless and marvelous power,
    as he has hitherto preserved our fathers.

after (review: published lines):

    Yea, and moreover I say unto you, that if this highly favored people of the Lord should fall into transgression,
    and become a wicked and an adulterous people,
    that the Lord will deliver them up,
    that thereby they become weak like unto their brethren;
    and he will no more preserve them by his matchless and marvelous power,
    as he has hitherto preserved our fathers.

**mosiah 2:7**

before:

    For the multitude being so great that king Benjamin could not teach them all within the walls of the temple,
    therefore he caused a tower to be erected,
    that thereby his people might hear the words which he should speak unto them.

after (review: published lines):

    For the multitude being so great that king Benjamin could not teach them all within the walls of the temple,
    therefore he caused a tower to be erected,
    that thereby his people might hear the words which he should speak unto them.

**mosiah 2:27**

before:

    Therefore, as I said unto you that I had served you,
    walking with a clear conscience before God,
    even so I at this time have caused that ye should assemble yourselves together,
    that I might be found blameless,
    and that your blood should not come upon me,
    when I shall stand to be judged of God of the things whereof he hath commanded me concerning you.

after (review: published lines):

    Therefore, as I said unto you that I had served you,
    walking with a clear conscience before God,
    even so I at this time have caused that ye should assemble yourselves together,
    that I might be found blameless,
    and that your blood should not come upon me,
    when I shall stand to be judged of God of the things
    whereof he hath commanded me concerning you.

**mosiah 2:30**

before:

    For even at this time, my whole frame doth tremble exceedingly
    while attempting to speak unto you;
    but the Lord God doth support me,
    and hath suffered me that I should speak unto you, and hath commanded me that I should declare unto you this day, that my son Mosiah
    is a king and a ruler over you.

after (review: published lines):

    For even at this time, my whole frame doth tremble exceedingly
    while attempting to speak unto you;
    but the Lord God doth support me,
    and hath suffered me that I should speak unto you, and hath commanded me that I should declare unto you this day, that my son Mosiah
    is a king and a ruler over you.

**mosiah 2:31**

before:

    And now, my brethren, I would that ye should do as ye have hitherto done.
    As ye have kept my commandments, and also the commandments of my father, and have prospered,
    and have been kept from falling into the hands of your enemies,
    even so if ye shall keep the commandments of my son,
    or the commandments of God which shall be delivered unto you by him,
    ye shall prosper in the land,
    and your enemies shall have no power over you.

after (review: published lines):

    And now, my brethren, I would that ye should do as ye have hitherto done.
    As ye have kept my commandments, and also the commandments of my father, and have prospered,
    and have been kept from falling into the hands of your enemies,
    even so if ye shall keep the commandments of my son,
    or the commandments of God which shall be delivered unto you by him,
    ye shall prosper in the land,
    and your enemies shall have no power over you.

**mosiah 2:36**

before:

    And now, I say unto you, my brethren, that after ye have known and have been taught all these things,
    if ye should transgress and go contrary to that which has been spoken, that ye do withdraw yourselves from the Spirit of the Lord,
    that it may have no place in you to guide you in wisdom's paths
    that ye may be blessed, prospered, and preserved--

after (review: published lines):

    And now, I say unto you, my brethren, that after ye have known and have been taught all these things,
    if ye should transgress and go contrary to that which has been spoken, that ye do withdraw yourselves from the Spirit of the Lord,
    that it may have no place in you to guide you in wisdom's paths
    that ye may be blessed, prospered, and preserved--

**mosiah 3:5**

before:

    For behold, the time cometh, and is not far distant, that with power, the Lord Omnipotent
    who reigneth, who was, and is from all eternity to all eternity, shall come down from heaven among the children of men,
    and shall dwell in a tabernacle of clay,
    and shall go forth amongst men, working mighty miracles, such as healing the sick,
    raising the dead,
    causing the lame to walk,
    the blind to receive their sight, and the deaf to hear,
    and curing all manner of diseases.

after (review: published lines):

    For behold, the time cometh, and is not far distant, that with power, the Lord Omnipotent
    who reigneth, who was, and is from all eternity to all eternity, shall come down from heaven among the children of men,
    and shall dwell in a tabernacle of clay,
    and shall go forth amongst men,
    working mighty miracles,
    such as healing the sick,
    raising the dead,
    causing the lame to walk,
    the blind to receive their sight, and the deaf to hear,
    and curing all manner of diseases.

**mosiah 3:11**

before:

    For behold, and also his blood atoneth
    for the sins of those who have fallen
    by the transgression of Adam, who have died not knowing the will of God concerning them,
    or who have ignorantly sinned.

after (review: published lines):

    For behold, and also his blood atoneth for the sins of those who have fallen
    by the transgression of Adam, who have died not knowing the will of God concerning them,
    or who have ignorantly sinned.

**mosiah 3:21**

before:

    And behold, when that time cometh,
    none shall be found blameless before God,
    except it be little children,
    only through repentance and faith on the name of the Lord God Omnipotent.

after (review: published lines):

    And behold, when that time cometh,
    none shall be found blameless before God,
    except it be little children, only through repentance and faith on the name of the Lord God Omnipotent.

**mosiah 4:1**

before:

    And now, it came to pass that when king Benjamin had made an end of speaking the words which had been delivered unto him
    by the angel of the Lord,
    that he cast his eyes round about on the multitude,
    and behold they had fallen to the earth,
    for the fear of the Lord had come upon them.

after (review: published lines):

    And now, it came to pass that when king Benjamin had made an end of speaking the words which had been delivered unto him
    by the angel of the Lord,
    that he cast his eyes round about on the multitude,
    and behold they had fallen to the earth,
    for the fear of the Lord had come upon them.

**mosiah 4:3**

before:

    And it came to pass that after they had spoken these words
    the Spirit of the Lord came upon them,
    and they were filled with joy,
    having received a remission of their sins,
    and having peace of conscience, because of the exceeding faith which they had in Jesus Christ
    who should come, according to the words which king Benjamin had spoken unto them.

after (review: published lines):

    And it came to pass that after they had spoken these words
    the Spirit of the Lord came upon them,
    and they were filled with joy,
    having received a remission of their sins,
    and having peace of conscience, because of the exceeding faith which they had in Jesus Christ
    who should come, according to the words which king Benjamin had spoken unto them.

**mosiah 4:9**

before:

    Believe in God; believe that he is,
    and that he created all things, both in heaven and in earth; believe that he has all wisdom, and all power, both in heaven
    and in earth; believe that man doth not comprehend all the things which the Lord can comprehend.

after (review: published lines):

    Believe in God; believe that he is, and that he created all things, both in heaven
    and in earth; believe that he has all wisdom, and all power, both in heaven
    and in earth; believe that man doth not comprehend all the things which the Lord can comprehend.

**mosiah 5:5**

before:

    And we are willing to enter into a covenant with our God
    to do his will,
    and to be obedient to his commandments
    in all things that he shall command us, all the remainder of our days, that we may not bring upon ourselves a never-ending torment,
    as has been spoken by the angel,
    that we may not drink out of the cup of the wrath of God.

after (review: published lines):

    And we are willing to enter into a covenant with our God
    to do his will,
    and to be obedient to his commandments in all things that he shall command us, all the remainder of our days, that we may not bring upon ourselves a never-ending torment,
    as has been spoken by the angel,
    that we may not drink out of the cup of the wrath of God.

**mosiah 7:10**

before:

    And now, I desire to know the cause whereby ye were so bold as to come
    near the walls of the city, when I, myself, was with my guards without the gate?

after (review: published lines):

    And now, I desire to know the cause
    whereby ye were so bold as to come near the walls of the city, when I, myself, was with my guards without the gate?

**mosiah 7:18**

before:

    And it came to pass that when they had gathered themselves together that he spake unto them in this wise, saying:
    O ye, my people, lift up your heads and be comforted;
    for behold, the time is at hand,
    or is not far distant, when we shall no longer be in subjection to our enemies, notwithstanding our many strugglings,
    which have been in vain;
    yet I trust there remaineth an effectual struggle to be made.

after (review: published lines):

    And it came to pass that when they had gathered themselves together that he spake unto them in this wise, saying:
    O ye, my people, lift up your heads and be comforted;
    for behold, the time is at hand, or is not far distant,
    when we shall no longer be in subjection to our enemies, notwithstanding our many strugglings,
    which have been in vain;
    yet I trust there remaineth an effectual struggle to be made.

**mosiah 7:33**

before:

    But if ye will turn to the Lord with full purpose of heart,
    and put your trust in him,
    and serve him with all diligence of mind,
    if ye do this,
    he will, according to his own will and pleasure, deliver you out of bondage.

after (review: published lines):

    But if ye will turn to the Lord with full purpose of heart,
    and put your trust in him,
    and serve him with all diligence of mind,
    if ye do this,
    he will, according to his own will and pleasure, deliver you out of bondage.

**mosiah 8:14**

before:

    And behold, the king of the people who are in the land of Zarahemla is the man that is commanded to do these things,
    and who has this high gift from God.

after (review: published lines):

    And behold, the king of the people who are in the land of Zarahemla is the man that is commanded to do these things,
    and who has this high gift from God.

**mosiah 10:9**

before:

    And it came to pass that I caused that the women and children of my people should be hid in the wilderness;
    and I also caused that all my old men that could bear arms,
    and also all my young men that were able to bear arms,
    should gather themselves together to go to battle against the Lamanites;
    and I did place them in their ranks,
    every man according to his age.

after (review: published lines):

    And it came to pass that I caused that the women and children of my people should be hid in the wilderness;
    and I also caused that all my old men that could bear arms,
    and also all my young men that were able to bear arms,
    should gather themselves together to go to battle against the Lamanites;
    and I did place them in their ranks,
    every man according to his age.

**mosiah 10:19**

before:

    And now I, Zeniff, after having told all these things unto my people concerning the Lamanites,
    I did stimulate them to go to battle with their might,
    putting their trust in the Lord;
    therefore, we did contend with them, face to face.

after (review: published lines):

    And now I, Zeniff, after having told all these things unto my people concerning the Lamanites,
    I did stimulate them to go to battle with their might,
    putting their trust in the Lord;
    therefore, we did contend with them, face to face.

**mosiah 12:21**

before:

    How beautiful upon the mountains are the feet of him that bringeth good tidings;
    that publisheth peace;
    that bringeth good tidings of good;
    that publisheth salvation;
    that saith unto Zion, Thy God reigneth;

after (review: published lines):

    How beautiful upon the mountains
    are the feet of him that bringeth good tidings; that publisheth peace; that bringeth good tidings of good; that publisheth salvation; that saith unto Zion, Thy God reigneth;

**mosiah 13:28**

before:

    And moreover, I say unto you, that salvation doth not come by the law alone;
    and were it not for the atonement, which God himself shall make for the sins and iniquities of his people,
    that they must unavoidably perish, notwithstanding the law of Moses.

after (review: published lines):

    And moreover, I say unto you, that salvation doth not come by the law alone;
    and were it not for the atonement, which God himself shall make for the sins and iniquities of his people,
    that they must unavoidably perish, notwithstanding the law of Moses.

**mosiah 15:21**

before:

    And there cometh a resurrection,
    even a first resurrection;
    yea, even a resurrection of those that have been, and who are,
    and who shall be, even until the resurrection of Christ--
    for so shall he be called.

after (review: published lines):

    And there cometh a resurrection,
    even a first resurrection;
    yea, even a resurrection of those that have been, and who are, and who shall be, even until the resurrection of Christ--
    for so shall he be called.

**mosiah 19:26**

before:

    And also Limhi,
    being the son of the king,
    having the kingdom conferred upon him by the people,
    made oath unto the king of the Lamanites that his people should pay tribute unto him,
    even one half of all they possessed.

after (review: published lines):

    And also Limhi,
    being the son of the king,
    having the kingdom conferred upon him by the people,
    made oath unto the king of the Lamanites that his people should pay tribute unto him,
    even one half of all they possessed.

**mosiah 23:36**

before:

    And it came to pass that the Lamanites promised unto Alma
    and his brethren,
    that if they would show them the way which led to the land of Nephi
    that they would grant unto them their lives and their liberty.

after (review: published lines):

    And it came to pass that the Lamanites promised unto Alma
    and his brethren,
    that if they would show them the way which led to the land of Nephi
    that they would grant unto them their lives and their liberty.

**mosiah 25:2**

before:

    Now there were not so many of the children of Nephi,
    or so many of those who were descendants of Nephi, as there were of the people of Zarahemla,
    who was a descendant of Mulek,
    and those who came with him into the wilderness.

after (review: published lines):

    Now there were not so many of the children of Nephi,
    or so many of those who were descendants of Nephi, as there were of the people of Zarahemla,
    who was a descendant of Mulek,
    and those who came with him into the wilderness.

**mosiah 25:11**

before:

    And again, when they thought upon the Lamanites, who were their brethren, of their sinful and polluted state,
    they were filled with pain and anguish for the welfare of their souls.

after (review: published lines):

    And again, when they thought upon the Lamanites,
    who were their brethren, of their sinful and polluted state,
    they were filled with pain and anguish for the welfare of their souls.

**mosiah 25:16**

before:

    And he did exhort the people of Limhi and his brethren,
    all those that had been delivered out of bondage,
    that they should remember that it was the Lord that did deliver them.

after (review: published lines):

    And he did exhort the people of Limhi and his brethren,
    all those that had been delivered out of bondage,
    that they should remember that it was the Lord that did deliver them.

**mosiah 25:17**

before:

    And it came to pass that after Alma had taught the people many things,
    and had made an end of speaking to them, that king Limhi was desirous that he might be baptized;
    and all his people were desirous that they might be baptized also.

after (review: published lines):

    And it came to pass that after Alma had taught the people many things,
    and had made an end of speaking to them, that king Limhi was desirous that he might be baptized;
    and all his people were desirous that they might be baptized also.

**mosiah 26:31**

before:

    And ye shall also forgive one another your trespasses;
    for verily I say unto you, he that forgiveth not his neighbor's trespasses when he says that he repents,
    the same hath brought himself under condemnation.

after (review: published lines):

    And ye shall also forgive one another your trespasses;
    for verily I say unto you, he that forgiveth not his neighbor's trespasses when he says that he repents,
    the same hath brought himself under condemnation.

**mosiah 27:10**

before:

    And now it came to pass that while he was going about to destroy the church of God,
    for he did go about secretly with the sons of Mosiah seeking to destroy the church,
    and to lead astray the people of the Lord, contrary to the commandments of God, or even the king--

after (review: published lines):

    And now it came to pass that while he was going about to destroy the church of God,
    for he did go about secretly with the sons of Mosiah
    seeking to destroy the church,
    and to lead astray the people of the Lord, contrary to the commandments of God,
    or even the king--

**mosiah 28:17**

before:

    Now after Mosiah had finished translating these records,
    behold, it gave an account of the people who were destroyed,
    from the time that they were destroyed back to the building of the great tower,
    at the time the Lord confounded the language of the people
    and they were scattered abroad upon the face of all the earth,
    yea, and even from that time back until the creation of Adam.

after (review: published lines):

    Now after Mosiah had finished translating these records,
    behold, it gave an account of the people who were destroyed,
    from the time that they were destroyed back to the building of the great tower,
    at the time the Lord confounded the language of the people
    and they were scattered abroad upon the face of all the earth,
    yea, and even from that time back until the creation of Adam.

**mosiah 29:25**

before:

    Therefore, choose you by the voice of this people, judges,
    that ye may be judged according to the laws which have been given you by our fathers,
    which are correct,
    and which were given them by the hand of the Lord.

after (review: published lines):

    Therefore, choose you by the voice of this people, judges,
    that ye may be judged according to the laws which have been given you by our fathers,
    which are correct,
    and which were given them by the hand of the Lord.

**alma 1:30**

before:

    And thus, in their prosperous circumstances, they did not send away any who were naked,
    or that were hungry, or that were athirst,
    or that were sick, or that had not been nourished;
    and they did not set their hearts upon riches;
    therefore they were liberal to all,
    both old and young, both bond and free, both male and female,
    whether out of the church or in the church, having no respect to persons as to those who stood in need.

after (review: published lines):

    And thus, in their prosperous circumstances,
    they did not send away any who were naked, or that were hungry, or that were athirst, or that were sick,
    or that had not been nourished;
    and they did not set their hearts upon riches;
    therefore they were liberal to all, both old and young, both bond and free,
    both male and female, whether out of the church or in the church, having no respect to persons as to those who stood in need.

**alma 2:5**

before:

    And it came to pass that the people assembled themselves together throughout all the land,
    every man according to his mind,
    whether it were for or against Amlici,
    in separate bodies, having much dispute and wonderful contentions one with another.

after (review: published lines):

    And it came to pass that the people assembled themselves together throughout all the land,
    every man according to his mind, whether it were for or against Amlici, in separate bodies,
    having much dispute and wonderful contentions one with another.

**alma 2:27**

before:

    And behold, as they were crossing the river Sidon,
    the Lamanites and the Amlicites,
    being as numerous almost, as it were, as the sands of the sea,
    came upon them to destroy them.

after (review: published lines):

    And behold, as they were crossing the river Sidon, the Lamanites and the Amlicites, being as numerous almost, as it were, as the sands of the sea, came upon them
    to destroy them.

**alma 4:5**

before:

    And it came to pass in the seventh year of the reign of the judges there were about three thousand five hundred souls that united themselves
    to the church of God
    and were baptized.
    And thus ended the seventh year of the reign of the judges over the people of Nephi;
    and there was continual peace in all that time.

after (review: published lines):

    And it came to pass in the seventh year of the reign of the judges
    there were about three thousand five hundred souls that united themselves to the church of God and were baptized.
    And thus ended the seventh year of the reign of the judges over the people of Nephi;
    and there was continual peace in all that time.

**alma 5:2**

before:

    And these are the words which he spake to the people in the church which was established
    in the city of Zarahemla, according to his own record, saying:

after (review: published lines):

    And these are the words which he spake to the people in the church which was established
    in the city of Zarahemla, according to his own record, saying:

**alma 5:38**

before:

    Behold, I say unto you, that the good shepherd doth call you;
    yea, and in his own name he doth call you, which is the name of Christ;
    and if ye will not hearken unto the voice of the good shepherd,
    to the name by which ye are called, behold, ye are not the sheep of the good shepherd.

after (review: published lines):

    Behold, I say unto you, that the good shepherd doth call you;
    yea, and in his own name he doth call you, which is the name of Christ;
    and if ye will not hearken unto the voice of the good shepherd,
    to the name by which ye are called, behold, ye are not the sheep of the good shepherd.

**alma 5:44**

before:

    For I am called to speak after this manner, according to the holy order of God, which is in Christ Jesus;
    yea, I am commanded to stand
    and testify unto this people the things which have been spoken by our fathers concerning the things which are to come.

after (review: published lines):

    For I am called to speak after this manner, according to the holy order of God, which is in Christ Jesus;
    yea, I am commanded to stand
    and testify unto this people the things which have been spoken by our fathers concerning the things which are to come.

**alma 6:1**

before:

    And now it came to pass that after Alma had made an end of speaking unto the people of the church, which was established in the city of Zarahemla,
    he ordained priests and elders,
    by laying on his hands according to the order of God,
    to preside and watch over the church.

after (review: published lines):

    And now it came to pass that after Alma had made an end of speaking unto the people of the church, which was established in the city of Zarahemla,
    he ordained priests and elders,
    by laying on his hands according to the order of God,
    to preside and watch over the church.

**alma 7:10**

before:

    And behold, he shall be born of Mary, at Jerusalem which is the land of our forefathers,
    she being a virgin, a precious and chosen vessel, who shall be overshadowed and conceive
    by the power of the Holy Ghost, and bring forth a son,
    yea, even the Son of God.

after (review: published lines):

    And behold, he shall be born of Mary, at Jerusalem which is the land of our forefathers,
    she being a virgin,
    a precious and chosen vessel, who shall be overshadowed and conceive by the power of the Holy Ghost, and bring forth a son,
    yea, even the Son of God.

**alma 7:20**

before:

    I perceive that it has been made known unto you, by the testimony of his word, that he cannot walk in crooked paths;
    neither doth he vary
    from that which he hath said; neither hath he a shadow of turning from the right to the left,
    or from that which is right
    to that which is wrong;
    therefore, his course is one eternal round.

after (review: published lines):

    I perceive that it has been made known unto you, by the testimony of his word, that he cannot walk in crooked paths;
    neither doth he vary from that which he hath said; neither hath he a shadow of turning from the right to the left,
    or from that which is right to that which is wrong;
    therefore, his course is one eternal round.

**alma 7:25**

before:

    And may the Lord bless you,
    and keep your garments spotless,
    that ye may at last be brought to sit down with Abraham, Isaac, and Jacob, and the holy prophets who have been
    ever since the world began,
    having your garments spotless
    even as their garments are spotless,
    in the kingdom of heaven
    to go no more out.

after (review: published lines):

    And may the Lord bless you,
    and keep your garments spotless,
    that ye may at last be brought to sit down with Abraham, Isaac, and Jacob,
    and the holy prophets who have been ever since the world began,
    having your garments spotless
    even as their garments are spotless, in the kingdom of heaven to go no more out.

**alma 8:14**

before:

    And it came to pass that while he was journeying thither,
    being weighed down with sorrow,
    wading through much tribulation and anguish of soul, because of the wickedness of the people who were in the city of Ammonihah,
    it came to pass while Alma was thus weighed down with sorrow, behold an angel of the Lord appeared unto him, saying:

after (review: published lines):

    And it came to pass that while he was journeying thither,
    being weighed down with sorrow,
    wading through much tribulation and anguish of soul, because of the wickedness of the people who were in the city of Ammonihah,
    it came to pass while Alma was thus weighed down with sorrow, behold an angel of the Lord appeared unto him, saying:

**alma 9:14**

before:

    Now I would that ye should remember, that inasmuch as the Lamanites have not kept the commandments of God,
    they have been cut off from the presence of the Lord.
    Now we see that the word of the Lord has been verified in this thing,
    and the Lamanites have been cut off from his presence,
    from the beginning of their transgressions in the land.

after (review: published lines):

    Now I would that ye should remember, that inasmuch as the Lamanites have not kept the commandments of God,
    they have been cut off from the presence of the Lord.
    Now we see that the word of the Lord has been verified in this thing,
    and the Lamanites have been cut off from his presence,
    from the beginning of their transgressions in the land.

**alma 9:25**

before:

    And now for this cause, that ye may not be destroyed,
    the Lord has sent his angel to visit many of his people, declaring unto them that they must go forth
    and cry mightily unto this people, saying:
    Repent ye, for the kingdom of heaven is nigh at hand;

after (review: published lines):

    And now for this cause, that ye may not be destroyed,
    the Lord has sent his angel to visit many of his people,
    declaring unto them that they must go forth
    and cry mightily unto this people, saying:
    Repent ye, for the kingdom of heaven is nigh at hand;

**alma 10:19**

before:

    Yea, well did Mosiah say,
    who was our last king, when he was about to deliver up the kingdom, having no one to confer it upon,
    causing that this people should be governed by their own voices--
    yea, well did he say that if the time should come that the voice of this people should choose iniquity,
    that is, if the time should come that this people should fall into transgression,
    they would be ripe for destruction.

after (review: published lines):

    Yea, well did Mosiah say,
    who was our last king, when he was about to deliver up the kingdom,
    having no one to confer it upon,
    causing that this people should be governed by their own voices--
    yea, well did he say that if the time should come that the voice of this people should choose iniquity,
    that is, if the time should come that this people should fall into transgression, they would be ripe for destruction.

**alma 11:1**

before:

    Now it was in the law of Mosiah that every man who was a judge of the law,
    or those who were appointed to be judges,
    should receive wages according to the time which they labored to judge those who were brought before them
    to be judged.

after (review: published lines):

    Now it was in the law of Mosiah that every man who was a judge of the law,
    or those who were appointed to be judges,
    should receive wages according to the time which they labored to judge those who were brought before them
    to be judged.

**alma 11:44**

before:

    Now, this restoration shall come to all,
    both old and young, both bond and free,
    both male and female,
    both the wicked and the righteous;
    and even there shall not so much as a hair of their heads be lost;
    but every thing shall be restored to its perfect frame,
    as it is now, or in the body,
    and shall be brought
    and be arraigned before the bar of Christ the Son,
    and God the Father,
    and the Holy Spirit, which is one Eternal God,
    to be judged according to their works,
    whether they be good
    or whether they be evil.

after (review: published lines):

    Now, this restoration shall come to all,
    both old and young, both bond and free,
    both male and female, both the wicked and the righteous;
    and even there shall not so much as a hair of their heads be lost;
    but every thing shall be restored to its perfect frame,
    as it is now, or in the body,
    and shall be brought
    and be arraigned before the bar of Christ
    the Son, and God the Father, and the Holy Spirit,
    which is one Eternal God,
    to be judged according to their works,
    whether they be good
    or whether they be evil.

**alma 12:4**

before:

    And thou seest that we know that thy plan was a very subtle plan, as to the subtlety of the devil,
    for to lie and to deceive this people
    that thou mightest set them against us, to revile us
    and to cast us out--

after (review: published lines):

    And thou seest that we know that thy plan was a very subtle plan, as to the subtlety of the devil,
    for to lie
    and to deceive this people that thou mightest set them against us, to revile us
    and to cast us out--

**alma 12:28**

before:

    And after God had appointed that these things should come unto man,
    behold, then he saw that it was expedient that man should know concerning the things whereof he had appointed unto them;

after (review: published lines):

    And after God had appointed that these things should come unto man, behold, then he saw that it was expedient that man should know concerning the things whereof he had appointed unto them;

**alma 13:18**

before:

    But Melchizedek having exercised mighty faith,
    and received the office of the high priesthood according to the holy order of God,
    did preach repentance unto his people.
    And behold, they did repent;
    and Melchizedek did establish peace in the land in his days;
    therefore he was called the prince of peace,
    for he was the king of Salem;
    and he did reign under his father.

after (review: published lines):

    But Melchizedek having exercised mighty faith,
    and received the office of the high priesthood according to the holy order of God,
    did preach repentance unto his people.
    And behold, they did repent;
    and Melchizedek did establish peace in the land in his days;
    therefore he was called the prince of peace,
    for he was the king of Salem;
    and he did reign under his father.

**alma 16:3**

before:

    And now it came to pass, before the Nephites could raise a sufficient army to drive them out of the land,
    they had destroyed the people who were in the city of Ammonihah,
    and also some around the borders of Noah,
    and taken others captive into the wilderness.

after (review: published lines):

    And now it came to pass, before the Nephites could raise a sufficient army to drive them out of the land,
    they had destroyed the people who were in the city of Ammonihah,
    and also some around the borders of Noah,
    and taken others captive into the wilderness.

**alma 16:18**

before:

    Now those priests who did go forth among the people did preach against all lyings, and deceivings, and envyings, and strifes, and malice, and revilings,
    and stealing, robbing, plundering, murdering,
    committing adultery, and all manner of lasciviousness,
    crying that these things ought not so to be--

after (review: published lines):

    Now those priests who did go forth among the people
    did preach against all lyings, and deceivings, and envyings, and strifes, and malice, and revilings, and stealing, robbing, plundering, murdering,
    committing adultery, and all manner of lasciviousness,
    crying that these things ought not so to be--

**alma 17:1**

before:

    And now it came to pass that as Alma was journeying from the land of Gideon southward, away to the land of Manti,
    behold, to his astonishment, he met with the sons of Mosiah journeying towards the land of Zarahemla.

after (review: published lines):

    And now it came to pass that as Alma was journeying from the land of Gideon southward, away to the land of Manti,
    behold, to his astonishment, he met with the sons of Mosiah journeying towards the land of Zarahemla.

**alma 17:6**

before:

    Now these were their journeyings:
    Having taken leave of their father, Mosiah,
    in the first year of the judges;
    having refused the kingdom which their father was desirous to confer upon them,
    and also this was the minds of the people;

after (review: published lines):

    Now these were their journeyings:
    Having taken leave of their father, Mosiah,
    in the first year of the judges;
    having refused the kingdom which their father was desirous to confer upon them,
    and also this was the minds of the people;

**alma 19:17**

before:

    Thus, having been converted to the Lord,
    and never having made it known,
    therefore, when she saw that all the servants of Lamoni had fallen to the earth,
    and also her mistress, the queen, and the king, and Ammon lay prostrate upon the earth,
    she knew that it was the power of God;
    and supposing that this opportunity,
    by making known unto the people what had happened among them,
    that by beholding this scene
    it would cause them to believe in the power of God,
    therefore she ran forth from house to house,
    making it known unto the people.

after (review: published lines):

    Thus, having been converted to the Lord,
    and never having made it known,
    therefore, when she saw that all the servants of Lamoni had fallen to the earth,
    and also her mistress, the queen, and the king, and Ammon lay prostrate upon the earth,
    she knew that it was the power of God;
    and supposing that this opportunity,
    by making known unto the people what had happened among them,
    that by beholding this scene
    it would cause them to believe in the power of God,
    therefore she ran forth from house to house,
    making it known unto the people.

**alma 20:26**

before:

    And when he saw that Ammon had no desire to destroy him,
    and when he also saw the great love he had for his son Lamoni,
    he was astonished exceedingly, and said:
    Because this is all that thou hast desired,
    that I would release thy brethren,
    and suffer that my son Lamoni should retain his kingdom,
    behold, I will grant unto you that my son may retain his kingdom from this time and forever;
    and I will govern him no more--

after (review: published lines):

    And when he saw that Ammon had no desire to destroy him,
    and when he also saw the great love he had for his son Lamoni,
    he was astonished exceedingly, and said:
    Because this is all that thou hast desired, that I would release thy brethren,
    and suffer that my son Lamoni should retain his kingdom,
    behold, I will grant unto you that my son may retain his kingdom from this time and forever;
    and I will govern him no more--

**alma 21:1**

before:

    Now when Ammon and his brethren separated themselves in the borders of the land of the Lamanites,
    behold Aaron took his journey towards the land which was called by the Lamanites, Jerusalem,
    calling it after the land of their fathers' nativity;
    and it was away joining the borders of Mormon.

after (review: published lines):

    Now when Ammon and his brethren separated themselves in the borders of the land of the Lamanites,
    behold Aaron took his journey towards the land which was called by the Lamanites, Jerusalem, calling it after the land of their fathers' nativity;
    and it was away joining the borders of Mormon.

**alma 22:19**

before:

    And it came to pass that his servants ran
    and told the queen all that had happened unto the king.
    And she came in unto the king;
    and when she saw him lay
    as if he were dead,
    and also Aaron and his brethren standing
    as though they had been the cause of his fall,
    she was angry with them,
    and commanded that her servants, or the servants of the king, should take them
    and slay them.

after (review: published lines):

    And it came to pass that his servants ran
    and told the queen all that had happened unto the king.
    And she came in unto the king;
    and when she saw him lay
    as if he were dead, and also Aaron and his brethren standing as though they had been the cause of his fall,
    she was angry with them,
    and commanded that her servants, or the servants of the king, should take them
    and slay them.

**alma 22:22**

before:

    Now when Aaron saw the determination of the queen, he,
    also knowing the hardness of the hearts of the people,
    feared lest that a multitude should assemble themselves together,
    and there should be a great contention and a disturbance among them;
    therefore he put forth his hand
    and raised the king from the earth,
    and said unto him: Stand.
    And he stood upon his feet,
    receiving his strength.

after (review: published lines):

    Now when Aaron saw the determination of the queen,
    he, also knowing the hardness of the hearts of the people, feared lest that a multitude should assemble themselves together,
    and there should be a great contention and a disturbance among them;
    therefore he put forth his hand
    and raised the king from the earth,
    and said unto him: Stand.
    And he stood upon his feet,
    receiving his strength.

**alma 24:5**

before:

    Now when Ammon and his brethren and all those who had come up with him saw the preparations of the Lamanites to destroy their brethren,
    they came forth to the land of Midian,
    and there Ammon met all his brethren;
    and from thence they came to the land of Ishmael
    that they might hold a council with Lamoni
    and also with his brother Anti-Nephi-Lehi, what they should do to defend themselves against the Lamanites.

after (review: published lines):

    Now when Ammon and his brethren and all those who had come up with him saw the preparations of the Lamanites
    to destroy their brethren,
    they came forth to the land of Midian,
    and there Ammon met all his brethren;
    and from thence they came to the land of Ishmael that they might hold a council with Lamoni and also with his brother
    Anti-Nephi-Lehi, what they should do to defend themselves against the Lamanites.

**alma 24:9**

before:

    And behold, I also thank my God, that by opening this correspondence
    we have been convinced of our sins, and of the many murders which we have committed.

after (review: published lines):

    And behold, I also thank my God, that by opening this correspondence
    we have been convinced of our sins, and of the many murders which we have committed.

**alma 24:11**

before:

    And now behold, my brethren, since it has been all that we could do
    (as we were the most lost of all mankind)
    to repent of all our sins and the many murders which we have committed,
    and to get God to take them away from our hearts,
    for it was all we could do to repent sufficiently before God
    that he would take away our stain--

after (review: published lines):

    And now behold, my brethren, since it has been all that we could do
    (as we were the most lost of all mankind)
    to repent of all our sins and the many murders which we have committed,
    and to get God to take them away from our hearts,
    for it was all we could do to repent sufficiently before God
    that he would take away our stain--

**alma 24:15**

before:

    Oh, how merciful is our God!
    And now behold, since it has been as much as we could do to get our stains taken away from us,
    and our swords are made bright,
    let us hide them away
    that they may be kept bright,
    as a testimony to our God at the last day, or at the day that we shall be brought to stand before him
    to be judged, that we have not stained our swords in the blood of our brethren
    since he imparted his word unto us
    and has made us clean thereby.

after (review: published lines):

    Oh, how merciful is our God!
    And now behold, since it has been as much as we could do to get our stains taken away from us,
    and our swords are made bright,
    let us hide them away that they may be kept bright, as a testimony to our God at the last day, or at the day that we shall be brought to stand
    before him to be judged, that we have not stained our swords in the blood of our brethren
    since he imparted his word unto us
    and has made us clean thereby.

**alma 24:18**

before:

    And this they did,
    it being in their view a testimony to God,
    and also to men, that they never would use weapons again for the shedding of man's blood;
    and this they did,
    vouching and covenanting with God, that rather than shed the blood of their brethren
    they would give up their own lives;
    and rather than take away from a brother
    they would give unto him;
    and rather than spend their days in idleness
    they would labor abundantly with their hands.

after (review: published lines):

    And this they did,
    it being in their view a testimony to God, and also to men, that they never would use weapons again
    for the shedding of man's blood;
    and this they did, vouching and covenanting with God, that rather than shed the blood of their brethren they would give up their own lives;
    and rather than take away from a brother they would give unto him;
    and rather than spend their days in idleness they would labor abundantly with their hands.

**alma 24:30**

before:

    And thus we can plainly discern, that after a people have been once enlightened by the Spirit of God,
    and have had great knowledge of things pertaining to righteousness,
    and then have fallen away into sin and transgression,
    they become more hardened,
    and thus their state becomes worse than though they had never known these things.

after (review: published lines):

    And thus we can plainly discern, that after a people have been once enlightened by the Spirit of God,
    and have had great knowledge of things pertaining to righteousness,
    and then have fallen away into sin and transgression,
    they become more hardened,
    and thus their state becomes worse than though they had never known these things.

**alma 25:6**

before:

    For many of them,
    after having suffered much loss and so many afflictions,
    began to be stirred up in remembrance of the words which Aaron and his brethren had preached to them in their land;
    therefore they began to disbelieve the traditions of their fathers,
    and to believe in the Lord,
    and that he gave great power unto the Nephites;
    and thus there were many of them converted in the wilderness.

after (review: published lines):

    For many of them,
    after having suffered much loss and so many afflictions,
    began to be stirred up in remembrance of the words which Aaron and his brethren had preached to them in their land;
    therefore they began to disbelieve the traditions of their fathers,
    and to believe in the Lord,
    and that he gave great power unto the Nephites;
    and thus there were many of them converted in the wilderness.

**alma 27:2**

before:

    And it came to pass that the Amalekites, because of their loss, were exceedingly angry.
    And when they saw that they could not seek revenge from the Nephites,
    they began to stir up the people in anger against their brethren,
    the people of Anti-Nephi-Lehi;
    therefore they began again to destroy them.

after (review: published lines):

    And it came to pass that the Amalekites, because of their loss, were exceedingly angry.
    And when they saw that they could not seek revenge from the Nephites,
    they began to stir up the people in anger against their brethren, the people of Anti-Nephi-Lehi;
    therefore they began again to destroy them.

**alma 27:25**

before:

    Now, it came to pass that when Ammon had heard this,
    he returned to the people of Anti-Nephi-Lehi, and also Alma with him, into the wilderness, where they had pitched their tents,
    and made known unto them all these things.
    And Alma also related unto them his conversion, with Ammon and Aaron, and his brethren.

after (review: published lines):

    Now, it came to pass that when Ammon had heard this,
    he returned to the people of Anti-Nephi-Lehi, and also Alma with him, into the wilderness, where they had pitched their tents,
    and made known unto them all these things.
    And Alma also related unto them his conversion, with Ammon and Aaron, and his brethren.

**alma 32:14**

before:

    And now, as I said unto you, that because ye were compelled to be humble
    ye were blessed,
    do ye not suppose that they are more blessed who truly humble themselves because of the word?

after (review: published lines):

    And now, as I said unto you, that because ye were compelled to be humble
    ye were blessed,
    do ye not suppose that they are more blessed who truly humble themselves because of the word?

**alma 32:19**

before:

    And now, how much more cursed is he that knoweth the will of God
    and doeth it not, than he that only believeth, or only hath cause to believe, and falleth into transgression?

after (review: published lines):

    And now, how much more cursed is he that knoweth the will of God and doeth it not, than he that only believeth, or only hath cause to believe,
    and falleth into transgression?

**alma 34:30**

before:

    And now, my brethren, I would that, after ye have received so many witnesses,
    seeing that the holy scriptures testify of these things, ye come forth and bring fruit unto repentance.

after (review: published lines):

    And now, my brethren, I would that, after ye have received so many witnesses,
    seeing that the holy scriptures testify of these things, ye come forth
    and bring fruit unto repentance.

**alma 34:33**

before:

    And now, as I said unto you before, as ye have had so many witnesses,
    therefore, I beseech of you that ye do not procrastinate the day of your repentance until the end;
    for after this day of life, which is given us to prepare for eternity,
    behold, if we do not improve our time while in this life,
    then cometh the night of darkness wherein there can be no labor performed.

after (review: published lines):

    And now, as I said unto you before, as ye have had so many witnesses,
    therefore, I beseech of you that ye do not procrastinate the day of your repentance until the end;
    for after this day of life, which is given us to prepare for eternity,
    behold, if we do not improve our time while in this life,
    then cometh the night of darkness
    wherein there can be no labor performed.

**alma 34:34**

before:

    Ye cannot say, when ye are brought to that awful crisis, that I will repent,
    that I will return to my God.
    Nay, ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

after (review: published lines):

    Ye cannot say, when ye are brought to that awful crisis, that I will repent,
    that I will return to my God.
    Nay, ye cannot say this; for that same spirit which doth possess your bodies
    at the time that ye go out of this life, that same spirit will have power to possess your body in that eternal world.

**alma 35:3**

before:

    And it came to pass that after the more popular part of the Zoramites had consulted together concerning the words which had been preached unto them,
    they were angry because of the word,
    for it did destroy their craft;
    therefore they would not hearken unto the words.

after (review: published lines):

    And it came to pass that after the more popular part of the Zoramites had consulted together concerning the words which had been preached unto them,
    they were angry because of the word,
    for it did destroy their craft;
    therefore they would not hearken unto the words.

**alma 35:6**

before:

    And it came to pass that after they had found out the minds of all the people,
    those who were in favor of the words which had been spoken by Alma and his brethren were cast out of the land;
    and they were many;
    and they came over also into the land of Jershon.

after (review: published lines):

    And it came to pass that after they had found out the minds of all the people,
    those who were in favor of the words which had been spoken by Alma and his brethren were cast out of the land;
    and they were many;
    and they came over also into the land of Jershon.

**alma 35:15**

before:

    Now Alma, being grieved for the iniquity of his people,
    yea for the wars,
    and the bloodsheds, and the contentions which were among them;
    and having been to declare the word, or sent to declare the word,
    among all the people in every city;
    and seeing that the hearts of the people began to wax hard,
    and that they began to be offended because of the strictness of the word,
    his heart was exceedingly sorrowful.

after (review: published lines):

    Now Alma, being grieved for the iniquity of his people,
    yea for the wars,
    and the bloodsheds, and the contentions which were among them;
    and having been to declare the word, or sent to declare the word, among all the people in every city;
    and seeing that the hearts of the people began to wax hard,
    and that they began to be offended because of the strictness of the word,
    his heart was exceedingly sorrowful.

**alma 36:11**

before:

    And the angel spake more things unto me, which were heard by my brethren,
    but I did not hear them;
    for when I heard the words--If thou wilt be destroyed of thyself, seek no more to destroy the church of God--
    I was struck with such great fear and amazement
    lest perhaps I should be destroyed,
    that I fell to the earth
    and I did hear no more.

after (review: published lines):

    And the angel spake more things unto me, which were heard by my brethren,
    but I did not hear them;
    for when I heard the words--If thou wilt be destroyed of thyself, seek no more to destroy the church of God--
    I was struck with such great fear and amazement
    lest perhaps I should be destroyed, that I fell to the earth
    and I did hear no more.

**alma 37:28**

before:

    For behold, there is a curse upon all this land, that destruction shall come upon all those workers of darkness,
    according to the power of God, when they are fully ripe;
    therefore I desire that this people might not be destroyed.

after (review: published lines):

    For behold, there is a curse upon all this land, that destruction shall come upon all those workers of darkness,
    according to the power of God, when they are fully ripe;
    therefore I desire that this people might not be destroyed.

**alma 38:1**

before:

    My son, give ear to my words,
    for I say unto you, even as I said unto Helaman, that inasmuch as ye shall keep the commandments of God
    ye shall prosper in the land;
    and inasmuch as ye will not keep the commandments of God
    ye shall be cut off from his presence.

after (review: published lines):

    My son, give ear to my words,
    for I say unto you, even as I said unto Helaman, that inasmuch as ye shall keep the commandments of God
    ye shall prosper in the land;
    and inasmuch as ye will not keep the commandments of God
    ye shall be cut off from his presence.

**alma 41:4**

before:

    And if their works are evil
    they shall be restored unto them for evil.
    Therefore, all things shall be restored to their proper order,
    every thing to its natural frame--
    mortality raised to immortality, corruption to incorruption--
    raised to endless happiness to inherit the kingdom of God,
    or to endless misery to inherit the kingdom of the devil,
    the one on one hand,
    the other on the other--

after (review: published lines):

    And if their works are evil
    they shall be restored unto them for evil.
    Therefore, all things shall be restored to their proper order,
    every thing to its natural frame--
    mortality raised to immortality, corruption to incorruption--
    raised to endless happiness to inherit the kingdom of God,
    or to endless misery to inherit the kingdom of the devil,
    the one on one hand,
    the other on the other--

**alma 42:11**

before:

    And now remember, my son, if it were not for the plan of redemption,
    (laying it aside)
    as soon as they were dead
    their souls were miserable, being cut off from the presence of the Lord.

after (review: published lines):

    And now remember, my son, if it were not for the plan of redemption,
    (laying it aside)
    as soon as they were dead
    their souls were miserable, being cut off from the presence of the Lord.

**alma 43:25**

before:

    Now Moroni, leaving a part of his army in the land of Jershon,
    lest by any means
    a part of the Lamanites should come into that land
    and take possession of the city, took the remaining part of his army
    and marched over into the land of Manti.

after (review: published lines):

    Now Moroni, leaving a part of his army in the land of Jershon, lest by any means
    a part of the Lamanites should come into that land
    and take possession of the city,
    took the remaining part of his army
    and marched over into the land of Manti.

**alma 43:35**

before:

    And as the Lamanites had passed the hill Riplah,
    and came into the valley,
    and began to cross the river Sidon,
    the army which was concealed on the south of the hill, which was led
    by a man whose name was Lehi,
    and he led his army forth
    and encircled the Lamanites about on the east in their rear.

after (review: published lines):

    And as the Lamanites had passed the hill Riplah,
    and came into the valley,
    and began to cross the river Sidon,
    the army which was concealed on the south of the hill, which was led
    by a man whose name was Lehi,
    and he led his army forth
    and encircled the Lamanites about on the east in their rear.

**alma 43:46**

before:

    And they were doing that which they felt was the duty which they owed to their God;
    for the Lord had said unto them, and also unto their fathers, that:
    Inasmuch as ye are not guilty of the first offense, neither the second,
    ye shall not suffer yourselves to be slain by the hands of your enemies.

after (review: published lines):

    And they were doing that which they felt
    was the duty which they owed to their God;
    for the Lord had said unto them, and also unto their fathers, that:
    Inasmuch as ye are not guilty of the first offense,
    neither the second, ye shall not suffer yourselves to be slain by the hands of your enemies.

**alma 43:53**

before:

    Therefore when Zerahemnah saw the men of Lehi on the east of the river Sidon,
    and the armies of Moroni on the west of the river Sidon,
    that they were encircled about by the Nephites,
    they were struck with terror.

after (review: published lines):

    Therefore when Zerahemnah saw the men of Lehi on the east of the river Sidon,
    and the armies of Moroni on the west of the river Sidon,
    that they were encircled about by the Nephites,
    they were struck with terror.

**alma 46:10**

before:

    Yea, we see that Amalickiah,
    because he was a man of cunning device
    and a man of many flattering words,
    that he led away the hearts of many people to do wickedly;
    yea, and to seek to destroy the church of God,
    and to destroy the foundation of liberty which God had granted unto them,
    or which blessing God had sent upon the face of the land for the righteous' sake.

after (review: published lines):

    Yea, we see that Amalickiah, because he was a man of cunning device
    and a man of many flattering words,
    that he led away the hearts of many people to do wickedly;
    yea, and to seek to destroy the church of God,
    and to destroy the foundation of liberty which God had granted unto them,
    or which blessing God had sent upon the face of the land for the righteous' sake.

**alma 46:21**

before:

    And it came to pass that when Moroni had proclaimed these words,
    behold, the people came running together with their armor girded about their loins, rending their garments in token,
    or as a covenant, that they would not forsake the Lord
    their God; or, in other words,
    if they should transgress the commandments of God,
    or fall into transgression, and be ashamed to take upon them the name of Christ,
    the Lord should rend them
    even as they had rent their garments.

after (review: published lines):

    And it came to pass that when Moroni had proclaimed these words,
    behold, the people came running together with their armor girded about their loins,
    rending their garments in token, or as a covenant,
    that they would not forsake the Lord their God;
    or, in other words,
    if they should transgress the commandments of God,
    or fall into transgression,
    and be ashamed to take upon them the name of Christ,
    the Lord should rend them
    even as they had rent their garments.

**alma 47:12**

before:

    And it came to pass that when Amalickiah found that he could not get Lehonti to come down off from the mount,
    he went up into the mount, nearly to Lehonti's camp;
    and he sent again the fourth time his message unto Lehonti, desiring that he would come down,
    and that he would bring his guards with him.

after (review: published lines):

    And it came to pass that when Amalickiah found that he could not get Lehonti to come down off from the mount,
    he went up into the mount, nearly to Lehonti's camp;
    and he sent again the fourth time his message unto Lehonti, desiring that he would come down,
    and that he would bring his guards with him.

**alma 47:32**

before:

    And now it came to pass that the queen, when she had heard that the king was slain--
    for Amalickiah had sent an embassy to the queen informing her that the king had been slain by his servants,
    that he had pursued them with his army,
    but it was in vain,
    and they had made their escape--

after (review: published lines):

    And now it came to pass that the queen, when she had heard that the king was slain--
    for Amalickiah had sent an embassy to the queen informing her that the king had been slain by his servants,
    that he had pursued them with his army,
    but it was in vain,
    and they had made their escape--

**alma 47:36**

before:

    Now these dissenters, having the same instruction and the same information of the Nephites,
    yea, having been instructed in the same knowledge of the Lord,
    nevertheless, it is strange to relate,
    not long after their dissensions they became more hardened and impenitent,
    and more wild, wicked and ferocious than the Lamanites--drinking in with the traditions of the Lamanites;
    giving way to indolence, and all manner of lasciviousness;
    yea, entirely forgetting the Lord their God.

after (review: published lines):

    Now these dissenters,
    having the same instruction and the same information of the Nephites,
    yea, having been instructed in the same knowledge of the Lord,
    nevertheless, it is strange to relate,
    not long after their dissensions they became more hardened and impenitent, and more wild, wicked and ferocious than the Lamanites--
    drinking in with the traditions of the Lamanites;
    giving way to indolence, and all manner of lasciviousness;
    yea, entirely forgetting the Lord their God.

**alma 48:7**

before:

    Now it came to pass that while Amalickiah had thus been obtaining power by fraud and deceit,
    Moroni, on the other hand, had been preparing the minds of the people to be faithful unto the Lord their God.

after (review: published lines):

    Now it came to pass that while Amalickiah had thus been obtaining power by fraud and deceit,
    Moroni, on the other hand, had been preparing the minds of the people to be faithful unto the Lord their God.

**alma 48:17**

before:

    Yea, verily, verily
    I say unto you, if all men had been, and were,
    and ever would be, like unto Moroni,
    behold, the very powers of hell would have been shaken forever;
    yea, the devil would never have power over the hearts of the children of men.

after (review: published lines):

    Yea, verily, verily I say unto you, if all men had been, and were, and ever would be, like unto Moroni, behold, the very powers of hell would have been shaken forever;
    yea, the devil would never have power over the hearts of the children of men.

**alma 49:3**

before:

    Behold, I said that the city of Ammonihah had been rebuilt.
    I say unto you, yea, that it was in part rebuilt;
    and because the Lamanites had destroyed it once because of the iniquity of the people,
    they supposed that it would again become an easy prey for them.

after (review: published lines):

    Behold, I said that the city of Ammonihah had been rebuilt.
    I say unto you, yea, that it was in part rebuilt;
    and because the Lamanites had destroyed it once because of the iniquity of the people,
    they supposed that it would again become an easy prey for them.

**alma 49:27**

before:

    Yea, he was exceedingly wroth,
    and he did curse God,
    and also Moroni, swearing with an oath that he would drink his blood;
    and this because Moroni had kept the commandments of God
    in preparing for the safety of his people.

after (review: published lines):

    Yea, he was exceedingly wroth,
    and he did curse God, and also Moroni,
    swearing with an oath that he would drink his blood;
    and this because Moroni had kept the commandments of God
    in preparing for the safety of his people.

**alma 49:28**

before:

    And it came to pass, that on the other hand,
    the people of Nephi did thank the Lord their God,
    because of his matchless power in delivering them from the hands of their enemies.

after (review: published lines):

    And it came to pass, that on the other hand, the people of Nephi did thank the Lord their God,
    because of his matchless power in delivering them from the hands of their enemies.

**alma 50:9**

before:

    And it came to pass that when Moroni had driven all the Lamanites out of the east wilderness, which was north of the lands of their own possessions,
    he caused that the inhabitants who were in the land of Zarahemla and in the land round about should go forth into the east wilderness,
    even to the borders by the seashore,
    and possess the land.

after (review: published lines):

    And it came to pass that when Moroni had driven all the Lamanites out of the east wilderness, which was north of the lands of their own possessions,
    he caused that the inhabitants who were in the land of Zarahemla and in the land round about should go forth into the east wilderness,
    even to the borders by the seashore,
    and possess the land.

**alma 50:11**

before:

    And thus he cut off all the strongholds of the Lamanites in the east wilderness,
    yea, and also on the west,
    fortifying the line between the Nephites and the Lamanites, between the land of Zarahemla
    and the land of Nephi, from the west sea, running by the head of the river Sidon
    --the Nephites possessing all the land northward,
    yea, even all the land which was northward of the land Bountiful,
    according to their pleasure.

after (review: published lines):

    And thus he cut off all the strongholds of the Lamanites in the east wilderness,
    yea, and also on the west,
    fortifying the line between the Nephites and the Lamanites, between the land of Zarahemla
    and the land of Nephi, from the west sea, running by the head of the river Sidon
    --the Nephites possessing all the land northward,
    yea, even all the land which was northward of the land
    Bountiful, according to their pleasure.

**alma 50:14**

before:

    And they also began a foundation for a city between the city of Moroni
    and the city of Aaron, joining the borders of Aaron and Moroni;
    and they called the name of the city, or the land, Nephihah.

after (review: published lines):

    And they also began a foundation for a city between the city of Moroni
    and the city of Aaron, joining the borders of Aaron and Moroni;
    and they called the name of the city, or the land, Nephihah.

**alma 50:35**

before:

    And it came to pass that the army which was sent by Moroni, which was led by a man whose name was Teancum, did meet the people of Morianton;
    and so stubborn were the people of Morianton, (being inspired by his wickedness
    and his flattering words) that a battle commenced between them, in the which Teancum did slay Morianton
    and defeat his army,
    and took them prisoners,
    and returned to the camp of Moroni.
    And thus ended the twenty and fourth year of the reign of the judges over the people of Nephi.

after (review: published lines):

    And it came to pass that the army which was sent by Moroni, which was led by a man whose name was Teancum, did meet the people of Morianton;
    and so stubborn were the people of Morianton,
    (being inspired by his wickedness and his flattering words)
    that a battle commenced between them, in the which Teancum did slay Morianton
    and defeat his army,
    and took them prisoners,
    and returned to the camp of Moroni.
    And thus ended the twenty and fourth year of the reign of the judges over the people of Nephi.

**alma 50:38**

before:

    Nevertheless, he had refused Alma to take possession of those records and those things which were esteemed by Alma
    and his fathers
    to be most sacred;
    therefore Alma had conferred them upon his son, Helaman.

after (review: published lines):

    Nevertheless, he had refused Alma to take possession of those records
    and those things which were esteemed by Alma and his fathers to be most sacred;
    therefore Alma had conferred them upon his son, Helaman.

**alma 51:7**

before:

    And it came to pass that this matter of their contention was settled by the voice of the people.
    And it came to pass that the voice of the people came in favor of the freemen,
    and Pahoran retained the judgment-seat, which caused much rejoicing among the brethren of Pahoran
    and also many of the people of liberty, who also put the king-men to silence,
    that they durst not oppose
    but were obliged to maintain the cause of freedom.

after (review: published lines):

    And it came to pass that this matter of their contention was settled by the voice of the people.
    And it came to pass that the voice of the people came in favor of the freemen,
    and Pahoran retained the judgment-seat, which caused much rejoicing among the brethren of Pahoran
    and also many of the people of liberty, who also put the king-men to silence,
    that they durst not oppose
    but were obliged to maintain the cause of freedom.

**alma 51:22**

before:

    Behold, it came to pass that while Moroni was thus breaking down the wars and contentions among his own people,
    and subjecting them to peace and civilization,
    and making regulations to prepare for war against the Lamanites,
    behold, the Lamanites had come into the land of Moroni, which was in the borders by the seashore.

after (review: published lines):

    Behold, it came to pass that while Moroni was thus breaking down the wars and contentions among his own people,
    and subjecting them to peace and civilization,
    and making regulations to prepare for war against the Lamanites,
    behold, the Lamanites had come into the land of Moroni, which was in the borders by the seashore.

**alma 51:26**

before:

    And thus he went on,
    taking possession of many cities, the city of Nephihah,
    and the city of Lehi,
    and the city of Morianton,
    and the city of Omner,
    and the city of Gid,
    and the city of Mulek, all of which were on the east borders by the seashore.

after (review: published lines):

    And thus he went on,
    taking possession of many cities, the city of Nephihah,
    and the city of Lehi,
    and the city of Morianton,
    and the city of Omner,
    and the city of Gid,
    and the city of Mulek, all of which were on the east borders by the seashore.

**alma 52:1**

before:

    And now, it came to pass in the twenty and sixth year of the reign of the judges over the people of Nephi, behold, when the Lamanites awoke
    on the first morning of the first month, behold, they found Amalickiah was dead in his own tent;
    and they also saw that Teancum was ready to give them battle on that day.

after (review: published lines):

    And now, it came to pass in the twenty and sixth year of the reign of the judges over the people of Nephi, behold, when the Lamanites awoke
    on the first morning of the first month, behold, they found Amalickiah was dead in his own tent;
    and they also saw that Teancum was ready to give them battle on that day.

**alma 52:5**

before:

    And now, Teancum saw that the Lamanites were determined to maintain those cities which they had taken,
    and those parts of the land
    which they had obtained possession of;
    and also seeing the enormity of their number,
    Teancum thought it was not expedient that he should attempt to attack them in their forts.

after (review: published lines):

    And now, Teancum saw that the Lamanites were determined to maintain those cities which they had taken,
    and those parts of the land which they had obtained possession of;
    and also seeing the enormity of their number, Teancum thought it was not expedient that he should attempt to attack them in their forts.

**alma 52:24**

before:

    And it came to pass that when the Lamanites saw that he began to flee,
    they took courage
    and pursued them with vigor.
    And while Teancum was thus leading away the Lamanites
    who were pursuing them in vain,
    behold, Moroni commanded that a part of his army who were with him should march forth into the city,
    and take possession of it.

after (review: published lines):

    And it came to pass that when the Lamanites saw that he began to flee,
    they took courage
    and pursued them with vigor.
    And while Teancum was thus leading away the Lamanites
    who were pursuing them in vain,
    behold, Moroni commanded that a part of his army who were with him should march forth into the city,
    and take possession of it.

**alma 52:31**

before:

    And it came to pass that before the Lamanites had retreated far
    they were surrounded by the Nephites,
    by the men of Moroni on one hand,
    and the men of Lehi on the other,
    all of whom were fresh and full of strength;
    but the Lamanites were wearied because of their long march.

after (review: published lines):

    And it came to pass that before the Lamanites had retreated far
    they were surrounded by the Nephites,
    by the men of Moroni on one hand,
    and the men of Lehi on the other,
    all of whom were fresh and full of strength;
    but the Lamanites were wearied because of their long march.

**alma 52:33**

before:

    And it came to pass that Jacob,
    being their leader,
    being also a Zoramite,
    and having an unconquerable spirit,
    he led the Lamanites forth to battle with exceeding fury against Moroni.

after (review: published lines):

    And it came to pass that Jacob, being their leader, being also a Zoramite,
    and having an unconquerable spirit,
    he led the Lamanites forth to battle with exceeding fury against Moroni.

**alma 53:19**

before:

    And now behold, as they never had hitherto been a disadvantage to the Nephites,
    they became now at this period of time also a great support;
    for they took their weapons of war,
    and they would that Helaman should be their leader.

after (review: published lines):

    And now behold, as they never had hitherto been a disadvantage to the Nephites,
    they became now at this period of time also a great support;
    for they took their weapons of war,
    and they would that Helaman should be their leader.

**alma 54:22**

before:

    And if it so be that there is a devil and a hell,
    behold will he not send you there to dwell with my brother whom ye have murdered, whom ye have hinted that he hath gone to such a place?
    But behold these things matter not.

after (review: published lines):

    And if it so be that there is a devil and a hell, behold will he not send you there to dwell with my brother whom ye have murdered, whom ye have hinted that he hath gone to such a place?
    But behold these things matter not.

**alma 56:7**

before:

    But in the twenty and sixth year, when they saw our afflictions and our tribulations for them,
    they were about to break the covenant which they had made
    and take up their weapons of war in our defence.

after (review: published lines):

    But in the twenty and sixth year, when they saw our afflictions and our tribulations for them,
    they were about to break the covenant which they had made and take up their weapons of war in our defence.

**alma 56:18**

before:

    And now it came to pass that when the Lamanites saw that Antipus had received a greater strength to his army,
    they were compelled by the orders of Ammoron to not come against the city of Judea, or against us, to battle.

after (review: published lines):

    And now it came to pass that when the Lamanites saw that Antipus had received a greater strength to his army,
    they were compelled by the orders of Ammoron to not come against the city of Judea, or against us, to battle.

**alma 56:37**

before:

    Yea, even to a considerable distance,
    insomuch that when they saw the army of Antipus pursuing them, with their might,
    they did not turn to the right nor to the left,
    but pursued their march in a straight course after us;
    and, as we suppose, it was their intent to slay us
    before Antipus should overtake them,
    and this that they might not be surrounded by our people.

after (review: published lines):

    Yea, even to a considerable distance,
    insomuch that when they saw the army of Antipus pursuing them, with their might,
    they did not turn to the right nor to the left,
    but pursued their march in a straight course after us;
    and, as we suppose, it was their intent to slay us
    before Antipus should overtake them,
    and this that they might not be surrounded by our people.

**alma 56:57**

before:

    And as we had no place for our prisoners, that we could guard them
    to keep them from the armies of the Lamanites,
    therefore we sent them to the land of Zarahemla,
    and a part of those men who were not slain of Antipus, with them;
    and the remainder I took and joined them to my stripling Ammonites,
    and took our march back to the city of Judea.

after (review: published lines):

    And as we had no place for our prisoners, that we could guard them
    to keep them from the armies of the Lamanites,
    therefore we sent them to the land of Zarahemla,
    and a part of those men who were not slain of Antipus, with them;
    and the remainder I took and joined them to my stripling Ammonites,
    and took our march back to the city of Judea.

**alma 57:28**

before:

    And now it came to pass that after we had thus taken care of our wounded men,
    and had buried our dead
    and also the dead of the Lamanites, who were many,
    behold, we did inquire of Gid concerning the prisoners
    whom they had started to go down to the land of Zarahemla with.

after (review: published lines):

    And now it came to pass that after we had thus taken care of our wounded men,
    and had buried our dead
    and also the dead of the Lamanites, who were many, behold, we did inquire of Gid concerning the prisoners
    whom they had started to go down to the land of Zarahemla with.

**alma 58:15**

before:

    And it came to pass that when they saw that we were not strong, according to our numbers,
    and fearing that we should cut them off from their support
    except they should come out to battle against us
    and kill us,
    and also supposing that they could easily destroy us with their numerous hosts,
    therefore they began to make preparations to come out against us to battle.

after (review: published lines):

    And it came to pass that when they saw that we were not strong, according to our numbers,
    and fearing that we should cut them off from their support
    except they should come out to battle against us
    and kill us, and also supposing that they could easily destroy us with their numerous hosts,
    therefore they began to make preparations to come out against us to battle.

**alma 58:16**

before:

    And when we saw that they were making preparations to come out against us,
    behold, I caused that Gid, with a small number of men, should secrete himself in the wilderness,
    and also that Teomner and a small number of men should secrete themselves also in the wilderness.

after (review: published lines):

    And when we saw that they were making preparations to come out against us,
    behold, I caused that Gid, with a small number of men, should secrete himself in the wilderness,
    and also that Teomner and a small number of men should secrete themselves also in the wilderness.

**alma 58:18**

before:

    And it came to pass that the Lamanites did come out with their numerous army against us.
    And when they had come and were about to fall upon us with the sword,
    I caused that my men, those who were with me,
    should retreat into the wilderness.

after (review: published lines):

    And it came to pass that the Lamanites did come out with their numerous army against us.
    And when they had come and were about to fall upon us with the sword,
    I caused that my men, those who were with me,
    should retreat into the wilderness.

**alma 58:29**

before:

    And it came to pass that when the armies of the Lamanites did arrive near the city,
    and saw that we were prepared to meet them,
    they were astonished exceedingly and struck with great fear,
    insomuch that they did flee into the wilderness.

after (review: published lines):

    And it came to pass that when the armies of the Lamanites did arrive near the city,
    and saw that we were prepared to meet them,
    they were astonished exceedingly
    and struck with great fear,
    insomuch that they did flee into the wilderness.

**alma 59:1**

before:

    Now it came to pass in the thirtieth year of the reign of the judges over the people of Nephi, after Moroni had received and had read Helaman's epistle,
    he was exceedingly rejoiced because of the welfare,
    yea, the exceeding success which Helaman had had,
    in obtaining those lands which were lost.

after (review: published lines):

    Now it came to pass in the thirtieth year of the reign of the judges over the people of Nephi, after Moroni had received and had read Helaman's epistle,
    he was exceedingly rejoiced because of the welfare,
    yea, the exceeding success which Helaman had had,
    in obtaining those lands which were lost.

**alma 59:5**

before:

    And it came to pass that while Moroni was thus making preparations to go against the Lamanites to battle,
    behold, the people of Nephihah, who were gathered together from the city of Moroni
    and the city of Lehi
    and the city of Morianton, were attacked by the Lamanites.

after (review: published lines):

    And it came to pass that while Moroni was thus making preparations to go against the Lamanites to battle,
    behold, the people of Nephihah, who were gathered together from the city of Moroni and the city of Lehi and the city of Morianton, were attacked by the Lamanites.

**alma 60:29**

before:

    Behold it is time,
    yea, the time is now at hand, that except ye do bestir yourselves in the defence of your country and your little ones,
    the sword of justice doth hang over you;
    yea, and it shall fall upon you and visit you
    even to your utter destruction.

after (review: published lines):

    Behold it is time,
    yea, the time is now at hand,
    that except ye do bestir yourselves in the defence of your country
    and your little ones,
    the sword of justice doth hang over you;
    yea, and it shall fall upon you and visit you
    even to your utter destruction.

**alma 61:1**

before:

    Behold, now it came to pass that soon after Moroni had sent his epistle unto the chief governor,
    he received an epistle from Pahoran, the chief governor.
    And these are the words which he received:

after (review: published lines):

    Behold, now it came to pass that soon after Moroni had sent his epistle unto the chief governor,
    he received an epistle from Pahoran, the chief governor.
    And these are the words which he received:

**alma 62:14**

before:

    And it came to pass that Moroni and Pahoran,
    leaving a large body of men in the land of Zarahemla,
    took their march
    with a large body of men towards the land of Nephihah,
    being determined to overthrow the Lamanites in that city.

after (review: published lines):

    And it came to pass that Moroni and Pahoran, leaving a large body of men in the land of Zarahemla,
    took their march
    with a large body of men towards the land of Nephihah,
    being determined to overthrow the Lamanites in that city.

**alma 62:35**

before:

    And thus they did encamp for the night.
    For behold, the Nephites and the Lamanites also were weary because of the greatness of the march;
    therefore they did not resolve upon any stratagem in the night-time,
    save it were Teancum;
    for he was exceedingly angry with Ammoron,
    insomuch that he considered that Ammoron, and Amalickiah his brother,
    had been the cause of this great and lasting war between them
    and the Lamanites, which had been the cause of so much war and bloodshed,
    yea, and so much famine.

after (review: published lines):

    And thus they did encamp for the night.
    For behold, the Nephites and the Lamanites also were weary because of the greatness of the march;
    therefore they did not resolve upon any stratagem in the night-time,
    save it were Teancum;
    for he was exceedingly angry with Ammoron,
    insomuch that he considered that Ammoron, and Amalickiah his brother, had been the cause of this great and lasting war between them
    and the Lamanites, which had been the cause of so much war and bloodshed,
    yea, and so much famine.

**alma 62:42**

before:

    And it came to pass that after Moroni had fortified those parts of the land which were most exposed to the Lamanites,
    until they were sufficiently strong,
    he returned to the city of Zarahemla;
    and also Helaman returned to the place of his inheritance;
    and there was once more peace established among the people of Nephi.

after (review: published lines):

    And it came to pass that after Moroni had fortified those parts of the land which were most exposed to the Lamanites,
    until they were sufficiently strong,
    he returned to the city of Zarahemla;
    and also Helaman returned to the place of his inheritance;
    and there was once more peace established among the people of Nephi.

**helaman 1:16**

before:

    Therefore, the king of the Lamanites, whose name was Tubaloth, who was the son of Ammoron, supposing that Coriantumr,
    being a mighty man,
    could stand against the Nephites, with his strength
    and also with his great wisdom,
    insomuch that by sending him forth
    he should gain power over the Nephites--

after (review: published lines):

    Therefore, the king of the Lamanites, whose name was Tubaloth, who was the son of Ammoron, supposing that Coriantumr, being a mighty man,
    could stand against the Nephites, with his strength
    and also with his great wisdom,
    insomuch that by sending him forth
    he should gain power over the Nephites--

**helaman 2:1**

before:

    And it came to pass in the forty and second year of the reign of the judges, after Moronihah had established again peace between the Nephites and the Lamanites,
    behold there was no one to fill the judgment-seat;
    therefore there began to be a contention again among the people concerning who should fill the judgment-seat.

after (review: published lines):

    And it came to pass in the forty and second year of the reign of the judges,
    after Moronihah had established again peace between the Nephites and the Lamanites,
    behold there was no one to fill the judgment-seat;
    therefore there began to be a contention again among the people concerning who should fill the judgment-seat.

**helaman 2:5**

before:

    Therefore he did flatter them, and also Kishkumen, that if they would place him in the judgment-seat
    he would grant unto those who belonged to his band that they should be placed in power and authority among the people;
    therefore Kishkumen sought to destroy Helaman.

after (review: published lines):

    Therefore he did flatter them, and also Kishkumen, that if they would place him in the judgment-seat
    he would grant unto those who belonged to his band that they should be placed in power and authority among the people;
    therefore Kishkumen sought to destroy Helaman.

**helaman 3:13**

before:

    And now there are many records kept of the proceedings of this people,
    by many of this people, which are particular and very large, concerning them.

after (review: published lines):

    And now there are many records kept of the proceedings of this people, by many of this people, which are particular
    and very large, concerning them.

**helaman 3:23**

before:

    And it came to pass in the forty and ninth year of the reign of the judges, there was continual peace established in the land,
    all save it were the secret combinations which Gadianton the robber had established
    in the more settled parts of the land, which at that time were not known unto those who were at the head of government;
    therefore they were not destroyed out of the land.

after (review: published lines):

    And it came to pass in the forty and ninth year of the reign of the judges, there was continual peace established in the land,
    all save it were the secret combinations which Gadianton the robber had established
    in the more settled parts of the land, which at that time were not known unto those who were at the head of government;
    therefore they were not destroyed out of the land.

**helaman 3:25**

before:

    And so great was the prosperity of the church,
    and so many the blessings which were poured out upon the people, that even the high priests and the teachers were themselves astonished beyond measure.

after (review: published lines):

    And so great was the prosperity of the church, and so many the blessings which were poured out upon the people, that even the high priests and the teachers were themselves astonished beyond measure.

**helaman 4:12**

before:

    And it was because of the pride of their hearts,
    because of their exceeding riches,
    yea, it was because of their oppression to the poor,
    withholding their food from the hungry,
    withholding their clothing from the naked,
    and smiting their humble brethren upon the cheek,
    making a mock of that which was sacred,
    denying the spirit of prophecy and of revelation, murdering, plundering, lying, stealing,
    committing adultery, rising up in great contentions,
    and deserting away into the land of Nephi, among the Lamanites--

after (review: published lines):

    And it was because of the pride of their hearts,
    because of their exceeding riches,
    yea, it was because of their oppression to the poor,
    withholding their food from the hungry,
    withholding their clothing from the naked,
    and smiting their humble brethren upon the cheek,
    making a mock of that which was sacred,
    denying the spirit of prophecy and of revelation, murdering, plundering, lying, stealing, committing adultery,
    rising up in great contentions,
    and deserting away into the land of Nephi, among the Lamanites--

**helaman 9:10**

before:

    And it came to pass that on the morrow the people did assemble themselves together to mourn and to fast,
    at the burial of the great chief judge who had been slain.

after (review: published lines):

    And it came to pass that on the morrow the people did assemble themselves together
    to mourn and to fast,
    at the burial of the great chief judge who had been slain.

**helaman 10:7**

before:

    Behold, I give unto you power, that whatsoever ye shall seal on earth shall be sealed in heaven;
    and whatsoever ye shall loose on earth shall be loosed in heaven;
    and thus shall ye have power among this people.

after (review: published lines):

    Behold, I give unto you power, that whatsoever ye shall seal on earth shall be sealed in heaven;
    and whatsoever ye shall loose on earth shall be loosed in heaven;
    and thus shall ye have power among this people.

**helaman 13:3**

before:

    But behold, the voice of the Lord came unto him, that he should return again,
    and prophesy unto the people whatsoever things should come into his heart.

after (review: published lines):

    But behold, the voice of the Lord came unto him, that he should return again,
    and prophesy unto the people whatsoever things should come into his heart.

**helaman 13:26**

before:

    Behold ye are worse
    than they; for as the Lord liveth,
    if a prophet come among you
    and declareth unto you the word of the Lord, which testifieth of your sins and iniquities,
    ye are angry with him,
    and cast him out
    and seek all manner of ways to destroy him;
    yea, you will say that he is a false prophet,
    and that he is a sinner, and of the devil,
    because he testifieth that your deeds are evil.

after (review: published lines):

    Behold ye are worse
    than they; for as the Lord liveth,
    if a prophet come among you
    and declareth unto you the word of the Lord, which testifieth of your sins and iniquities,
    ye are angry with him,
    and cast him out
    and seek all manner of ways to destroy him;
    yea, you will say that he is a false prophet,
    and that he is a sinner, and of the devil,
    because he testifieth that your deeds are evil.

**helaman 14:16**

before:

    Yea, behold, this death bringeth to pass
    the resurrection, and redeemeth all mankind from the first death--that spiritual death;
    for all mankind,
    by the fall of Adam being cut off from the presence of the Lord,
    are considered as dead, both as to things temporal and to things spiritual.

after (review: published lines):

    Yea, behold, this death bringeth to pass the resurrection,
    and redeemeth all mankind from the first death--that spiritual death;
    for all mankind, by the fall of Adam being cut off
    from the presence of the Lord, are considered as dead, both as to things temporal
    and to things spiritual.

**helaman 15:17**

before:

    And now behold, saith the Lord, concerning the people of the Nephites:
    If they will not repent, and observe to do my will,
    I will utterly destroy them,
    saith the Lord, because of their unbelief notwithstanding the many mighty works which I have done among them; and as surely as the Lord liveth
    shall these things be, saith the Lord.

after (review: published lines):

    And now behold, saith the Lord, concerning the people of the Nephites:
    If they will not repent, and observe to do my will,
    I will utterly destroy them,
    saith the Lord,
    because of their unbelief notwithstanding the many mighty works which I have done among them;
    and as surely as the Lord liveth shall these things be, saith the Lord.

**helaman 16:5**

before:

    Telling them of things which must shortly come,
    that they might know and remember
    at the time of their coming
    that they had been made known unto them beforehand,
    to the intent that they might believe;
    therefore as many as believed on the words of Samuel went forth unto him to be baptized,
    for they came repenting and confessing their sins.

after (review: published lines):

    Telling them of things which must shortly come,
    that they might know and remember at the time of their coming that they had been made known unto them beforehand,
    to the intent that they might believe;
    therefore as many as believed on the words of Samuel went forth unto him to be baptized,
    for they came repenting
    and confessing their sins.

**3nephi 2:2**

before:

    Imagining up some vain thing in their hearts, that it was wrought by men and by the power of the devil,
    to lead away and deceive the hearts of the people;
    and thus did Satan get possession of the hearts of the people again,
    insomuch that he did blind their eyes
    and lead them away to believe that the doctrine of Christ was a foolish
    and a vain thing.

after (review: published lines):

    Imagining up some vain thing in their hearts, that it was wrought by men and by the power of the devil,
    to lead away and deceive the hearts of the people;
    and thus did Satan get possession of the hearts of the people again,
    insomuch that he did blind their eyes
    and lead them away to believe that the doctrine of Christ was a foolish
    and a vain thing.

**3nephi 3:15**

before:

    Yea, he said unto them:
    As the Lord liveth,
    except ye repent of all your iniquities,
    and cry unto the Lord,
    ye will in nowise be delivered out of the hands of those Gadianton robbers.

after (review: published lines):

    Yea, he said unto them:
    As the Lord liveth,
    except ye repent of all your iniquities,
    and cry unto the Lord,
    ye will in nowise be delivered out of the hands of those Gadianton robbers.

**3nephi 3:19**

before:

    Now it was the custom among all the Nephites to appoint for their chief captains,
    (save it were in their times of wickedness)
    some one that had the spirit of revelation and also prophecy;
    therefore, this Gidgiddoni was a great prophet among them,
    as also was the chief judge.

after (review: published lines):

    Now it was the custom among all the Nephites to appoint for their chief captains,
    (save it were in their times of wickedness)
    some one that had the spirit of revelation and also prophecy;
    therefore, this Gidgiddoni was a great prophet among them,
    as also was the chief judge.

**3nephi 4:24**

before:

    And now, Gidgiddoni being aware of their design,
    and knowing of their weakness because of the want of food, and the great slaughter which had been made among them,
    therefore he did send out his armies in the night-time,
    and did cut off the way of their retreat,
    and did place his armies in the way of their retreat.

after (review: published lines):

    And now, Gidgiddoni being aware of their design,
    and knowing of their weakness because of the want of food, and the great slaughter which had been made among them,
    therefore he did send out his armies in the night-time,
    and did cut off the way of their retreat,
    and did place his armies in the way of their retreat.

**3nephi 5:1**

before:

    And now behold, there was not a living soul among all the people of the Nephites who did doubt
    in the least the words of all the holy prophets who had spoken; for they knew that it must needs be that they must be fulfilled.

after (review: published lines):

    And now behold, there was not a living soul among all the people of the Nephites who did doubt
    in the least the words of all the holy prophets who had spoken; for they knew that it must needs be that they must be fulfilled.

**3nephi 5:25**

before:

    And as he hath covenanted with all the house of Jacob,
    even so shall the covenant wherewith he hath covenanted with the house of Jacob be fulfilled
    in his own due time, unto the restoring all the house of Jacob unto the knowledge of the covenant that he hath covenanted with them.

after (review: published lines):

    And as he hath covenanted with all the house of Jacob,
    even so shall the covenant wherewith he hath covenanted with the house of Jacob be fulfilled
    in his own due time, unto the restoring all the house of Jacob unto the knowledge of the covenant that he hath covenanted with them.

**3nephi 6:3**

before:

    And they granted unto those robbers who had entered into a covenant to keep the peace of the land, who were desirous to remain Lamanites,
    lands, according to their numbers, that they might have, with their labors, wherewith to subsist upon;
    and thus they did establish peace in all the land.

after (review: published lines):

    And they granted unto those robbers who had entered into a covenant to keep the peace of the land, who were desirous to remain Lamanites,
    lands, according to their numbers, that they might have, with their labors, wherewith to subsist upon;
    and thus they did establish peace in all the land.

**3nephi 6:28**

before:

    And they did enter into a covenant one with another,
    yea, even into that covenant which was given
    by them of old, which covenant was given and administered by the devil,
    to combine against all righteousness.

after (review: published lines):

    And they did enter into a covenant one with another,
    yea, even into that covenant which was given by them of old, which covenant was given and administered by the devil,
    to combine against all righteousness.

**3nephi 7:12**

before:

    Therefore, Jacob seeing that their enemies were more numerous than they, he being the king of the band,
    therefore he commanded his people that they should take their flight into the northernmost part of the land,
    and there build up unto themselves a kingdom,
    until they were joined by dissenters,
    (for he flattered them that there would be many dissenters)
    and they become sufficiently strong to contend with the tribes of the people;
    and they did so.

after (review: published lines):

    Therefore, Jacob seeing that their enemies were more numerous than they, he being the king of the band,
    therefore he commanded his people that they should take their flight into the northernmost part of the land,
    and there build up unto themselves a kingdom,
    until they were joined by dissenters,
    (for he flattered them that there would be many dissenters)
    and they become sufficiently strong to contend with the tribes of the people;
    and they did so.

**3nephi 7:14**

before:

    And it came to pass in the thirty and first year that they were divided into tribes,
    every man according to his family, kindred and friends;
    nevertheless they had come to an agreement that they would not go to war one with another;
    but they were not united as to their laws, and their manner of government,
    for they were established according to the minds of those who were their chiefs and their leaders.
    But they did establish very strict laws that one tribe should not trespass against another,
    insomuch that in some degree they had peace in the land;
    nevertheless, their hearts were turned from the Lord their God,
    and they did stone the prophets
    and did cast them out from among them.

after (review: published lines):

    And it came to pass in the thirty and first year that they were divided into tribes,
    every man according to his family, kindred and friends;
    nevertheless they had come to an agreement that they would not go to war one with another;
    but they were not united as to their laws, and their manner of government,
    for they were established according to the minds of those who were their chiefs and their leaders.
    But they did establish very strict laws that one tribe should not trespass against another,
    insomuch that in some degree they had peace in the land;
    nevertheless, their hearts were turned from the Lord their God,
    and they did stone the prophets
    and did cast them out from among them.

**3nephi 10:18**

before:

    And it came to pass that in the ending of the thirty and fourth year, behold, I will show unto you that the people of Nephi who were spared,
    and also those who had been called Lamanites, who had been spared, did have great favors shown unto them,
    and great blessings poured out upon their heads,
    insomuch that soon after the ascension of Christ into heaven he did truly manifest himself unto them--

after (review: published lines):

    And it came to pass that in the ending of the thirty and fourth year, behold, I will show unto you that the people of Nephi who were spared, and also those who had been called Lamanites, who had been spared, did have great favors shown unto them,
    and great blessings poured out upon their heads,
    insomuch that soon after the ascension of Christ into heaven he did truly manifest himself unto them--

**3nephi 16:7**

before:

    Behold, because of their belief in me,
    saith the Father, and because of the unbelief of you,
    O house of Israel, in the latter day shall the truth come unto the Gentiles,
    that the fulness of these things shall be made known unto them.

after (review: published lines):

    Behold, because of their belief in me,
    saith the Father, and because of the unbelief of you, O house of Israel, in the latter day shall the truth come unto the Gentiles, that the fulness of these things shall be made known unto them.

**3nephi 17:7**

before:

    Have ye any that are sick among you?
    Bring them hither.
    Have ye any that are lame, or blind, or halt, or maimed, or leprous,
    or that are withered, or that are deaf,
    or that are afflicted in any manner?
    Bring them hither
    and I will heal them,
    for I have compassion upon you;
    my bowels are filled with mercy.

after (review: published lines):

    Have ye any that are sick among you?
    Bring them hither.
    Have ye any that are lame, or blind, or halt, or maimed, or leprous,
    or that are withered, or that are deaf,
    or that are afflicted in any manner?
    Bring them hither
    and I will heal them,
    for I have compassion upon you;
    my bowels are filled with mercy.

**3nephi 17:9**

before:

    And it came to pass that when he had thus spoken,
    all the multitude, with one accord, did go forth with their sick
    and their afflicted, and their lame,
    and with their blind, and with their dumb,
    and with all them that were afflicted in any manner;
    and he did heal them every one
    as they were brought forth unto him.

after (review: published lines):

    And it came to pass that when he had thus spoken,
    all the multitude, with one accord, did go forth with their sick
    and their afflicted,
    and their lame,
    and with their blind, and with their dumb,
    and with all them that were afflicted in any manner;
    and he did heal them every one
    as they were brought forth unto him.

**3nephi 23:6**

before:

    And now it came to pass that when Jesus had said these words he said unto them again,
    after he had expounded all the scriptures unto them which they had received,
    he said unto them:
    Behold, other scriptures I would that ye should write, that ye have not.

after (review: published lines):

    And now it came to pass that when Jesus had said these words he said unto them again,
    after he had expounded all the scriptures unto them which they had received,
    he said unto them:
    Behold, other scriptures I would that ye should write, that ye have not.

**3nephi 23:14**

before:

    And now it came to pass that when Jesus had expounded all the scriptures in one, which they had written,
    he commanded them that they should teach the things which he had expounded unto them.

after (review: published lines):

    And now it came to pass that when Jesus had expounded all the scriptures in one, which they had written,
    he commanded them that they should teach the things which he had expounded unto them.

**3nephi 27:1**

before:

    And it came to pass that as the disciples of Jesus were journeying
    and were preaching the things which they had both heard and seen,
    and were baptizing in the name of Jesus,
    it came to pass that the disciples were gathered together
    and were united in mighty prayer and fasting.

after (review: published lines):

    And it came to pass that as the disciples of Jesus were journeying
    and were preaching the things which they had both heard and seen,
    and were baptizing in the name of Jesus,
    it came to pass that the disciples were gathered together
    and were united in mighty prayer and fasting.

**3nephi 28:6**

before:

    And he said unto them:
    Behold, I know your thoughts,
    and ye have desired the thing which John, my beloved, who was with me in my ministry,
    before that I was lifted up by the Jews,
    desired of me.

after (review: published lines):

    And he said unto them:
    Behold, I know your thoughts,
    and ye have desired the thing which John, my beloved,
    who was with me in my ministry,
    before that I was lifted up by the Jews,
    desired of me.

**mormon 1:8**

before:

    And it came to pass in this year
    there began to be a war between the Nephites, who consisted of the Nephites and the Jacobites and the Josephites and the Zoramites;
    and this war was between the Nephites, and the Lamanites and the Lemuelites and the Ishmaelites.

after (review: published lines):

    And it came to pass in this year
    there began to be a war between the Nephites, who consisted of the Nephites and the Jacobites and the Josephites and the Zoramites;
    and this war was between the Nephites, and the Lamanites and the Lemuelites and the Ishmaelites.

**mormon 2:8**

before:

    But behold, the land was filled with robbers and with Lamanites;
    and notwithstanding the great destruction which hung over my people, they did not repent of their evil doings;
    therefore there was blood
    and carnage spread throughout all the face of the land, both on the part of the Nephites
    and also on the part of the Lamanites;
    and it was one complete revolution throughout all the face of the land.

after (review: published lines):

    But behold, the land was filled with robbers and with Lamanites;
    and notwithstanding the great destruction which hung over my people, they did not repent of their evil doings;
    therefore there was blood and carnage spread throughout all the face of the land, both on the part of the Nephites
    and also on the part of the Lamanites;
    and it was one complete revolution throughout all the face of the land.

**mormon 3:16**

before:

    And it came to pass that I utterly refused to go up against mine enemies;
    and I did even as the Lord had commanded me;
    and I did stand as an idle witness to manifest unto the world the things which I saw
    and heard, according to the manifestations of the Spirit which had testified of things to come.

after (review: published lines):

    And it came to pass that I utterly refused to go up against mine enemies;
    and I did even as the Lord had commanded me;
    and I did stand as an idle witness to manifest unto the world the things which I saw
    and heard, according to the manifestations of the Spirit which had testified of things to come.

**mormon 3:21**

before:

    And also that ye may believe the gospel of Jesus Christ, which ye shall have among you;
    and also that the Jews, the covenant people of the Lord,
    shall have other witness besides him whom they saw
    and heard, that Jesus, whom they slew, was the very Christ
    and the very God.

after (review: published lines):

    And also that ye may believe the gospel of Jesus Christ, which ye shall have among you;
    and also that the Jews, the covenant people of the Lord,
    shall have other witness besides him whom they saw and heard, that Jesus, whom they slew, was the very Christ
    and the very God.

**mormon 5:10**

before:

    And now behold, this I speak unto their seed, and also to the Gentiles who have care for the house of Israel, that realize
    and know from whence their blessings come.

after (review: published lines):

    And now behold, this I speak unto their seed, and also to the Gentiles who have care for the house of Israel, that realize
    and know from whence their blessings come.

**mormon 5:14**

before:

    And behold, they shall go unto the unbelieving of the Jews;
    and for this intent shall they go--that they may be persuaded that Jesus is the Christ,
    the Son of the living God;
    that the Father may bring about, through his most Beloved, his great and eternal purpose,
    in restoring the Jews, or all the house of Israel, to the land of their inheritance, which the Lord their God
    hath given them, unto the fulfilling of his covenant;

after (review: published lines):

    And behold, they shall go unto the unbelieving of the Jews;
    and for this intent shall they go--that they may be persuaded that Jesus is the Christ, the Son of the living God;
    that the Father may bring about, through his most Beloved, his great and eternal purpose,
    in restoring the Jews, or all the house of Israel,
    to the land of their inheritance, which the Lord their God hath given them, unto the fulfilling of his covenant;

**mormon 5:20**

before:

    But behold, it shall come to pass that they shall be driven and scattered by the Gentiles;
    and after they have been driven and scattered by the Gentiles,
    behold, then will the Lord remember the covenant which he made unto Abraham and unto all the house of Israel.

after (review: published lines):

    But behold, it shall come to pass that they shall be driven and scattered by the Gentiles;
    and after they have been driven and scattered by the Gentiles,
    behold, then will the Lord remember the covenant which he made unto Abraham and unto all the house of Israel.

**mormon 6:5**

before:

    And when three hundred and eighty and four years had passed away,
    we had gathered in all the remainder of our people unto the land of Cumorah.

after (review: published lines):

    And when three hundred and eighty and four years had passed away,
    we had gathered in all the remainder of our people unto the land of Cumorah.

**mormon 7:7**

before:

    And he hath brought to pass
    the redemption of the world,
    whereby he that is found guiltless before him at the judgment day hath it given unto him to dwell in the presence of God in his kingdom,
    to sing ceaseless praises with the choirs above, unto the Father, and unto the Son,
    and unto the Holy Ghost, which are one God,
    in a state of happiness which hath no end.

after (review: published lines):

    And he hath brought to pass the redemption of the world,
    whereby he that is found guiltless before him at the judgment day hath it given unto him to dwell in the presence of God in his kingdom,
    to sing ceaseless praises with the choirs above, unto the Father, and unto the Son, and unto the Holy Ghost,
    which are one God, in a state of happiness which hath no end.

**mormon 8:31**

before:

    Yea, it shall come
    in a day when there shall be great pollutions upon the face of the earth;
    there shall be murders, and robbing, and lying, and deceivings, and whoredoms,
    and all manner of abominations; when there shall be many who will say, Do this,
    or do that,
    and it mattereth not,
    for the Lord will uphold such at the last day.
    But wo unto such,
    for they are in the gall of bitterness
    and in the bonds of iniquity.

after (review: published lines):

    Yea, it shall come in a day when there shall be great pollutions upon the face of the earth;
    there shall be murders, and robbing, and lying, and deceivings, and whoredoms,
    and all manner of abominations; when there shall be many who will say, Do this, or do that,
    and it mattereth not,
    for the Lord will uphold such at the last day.
    But wo unto such,
    for they are in the gall of bitterness
    and in the bonds of iniquity.

**mormon 8:37**

before:

    For behold, ye do love money, and your substance, and your fine apparel, and the adorning of your churches, more than ye love the poor
    and the needy, the sick and the afflicted.

after (review: published lines):

    For behold, ye do love money, and your substance,
    and your fine apparel,
    and the adorning of your churches, more than ye love the poor and the needy, the sick and the afflicted.

**mormon 9:4**

before:

    Behold, I say unto you that ye would be more miserable to dwell with a holy and just God,
    under a consciousness of your filthiness before him, than ye would to dwell with the damned souls in hell.

after (review: published lines):

    Behold, I say unto you that ye would be more miserable to dwell with a holy and just God,
    under a consciousness of your filthiness before him, than ye would to dwell with the damned souls in hell.

**mormon 9:5**

before:

    For behold, when ye shall be brought to see your nakedness before God,
    and also the glory of God,
    and the holiness of Jesus Christ,
    it will kindle a flame of unquenchable fire upon you.

after (review: published lines):

    For behold, when ye shall be brought to see your nakedness before God,
    and also the glory of God,
    and the holiness of Jesus Christ,
    it will kindle a flame of unquenchable fire upon you.

**mormon 9:21**

before:

    Behold, I say unto you that whoso believeth in Christ, doubting nothing,
    whatsoever he shall ask the Father in the name of Christ it shall be granted him;
    and this promise is unto all, even unto the ends of the earth.

after (review: published lines):

    Behold, I say unto you that whoso believeth in Christ, doubting nothing,
    whatsoever he shall ask the Father in the name of Christ it shall be granted him;
    and this promise is unto all, even unto the ends of the earth.

**ether 3:1**

before:

    And it came to pass that the brother of Jared,
    (now the number of the vessels which had been prepared was eight)
    went forth unto the mount, which they called the mount Shelem, because of its exceeding height,
    and did molten out of a rock sixteen small stones;
    and they were white and clear, even as transparent glass;
    and he did carry them in his hands upon the top of the mount,
    and cried again unto the Lord, saying:

after (review: published lines):

    And it came to pass that the brother of Jared, (now the number of the vessels which had been prepared was eight)
    went forth unto the mount, which they called the mount Shelem, because of its exceeding height,
    and did molten out of a rock sixteen small stones;
    and they were white and clear, even as transparent glass;
    and he did carry them in his hands upon the top of the mount,
    and cried again unto the Lord, saying:

**ether 3:25**

before:

    And when the Lord had said these words,
    he showed unto the brother of Jared all the inhabitants of the earth which had been,
    and also all that would be;
    and he withheld them not from his sight,
    even unto the ends of the earth.

after (review: published lines):

    And when the Lord had said these words,
    he showed unto the brother of Jared all the inhabitants of the earth which had been,
    and also all that would be;
    and he withheld them not from his sight,
    even unto the ends of the earth.

**ether 4:7**

before:

    And in that day that they shall exercise faith in me,
    saith the Lord,
    even as the brother of Jared did, that they may become sanctified in me,
    then will I manifest unto them the things which the brother of Jared saw, even to the unfolding unto them all my revelations,
    saith Jesus Christ, the Son of God, the Father of the heavens and of the earth, and all things that in them are.

after (review: published lines):

    And in that day that they shall exercise faith in me, saith the Lord,
    even as the brother of Jared did, that they may become sanctified in me, then will I manifest unto them the things which the brother of Jared saw, even to the unfolding unto them
    all my revelations,
    saith Jesus Christ, the Son of God,
    the Father of the heavens and of the earth,
    and all things that in them are.

**ether 8:14**

before:

    And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens,
    and also by the earth, and by their heads,
    that whoso should vary from the assistance which Akish desired should lose his head;
    and whoso should divulge whatsoever thing Akish made known unto them,
    the same should lose his life.

after (review: published lines):

    And it came to pass that they all sware unto him, by the God of heaven, and also by the heavens,
    and also by the earth, and by their heads,
    that whoso should vary from the assistance which Akish desired should lose his head;
    and whoso should divulge whatsoever thing Akish made known unto them,
    the same should lose his life.

**ether 8:15**

before:

    And it came to pass that thus they did agree with Akish.
    And Akish did administer unto them the oaths which were given
    by them of old who also sought power, which had been handed down even from Cain, who was a murderer from the beginning.

after (review: published lines):

    And it came to pass that thus they did agree with Akish.
    And Akish did administer unto them the oaths which were given by them of old who also sought power, which had been handed down even from Cain, who was a murderer from the beginning.

**ether 10:10**

before:

    And after that he had established himself king
    he did ease the burden of the people, by which he did gain favor in the eyes of the people,
    and they did anoint him to be their king.

after (review: published lines):

    And after that he had established himself king
    he did ease the burden of the people, by which he did gain favor in the eyes of the people,
    and they did anoint him to be their king.

**ether 10:12**

before:

    And it came to pass that Morianton built up many cities,
    and the people became exceedingly rich under his reign, both in buildings, and in gold and silver,
    and in raising grain, and in flocks, and herds, and such things which had been restored unto them.

after (review: published lines):

    And it came to pass that Morianton built up many cities,
    and the people became exceedingly rich under his reign, both in buildings, and in gold and silver,
    and in raising grain, and in flocks, and herds, and such things which had been restored unto them.

**ether 13:2**

before:

    For behold, they rejected all the words of Ether;
    for he truly told them of all things, from the beginning of man; and that after the waters had receded
    from off the face of this land
    it became a choice land above all other lands,
    a chosen land of the Lord;
    wherefore the Lord would have that all men should serve him who dwell upon the face thereof;

after (review: published lines):

    For behold, they rejected all the words of Ether;
    for he truly told them of all things, from the beginning of man; and that after the waters had receded
    from off the face of this land
    it became a choice land above all other lands,
    a chosen land of the Lord;
    wherefore the Lord would have that all men should serve him who dwell upon the face thereof;

**ether 13:16**

before:

    And now Coriantumr,
    having studied, himself, in all the arts of war and all the cunning of the world,
    wherefore he gave battle unto them who sought to destroy him.

after (review: published lines):

    And now Coriantumr,
    having studied, himself, in all the arts of war
    and all the cunning of the world,
    wherefore he gave battle unto them who sought to destroy him.

**ether 13:18**

before:

    Wherefore, it came to pass that in the first year that Ether dwelt in the cavity of a rock,
    there were many people who were slain
    by the sword of those secret combinations, fighting against Coriantumr
    that they might obtain the kingdom.

after (review: published lines):

    Wherefore, it came to pass that in the first year that Ether dwelt in the cavity of a rock,
    there were many people who were slain by the sword of those secret combinations, fighting against Coriantumr
    that they might obtain the kingdom.

**ether 15:5**

before:

    And it came to pass that when Shiz had received his epistle
    he wrote an epistle unto Coriantumr, that if he would give himself up, that he might slay him with his own sword,
    that he would spare the lives of the people.

after (review: published lines):

    And it came to pass that when Shiz had received his epistle
    he wrote an epistle unto Coriantumr, that if he would give himself up, that he might slay him with his own sword,
    that he would spare the lives of the people.

**moroni 5:2**

before:

    O God, the Eternal Father, we ask thee, in the name of thy Son, Jesus Christ, to bless
    and sanctify this wine to the souls of all those who drink of it,
    that they may do it in remembrance of the blood of thy Son, which was shed for them;
    that they may witness unto thee, O God, the Eternal Father, that they do always remember him,
    that they may have his Spirit to be with them.
    Amen.

after (review: published lines):

    O God, the Eternal Father,
    we ask thee, in the name of thy Son, Jesus Christ, to bless
    and sanctify this wine to the souls of all those who drink of it,
    that they may do it in remembrance of the blood of thy Son, which was shed for them;
    that they may witness unto thee, O God,
    the Eternal Father, that they do always remember him,
    that they may have his Spirit to be with them.
    Amen.

**moroni 7:2**

before:

    And now I, Mormon, speak unto you, my beloved brethren;
    and it is by the grace of God
    the Father, and our Lord Jesus Christ,
    and his holy will, because of the gift of his calling unto me, that I am permitted to speak unto you at this time.

after (review: published lines):

    And now I, Mormon, speak unto you, my beloved brethren;
    and it is by the grace of God
    the Father, and our Lord Jesus Christ,
    and his holy will, because of the gift of his calling unto me, that I am permitted to speak unto you at this time.

**moroni 7:22**

before:

    For behold, God knowing all things,
    being from everlasting to everlasting, behold, he sent angels to minister unto the children of men,
    to make manifest concerning the coming of Christ;
    and in Christ there should come every good thing.

after (review: published lines):

    For behold, God knowing all things,
    being from everlasting to everlasting,
    behold, he sent angels to minister unto the children of men,
    to make manifest concerning the coming of Christ;
    and in Christ there should come every good thing.

**moroni 8:14**

before:

    Behold I say unto you, that he that supposeth that little children need baptism
    is in the gall of bitterness and in the bonds of iniquity;
    for he hath neither faith, hope, nor charity;
    wherefore, should he be cut off while in the thought,
    he must go down to hell.

after (review: published lines):

    Behold I say unto you, that he that supposeth that little children need baptism
    is in the gall of bitterness and in the bonds of iniquity;
    for he hath neither faith, hope, nor charity;
    wherefore, should he be cut off while in the thought,
    he must go down to hell.

**moroni 8:29**

before:

    And after rejecting so great a knowledge, my son,
    they must perish soon, unto the fulfilling of the prophecies which were spoken by the prophets, as well as the words of our Savior himself.

after (review: published lines):

    And after rejecting so great a knowledge, my son,
    they must perish soon, unto the fulfilling of the prophecies which were spoken by the prophets, as well as the words of our Savior himself.

**moroni 10:3**

before:

    Behold, I would exhort you that when ye shall read these things,
    if it be wisdom in God that ye should read them,
    that ye would remember how merciful the Lord hath been unto the children of men, from the creation of Adam
    even down until the time that ye shall receive these things,
    and ponder it in your hearts.

after (review: published lines):

    Behold, I would exhort you that when ye shall read these things,
    if it be wisdom in God that ye should read them,
    that ye would remember how merciful the Lord hath been unto the children of men, from the creation of Adam
    even down until the time that ye shall receive these things,
    and ponder it in your hearts.

**moroni 10:24**

before:

    And now I speak unto all the ends of the earth--that if the day cometh that the power and gifts of God shall be done away among you,
    it shall be because of unbelief.

after (review: published lines):

    And now I speak unto all the ends of the earth--that if the day cometh that the power and gifts of God shall be done away among you,
    it shall be because of unbelief.

### Out of review: 1

**helaman 15:3**

before (review: published lines):

    Yea, wo unto this people who are called the people of Nephi
    except they shall repent,
    when they shall see all these signs and wonders which shall be showed unto them;
    for behold, they have been a chosen people of the Lord;
    yea, the people of Nephi hath he loved,
    and also hath he chastened them;
    yea, in the days of their iniquities hath he chastened them
    because he loveth them.

after:

    Yea, wo unto this people who are called the people of Nephi
    except they shall repent,
    when they shall see all these signs and wonders which shall be showed unto them;
    for behold, they have been a chosen people of the Lord;
    yea, the people of Nephi hath he loved,
    and also hath he chastened them;
    yea, in the days of their iniquities hath he chastened them
    because he loveth them.

### Engine lines changed, no review either side: 15

**1nephi 16:17**

before:

    And after we had traveled for the space of many days,
    we did pitch our tents for the space of a time, that we might again rest ourselves and obtain food for our families.

after:

    And after we had traveled for the space of many days,
    we did pitch our tents for the space of a time,
    that we might again rest ourselves and obtain food for our families.

**2nephi 1:21**

before:

    And now that my soul might have joy in you,
    and that my heart might leave this world with gladness because of you,
    that I might not be brought down with grief and sorrow to the grave,
    arise from the dust, my sons, and be men,
    and be determined in one mind
    and in one heart, united in all things,
    that ye may not come down into captivity;

after:

    And now that my soul might have joy in you,
    and that my heart might leave this world with gladness because of you,
    that I might not be brought down with grief and sorrow to the grave,
    arise from the dust, my sons, and be men,
    and be determined in one mind
    and in one heart, united in all things, that ye may not come down into captivity;

**2nephi 8:16**

before:

    And I have put my words in thy mouth,
    and have covered thee in the shadow of mine hand,
    that I may plant the heavens
    and lay the foundations of the earth,
    and say unto Zion:
    Behold, thou art my people.

after:

    And I have put my words in thy mouth,
    and have covered thee in the shadow of mine hand, that I may plant the heavens
    and lay the foundations of the earth,
    and say unto Zion:
    Behold, thou art my people.

**2nephi 25:8**

before:

    Wherefore, they are of worth unto the children of men,
    and he that supposeth that they are not,
    unto them will I speak particularly,
    and confine the words unto mine own people;
    for I know that they shall be of great worth unto them in the last days;
    for in that day shall they understand them;
    wherefore, for their good have I written them.

after:

    Wherefore, they are of worth unto the children of men,
    and he that supposeth that they are not,
    unto them will I speak particularly,
    and confine the words unto mine own people; for I know that they shall be of great worth unto them in the last days;
    for in that day shall they understand them;
    wherefore, for their good have I written them.

**2nephi 26:20**

before:

    And the Gentiles are lifted up in the pride of their eyes,
    and have stumbled, because of the greatness of their stumbling block,
    that they have built up many churches;
    nevertheless, they put down the power and miracles of God,
    and preach up unto themselves their own wisdom and their own learning,
    that they may get gain
    and grind upon the face of the poor.

after:

    And the Gentiles are lifted up in the pride of their eyes,
    and have stumbled, because of the greatness of their stumbling block,
    that they have built up many churches;
    nevertheless, they put down the power and miracles of God,
    and preach up unto themselves their own wisdom
    and their own learning, that they may get gain
    and grind upon the face of the poor.

**alma 1:27**

before:

    And they did impart of their substance, every man according to that which he had, to the poor,
    and the needy, and the sick, and the afflicted;
    and they did not wear costly apparel,
    yet they were neat and comely.

after:

    And they did impart of their substance, every man according to that which he had, to the poor, and the needy, and the sick,
    and the afflicted;
    and they did not wear costly apparel,
    yet they were neat and comely.

**alma 13:13**

before:

    And now, my brethren, I would that ye should humble yourselves before God,
    and bring forth fruit meet for repentance,
    that ye may also enter into that rest.

after:

    And now, my brethren, I would that ye should humble yourselves before God,
    and bring forth fruit meet for repentance, that ye may also enter into that rest.

**alma 14:8**

before:

    And they brought their wives and children together,
    and whosoever believed
    or had been taught to believe in the word of God
    they caused that they should be cast into the fire;
    and they also brought forth their records which contained the holy scriptures,
    and cast them into the fire also,
    that they might be burned and destroyed by fire.

after:

    And they brought their wives and children together,
    and whosoever believed
    or had been taught to believe in the word of God
    they caused that they should be cast into the fire;
    and they also brought forth their records which contained the holy scriptures,
    and cast them into the fire also, that they might be burned and destroyed by fire.

**alma 18:36**

before:

    Now when Ammon had said these words,
    he began at the creation of the world,
    and also the creation of Adam,
    and told him all the things concerning the fall of man, and rehearsed and laid before him the records
    and the holy scriptures of the people, which had been spoken by the prophets,
    even down to the time that their father, Lehi, left Jerusalem.

after:

    Now when Ammon had said these words,
    he began at the creation of the world,
    and also the creation of Adam,
    and told him all the things concerning the fall of man,
    and rehearsed and laid before him the records
    and the holy scriptures of the people, which had been spoken by the prophets,
    even down to the time that their father, Lehi, left Jerusalem.

**alma 43:29**

before:

    And now, as Moroni knew the intention of the Lamanites, that it was their intention to destroy their brethren,
    or to subject them
    and bring them into bondage
    that they might establish a kingdom unto themselves over all the land;

after:

    And now, as Moroni knew the intention of the Lamanites, that it was their intention to destroy their brethren,
    or to subject them
    and bring them into bondage that they might establish a kingdom unto themselves over all the land;

**alma 52:17**

before:

    And it came to pass that Teancum made preparations to make an attack upon the city of Mulek,
    and march forth with his army against the Lamanites;
    but he saw that it was impossible that he could overpower them
    while they were in their fortifications;
    therefore he abandoned his designs
    and returned again to the city Bountiful, to wait for the coming of Moroni,
    that he might receive strength to his army.

after:

    And it came to pass that Teancum made preparations to make an attack upon the city of Mulek,
    and march forth with his army against the Lamanites;
    but he saw that it was impossible that he could overpower them
    while they were in their fortifications;
    therefore he abandoned his designs
    and returned again to the city Bountiful,
    to wait for the coming of Moroni, that he might receive strength to his army.

**alma 58:24**

before:

    And when the Lamanites saw that they were marching towards the land of Zarahemla,
    they were exceedingly afraid, lest there was a plan laid to lead them on to destruction;
    therefore they began to retreat into the wilderness again,
    yea, even back by the same way which they had come.

after:

    And when the Lamanites saw that they were marching towards the land of Zarahemla,
    they were exceedingly afraid,
    lest there was a plan laid to lead them on to destruction;
    therefore they began to retreat into the wilderness again,
    yea, even back by the same way which they had come.

**helaman 7:5**

before:

    Condemning the righteous because of their righteousness;
    letting the guilty and the wicked go unpunished because of their money;
    and moreover to be held in office at the head of government, to rule
    and do according to their wills,
    that they might get gain and glory of the world,
    and, moreover, that they might the more easily commit adultery, and steal, and kill,
    and do according to their own wills--

after:

    Condemning the righteous because of their righteousness;
    letting the guilty and the wicked go unpunished because of their money;
    and moreover to be held in office at the head of government, to rule
    and do according to their wills, that they might get gain and glory of the world,
    and, moreover, that they might the more easily commit adultery, and steal, and kill,
    and do according to their own wills--

**3nephi 18:8**

before:

    And it came to pass that when he said these words,
    he commanded his disciples that they should take of the wine of the cup
    and drink of it, and that they should also give unto the multitude
    that they might drink of it.

after:

    And it came to pass that when he said these words,
    he commanded his disciples that they should take of the wine of the cup
    and drink of it,
    and that they should also give unto the multitude that they might drink of it.

**moroni 7:27**

before:

    Wherefore, my beloved brethren, have miracles ceased
    because Christ hath ascended into heaven,
    and hath sat down on the right hand of God,
    to claim of the Father his rights of mercy which he hath upon the children of men?

after:

    Wherefore, my beloved brethren, have miracles ceased because Christ hath ascended into heaven,
    and hath sat down on the right hand of God,
    to claim of the Father his rights of mercy which he hath upon the children of men?

### In review before and after, only the engine's unpublished layout differs: 73

1nephi 3:20, 1nephi 10:14, 1nephi 13:28, 1nephi 13:38, 1nephi 13:39, 1nephi 14:3, 1nephi 14:7, 1nephi 18:6, 1nephi 19:3, 2nephi 1:14, 2nephi 1:28, 2nephi 27:2, 2nephi 29:11, 2nephi 31:16, omni 1:25, words-of-mormon 1:16, mosiah 2:5, mosiah 6:1, mosiah 7:1, mosiah 9:14, mosiah 13:13, mosiah 19:22, mosiah 21:32, mosiah 25:10, alma 1:1, alma 3:6, alma 4:15, alma 4:19, alma 5:21, alma 6:8, alma 9:23, alma 12:23, alma 13:3, alma 13:26, alma 15:16, alma 17:9, alma 18:37, alma 22:27, alma 23:6, alma 27:1, alma 30:28, alma 36:17, alma 43:10, alma 44:5, alma 45:10, alma 45:13, alma 58:17, alma 59:9, alma 60:1, helaman 10:12, helaman 16:15, 3nephi 3:3, 3nephi 5:14, 3nephi 7:22, 3nephi 10:14, 3nephi 16:4, 3nephi 16:9, 3nephi 19:4, 3nephi 30:2, mormon 3:4, mormon 3:14, mormon 3:17, mormon 9:13, ether 4:15, ether 6:4, ether 8:16, ether 12:20, ether 12:21, ether 13:20, ether 14:1, ether 14:24, moroni 6:4, moroni 8:3
