# SA_DEFAULT batch: two blind lenses, per-switch revert rates (2026-12-04)

Batch: the shipped set + SA_DEFAULT (over, sent), G3, G4, G6, G7 (narrow), CONJ_CLAUSE, W79 appos, TITLE_NAME, PART_CONJ, WO_CLAUSE; six w91 holds at their published lines. Sample: 128 items, seed 1204, stratified by the switch whose removal changes the verse (leave-one-out) and by band, plus 8 unchanged controls and 17 calibration anchors (ANCHORS_SPLIT verses, 1 Ne 2:16, Mosiah 26:37, 1 Ne 1:6, Mosiah 18:9, both bands). Lenses: over-merge (106 keep / 15 revert / 7 review) and atomicity (90 / 29 / 9), blind to the key.

| stratum | items | over-merge reverts | atomicity reverts | either (rate) | review only |
|---|---|---|---|---|---|
| SEAM_CONJ_CLAUSE | 26 | 4 | 14 | 15 (58%) | 1 |
| SEAM_SA_DEFAULT | 22 | 0 | 5 | 5 (23%) | 0 |
| anchor (Stan's lines / calibration) | 17 | 0 | 0 | 0 (0%) | 4 |
| SEAM_G6 | 15 | 3 | 2 | 3 (20%) | 2 |
| SEAM_G4 | 14 | 4 | 3 | 5 (36%) | 3 |
| SEAM_G3 | 12 | 3 | 2 | 3 (25%) | 1 |
| control | 8 | 0 | 0 | 0 (0%) | 2 |
| SEAM_G7 | 8 | 0 | 1 | 1 (12%) | 0 |
| SEAM_PART_CONJ | 5 | 1 | 2 | 2 (40%) | 0 |
| SEAM_WO_CLAUSE | 1 | 0 | 0 | 0 (0%) | 0 |

SEAM_CONJ_CLAUSE: V004 oral alma 11:44 (OM+AT); V008 oral 2 nephi 29:4 (AT); V012 silent alma 30:29 (AT); V028 oral alma 11:39 (AT); V035 oral alma 44:19 (AT); V037 oral alma 44:8 (AT); V041 oral 2 nephi 15:20 (AT); V055 oral helaman 13:2 (AT); V058 oral 1 nephi 20:5 (OM); V063 oral 3 nephi 25:6 (OM+AT); V066 oral alma 19:5 (AT); V074 oral 2 nephi 24:3 (AT); V106 oral jacob 2:7 (AT); V109 oral 3 nephi 18:32 (OM+AT); V117 oral jacob 4:13 (AT)
SEAM_SA_DEFAULT: V026 silent alma 52:36 (AT); V087 oral helaman 9:38 (AT); V093 silent alma 5:7 (AT); V097 silent mosiah 9:10 (AT); V108 silent mosiah 27:33 (AT)
SEAM_G6: V001 silent helaman 4:16 (OM+AT); V088 silent ether 3:4 (OM); V099 oral 2 nephi 2:11 (OM+AT)
SEAM_G4: V007 oral 3 nephi 7:22 (AT); V060 oral 2 nephi 10:20 (OM+AT); V081 oral 1 nephi 18:22 (OM); V098 oral mormon 1:6 (OM); V128 oral 1 nephi 13:40 (OM+AT)
SEAM_G3: V003 oral alma 29:4 (OM+AT); V039 oral enos 1:13 (OM); V119 oral alma 3:26 (OM+AT)
SEAM_G7: V076 oral alma 53:8 (AT)
SEAM_PART_CONJ: V059 oral mosiah 28:4 (AT); V079 oral helaman 4:12 (OM+AT)

## The G4 reverts, verbatim (atu-method asked: read against l.26)

### V007 oral 3 nephi 7:22
before: And as many as had devils cast out from them, and were healed of their sicknesses and their infirmities, / did truly manifest unto the people that they had been wrought upon by the Spirit of God, and had been healed; / and they did show forth signs / also and did do some miracles among the people.
after:  And as many as had devils cast out from them, and were healed of their sicknesses and their infirmities, did truly manifest / unto the people that they had been wrought upon by the Spirit of God, / and had been healed; / and they did show forth signs / also and did do some miracles among the people.
over-merge keep: No over-merge. Flag: line ends "did truly manifest", cutting verb from its complement; next line opens on that complement.
atomicity revert: Line ends on 'manifest', cutting the verb from its complement 'unto the people that...'.

### V060 oral 2 nephi 10:20
before: And now, my beloved brethren, / seeing that our merciful God has given us so great knowledge concerning these things, / let us remember him, / and lay aside our sins, / and not hang down our heads, / for we are not cast off; / nevertheless, we have been driven out of the land of our inheritance; / but we have been led to a better land, / for the Lord has made the sea our path, / and we are upon an isle of the sea.
after:  And now, my beloved brethren, / seeing that our merciful God has given us so great knowledge concerning these things, let us remember him, / and lay aside our sins, / and not hang down our heads, / for we are not cast off; / nevertheless, we have been driven out of the land of our inheritance; / but we have been led to a better land, / for the Lord has made the sea our path, / and we are upon an isle of the sea.
over-merge revert: Joins the reason frame "seeing that God has given us knowledge" (own finite clause) with "let us remember him"; two new ideas, oral.
atomicity revert: Participle frame clause joined to main clause; oral line carries two units.

### V081 oral 1 nephi 18:22
before: And it came to pass that I, Nephi, / did guide the ship, / that we sailed again towards the promised land.
after:  And it came to pass that I, Nephi, did guide the ship, that we sailed again towards the promised land.
over-merge revert: Result clause "that we sailed again" (finite, not purpose) joined; two events. Subject/verb join is right; keep the result clause apart.
atomicity review: Repairs subject 'I, Nephi,' alone but joins the result clause seam; oral line two units.

### V098 oral mormon 1:6
before: And it came to pass that I, / being eleven years old, / was carried by my father into the land southward, / even to the land of Zarahemla.
after:  And it came to pass that I, / being eleven years old, was carried by my father into the land southward, / even to the land of Zarahemla.
over-merge revert: Joins the age aside to the main predicate; better kept with "I". Flag: "And it came to pass that I," still alone.
atomicity review: Both keep 'that I,' alone (m105); after merges the aside into the predicate.

### V128 oral 1 nephi 13:40
before: And the angel spake unto me, saying: / These last records, which thou hast seen among the Gentiles, / shall establish the truth of the first, which are of the twelve apostles of the Lamb, / and shall make known the plain and precious things which have been taken away from them; / and shall make known to all kindreds, tongues, and people, that the Lamb of God is the Son of the Eternal Father, / and the Savior of the world; / and that all men must come unto him, / or they cannot be saved.
after:  And the angel spake unto me, saying: / These last records, which thou hast seen among the Gentiles, shall establish the truth of the first, which are of the twelve apostles of the Lamb, / and shall make known the plain and precious things which have been taken away from them; / and shall make known to all kindreds, tongues, and people, that the Lamb of God is the Son of the Eternal Father, / and the Savior of the world; / and that all men must come unto him, / or they cannot be saved.
over-merge revert: Joins subject with describing relative, predicate and another describing relative: three predications on a 25-word oral line.
atomicity revert: Drops licensed resumption break after describing aside; oral line ~23 words, three units.

## G6 by band (atu-method asked: what G6 does in silent that it doesn't in oral)

Each break present with G6 off and absent with it on, classed by the G6 branch that un-types the seam: oral 11 breaks (a 5, b 1, knock-on 5); **silent 335 (a 323, b 5, c 1, d 2, knock-on 4)**. Branch (a) is "the unit at the seam is no clause". In silent, about 250 of its 323 are a misfire: the seam opens on the subject (nsubj 226, expl 4), a fronted adverb or an oblique of a verb that heads the clause ("being grieved … / I cried unto the Lord for them", 1 Ne 2:18; "/ we went up again unto the house of Laban", 1 Ne 3:23; "/ he did lust after it", 1 Ne 3:25). `_unit_head` returns that first unit, which has no verb, so G6 (a) un-types a real clause seam and the S-a default no longer takes it. In oral those breaks are mostly taken on size anyway, which is why oral barely shows it. Whether each should be default-taken depends on whether the fronted part is a clause (framework l.103: an S-d frame seam is taken on size or motivation; "a frame that is a clause keeps S-a's default").

## W79 appos and TITLE_NAME at 0 on top of the batch

Their alone-runs move the identical verses (oral 19, silent 16). Oral: 18 end identical in the batch, and Words of Mormon 1:16 ends differently but keeps the alone-run's change. Silent: 13 identical; three end differently - Alma 51:28, Alma 55:33, Ether 7:9. In each the alone-run removes the far-edge break after the name ("the land Bountiful, /", "the city Morianton /", "the hill Ephraim, /"), and the batch breaks at the same place again as a clause seam the S-a default takes ("/ driving the Nephites before them", "/ until it had become an exceeding stronghold", "/ and he did molten out of the hill").
