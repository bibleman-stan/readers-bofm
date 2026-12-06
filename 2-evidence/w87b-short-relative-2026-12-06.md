# W87B_SHORT_DESCRIBING_REL: a short describing relative on a name (2026-12-06)

Class from the m147 release train (1 Ne 10:11, Stan's pin). It calibrates a weight the canon already has. It is not a new rule.
Built behind `SEAM_W87B` (default off) in `5-machinery/scripts/seam_sim.py`. Not shipped.

**Canon.** FW-BAR-REL (`atu-method/1-method/framework.md` l.81), verbatim: "**A relative that ends its clause is a seam whose pull rises with line length** (atu-nlp-wiki w87 (b), Stan 2026-12-04: *"W87 b"*; amends w47 and w66 (6)). How strongly it pulls at each length is sized against Skousen under w85, fit inside the frozen by-book split. A relative w47 classes as describing leans toward a break." FW-GAUGE (l.171): "Skousen sets only how strongly a weight pulls at a given line length."

**Wiki input.** atu-nlp-wiki f620167 (log, 2026-12-06): "29 relatives of at most 4 words on a name: published joins 20, Skousen 25; 1 Ne 10:11 joined by both". Those counts went to atu-method as calibration data.

Tools:
- `5-machinery/scripts/w87b_short_rel_census.py`: the population, and the w85 gauge table. Per-site rows go to the private folder only, because Skousen's breaks are third-party data.
- `5-machinery/scripts/w87b_reach.py`: the reach and the gate packet.
- The gate packet is in `bom-reader-private/reviews/w87b-2026-12-06/` (the gate packet file there): whole verses, v5 beside switch-on, with syllable counts.

## 1. The population, from the live parse

A site is counted when all of these hold:
- an `acl:relcl` opened by *which / who / whom / whose*, with a pied-piped preposition allowed (*in whom*). That leaves out *that*-relatives, zero relatives and *when / where*.
- its head noun is a name by the engine's own describing cue, `_named`. A name inside a prepositional or *of*-phrase does not count: the cue leaves that undecided.
- the head is not a plural group name. Hel 5:27 *Nephites / who were dissenters* is excluded, as SEAM_G2 reads it.
- the relative ends its clause: no word of its head noun's clause follows it, apart from that clause's own conjuncts and paratactic or adverbial clauses.
- it has at most 4 words of its own.

The census and the switch call one function, `seam_sim.w87b_shape` / `w87b_site`.

| | count |
|---|---|
| sites | **15** in 15 verses |
| published (v5) breaks before the relative | 10 (joins 5) |
| Skousen breaks | **0** (joins 15) |
| engine, switch off: breaks | 11 |
| engine, switch on: breaks | 2 (3 Ne 7:21, a 29-word line past the bound, forced split; 3 Ne 20:13, displacement veto, below) |
| left out at this length: plural group name, ending its clause | 1 (Hel 5:27) |
| left out at this length: on a name, but inside its clause | 15 |

**Against the wiki's 29.** The definitions differ, so the counts differ:
- Our count is 15, or 16 with the plural group name.
- A wider count, any proper-noun head of at most 4 words, has 67 relatives, 43 of them ending their clause. 27 of those 43 have the name inside a prepositional or *of*-phrase, which the engine's cue leaves undecided. Of the 43, the published text breaks 12 and Skousen breaks 1.
- Our strict 15 and the wiki's 29 point the same way. Skousen joins 15/15 here and 25/29 in the wiki's count. The published text breaks far more often than he does.

Three of the wiki's nine published breaks fall outside this population (section 4).

**By the relative's own length** (clause-final, on a singular name; breaks / n):

| words | n | Skousen breaks | v5 breaks |
|---|---|---|---|
| 3 | 7 | 0/7 | 5/7 |
| 4 | 8 | 0/8 | 5/8 |
| 5 | 6 | 2/6 | 4/6 |
| 6 | 6 | 6/6 | 6/6 |
| 7 | 5 | 3/5 | 3/5 |
| 8 | 6 | 4/6 | 3/6 |
| 9 | 3 | 3/3 | 3/3 |
| 10 | 1 | 0/1 | 1/1 |
| 11 | 3 | 3/3 | 3/3 |
| 12+ | 11 | 8/11 | 10/11 |

Skousen's first breaks come at 5 words. At 6 or more he breaks 27 of 35.

## 2. The size chosen: lean 2, and the seam is not taken on S-a's default

**How the engine reads these seams now.** It types the seam before a describing relative S-a, rank 3, with a describing weight of 0. Under `SEAM_SA_DEFAULT` an S-a seam is taken on any read-aloud line past 6 words, so the describing lean toward a break is in practice "always break". 1 Ne 10:11, switch off, gives "S-a rank 3, describes a named noun (0)", strength 5.

**The gauge** (FW-GAUGE format; words already on the line in Skousen's own lines; n, Skousen's break rate, the engine's):

At most 4 words:

| band | fit: n, Skousen, engine off → on | check: n, Skousen, engine off → on |
|---|---|---|
| 1–3 | 1, 0/1, 1/1 → 0/1 | 0 |
| 4–6 | 3, 0/3, 1/3 → 0/3 | 5, 0/5, 4/5 → 2/5 |
| 7–9 | 0 | 3, 0/3, 3/3 → 0/3 |
| 10–12 | 3, 0/3, 2/3 → 0/3 | 0 |
| 13+ | 0 | 0 |

More than 4 words (left alone; identical off and on):

| band | fit | check |
|---|---|---|
| 1–3 | 3, 1/3, 1/3 | 0 |
| 4–6 | 5, 1/5, 5/5 | 9, 4/9, 8/9 |
| 7–9 | 5, 5/5, 5/5 | 5, 5/5, 5/5 |
| 10–12 | 4, 3/4, 2/4 | 5, 5/5, 4/5 |
| 13–16 | 1, 1/1, 1/1 | 4, 4/4, 3/4 |

**The size.** In the at-most-4-word band, Skousen joins at every line length he reaches, from 1–3 to 10–12, in both halves. The weight must therefore hold the join on any line below the outer bound. The switch does two things:
1. Its seam is weighed as w87 (b)'s length-weighted seam and is not taken on S-a's default. This is the treatment `SEAM_W99` already gives w87 (b)'s clause-final *before / after* site.
2. The seam carries a lean of **−2** (`SEAM_W87B_LEAN`).

What the lean does on a read-aloud line:
- The plain seam scores 3 − 2 = 1.
- Pressure is 0 up to 6 words, 2 up to 13 and 3 up to 25, against a threshold of 5. The plain seam therefore stays joined below the bound: at most 1 + 3 = 4.
- One more positive sign (a new referent, an interruption, D4) still breaks it on a line past 13 words: 1 + 1 + 3 = 5. So the pull still rises with length, as w87 (b) says.
- −1 would break the plain seam on 14–25-word lines. Skousen has no breaks to justify that.
- −3 would hold even a seam with a second motivation at every length below the bound. Nothing in his data asks for it.
- Past the bound the forced split may still take the seam (3 Ne 7:21).

**Pass check (FW-GAUGE).** On the check half, the engine's agreement with Skousen in this construction rises from 1/8 to 6/8. The longer band is unchanged, so its shape is untouched.

**The lean only joins.** The switch takes m106's displacement veto, as `SEAM_PAIR_SCORE` does: a verse whose switch-on layout would move a break, rather than only close one, keeps its switch-off layout. Such a verse goes on the run's W87B veto list. Read-aloud 3 Ne 20:13 is the one case: the re-split would give "the knowledge of the Lord / their God, who hath redeemed them."

## 3. Calibration (in `calibrate_new`, on the engine's own output, pins not applied)

- **Must-find:** 1 Ne 10:11 joins "And after they had slain the Messiah, who should come," in both bands. It also asserts that the verse breaks with the switch off, so the anchor keeps testing the switch.
- **Must-not:** Mosiah 15:18 "/ who has redeemed his people" (5 words, its own object) and Ether 10:16 "/ whom he anointed king in his stead" (7 words) are not sites. Their layouts are identical on and off in both bands, and the break stands in the read-aloud band.
- **Must-not:** Hel 5:27 *Nephites who were dissenters* is no site (plural group name).
- **Must-not, the pull still rises** (atu-method, 2026-12-06): Mosiah 16:15 "Teach them that redemption cometh through Christ the Lord, / who is the very Eternal Father." A 6-word relative on a name ends its clause. The line the join would make is 15 words, and the read-aloud break stands with the switch on. Checked in the calibration (`W87B_RISING`) and in the gate packet.
- **Veto:** 3 Ne 20:13 never ends a line on "of the Lord", in either band.
- **Default build byte-identical:** the full run with the switch unset matches the pre-change run (f242220) in every book file of both bands and in the run log. After merging main 004b57b, it matches a build of 004b57b the same way. The reach in section 5 is re-run on the merged code and is unchanged.

## 4. The nine published breaks the wiki named

| verse | switch |
|---|---|
| 2 Ne 8:15 | joins (*the Lord thy God, whose waves roared;*) |
| 2 Ne 28:4 | joins (*and deny the Holy Ghost, which giveth utterance.*) |
| Alma 31:6 | joins (*and also Amulek and Zeezrom, who were at Melek;*) |
| Alma 63:17 | joins in the engine; verse held (UD fold), published lines kept |
| Hel 9:27 | joins (*in the which ye have murdered Seezoram, who is your brother?*) |
| 3 Ne 20:13 | read-aloud: vetoed (the join moves a break to *the Lord / their God*), off layout kept; silent: joins |
| Mosiah 25:11 | not reached: the relative is inside its clause (*of their sinful and polluted state* follows), and *the Lamanites* stands in a prepositional phrase (*thought upon …*), which `_named` leaves undecided |
| 3 Ne 5:26 | not reached: the relative is 8 words in the parse (*who is Jesus Christ, the Son of God*) |
| Mormon 7:7 | not reached: the relative hangs on *the Father* inside *unto the Father …*, which `_named` leaves undecided |

## 5. Reach

Read-aloud band, 9 verses changed (on vs off). Outcome after `publish_edition`'s holds and the pins:

| verse | switch-on line(s) (syllables) | publishes? |
|---|---|---|
| 1 Ne 10:11 | *And after they had slain the Messiah, who should come,* (13) | pinned: Stan's lines already read so |
| 1 Ne 10:17 | *--and the Son of God was the Messiah who should come--* (13) | held (switch gate) |
| 2 Ne 8:15 | *But I am the Lord thy God, whose waves roared;* (10) | **yes** |
| 2 Ne 28:4 | *and deny the Holy Ghost, which giveth utterance.* (13) | **yes** |
| Jacob 7:9 | *Deniest thou the Christ who shall come?* (9) | **yes** |
| Alma 31:6 | *but the former three he took with him, and also Amulek and Zeezrom, who were at Melek;* (23) | **yes** |
| Alma 63:17 | *his son, and also Shiblon, who was his son.* (11) | held (UD fold) |
| Hel 9:27 | *in the which ye have murdered Seezoram, who is your brother?* (15) | **yes** |
| Ether 4:12 | *and he that will not believe me will not believe the Father who sent me.* (18) | **yes** |

**6 verses would publish.** Each closes one published break before the relative, and nothing else in the verse moves.

The silent band changes 6 verses: 2 Ne 28:4, Alma 31:6, Alma 63:17, Hel 9:27, 3 Ne 20:13, Ether 4:12. Every switch-on line is 25 syllables or fewer. The gate packet shows each whole verse.
