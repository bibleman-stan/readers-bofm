# The fold re-gate's held verses, traced (2026-12-05)

atu-method's two-lens gate on the verses the corrected parse changed kept five verses HELD, each with the engine class the
lens named ("lens findings: trace each before building"). Each is traced here on the live (folded) parse with the shipped
switches (`edition-flags.json`), and against the pre-fold parse (`v0-cache.2026-12-05-fold-bak`, overlay off) to see what
moved. Tool: `5-machinery/scripts/fold_regate_trace.py <verse> [--tree] [--whole]` - the generator's input lines, both bands'
layouts, the published (v5) lines, the parse, and every seam inside each built line with its score and reasons.

Nothing here changes the published edition: the three fixes are default-off switches, each with its calibration, and the five
verses stay on the UD-fold hold.

| verse | lens | cause (traced) | class | fix / route |
|---|---|---|---|---|
| Mormon 3:4 | over-merge | the corrected parse makes *to battle* a PP (it was a purpose infinitive, the old forced split's S-a); the 27-word / 38-syllable line keeps only the *which gave unto me* relative's seam, `[undecided]` (no a70 call), so no seam is open and the long line is published without review | engine (FW-SIZE-OUTER: no review for a past-bound line with no seam) + a70 call owed | SEAM_OUTER_ATU; the relative to the a70 readers |
| 1 Ne 19:24 | both | (a) the second *hear ye* is now parataxis of the first *Hear* (was conj); the speech-frame bar's parataxis branch reads it as what *Hear* says, so every seam of a 40-word line is barred; (b) *brethren* is now conj of the subject *ye* past the verb: a single-remnant conjunct, typed S-b with the member weights, takes a line | engine (two classes) | SEAM_PARA_FRAME; SEAM_GAP_FLOOR |
| 1 Ne 7:6 | atomicity | *Ishmael* is now appos of *their father* (was conj): S-c "interruption" +1, with pressure 3 at 18 words, scores 5 = threshold | canon question | routed (FW-SEAM-SC keeps S-c for possessor + *father* + name) |
| Alma 52:19 | atomicity | the corrected parse makes *to battle* a PP and the *what they should do* clause a finite clause on a noun (`[undecided]`); past the bound the forced split takes the only seam left, inside the subject series (m40 weight site) | engine (FW-SIZE-OUTER: the forced split ignores "both parts predicate") + a70 call owed | SEAM_OUTER_ATU; the *what*-clause to the a70 readers |
| 4 Ne 1:14 | doubt | *year* (2nd) is now conj of the verb *passed* (UD's promoted remnant); typed S-b, D4 series +1 and own-dependent +1, score 6 | engine (FW-TEST-FWD gapping floor not read) | SEAM_GAP_FLOOR |

File:line references are to `seam_sim.py` at d8e4007 (HEAD of this branch's base) unless marked otherwise.

## Mormon 3:4 - over-merge (engine + a70 call owed)

**The tree at the seam.** Pre-fold: *to battle* was `to` mark + `battle` VERB advcl of *come* - a purpose infinitive, so the
forced split (the line is past 25 words) took S-a there ("…preparing to come again / to battle against us.", the published
lines). Folded: `to` case + `battle` NOUN obl of *come* - right, *to battle* is "to the battle". A PP on a motion verb opens no
seam, so the line is now:

> the king of the Lamanites sent an epistle unto me, which gave unto me to know that they were preparing to come again to battle against us. (27 words, 38 syllables)

**The scored reason** (every seam in that line): */ which* `[undecided]` "a relative may define its noun or describe it"
(l.2251; *which* + an indefinite head, *an epistle*, with no a70 call on record in `data/text-files/v3-adjudication/describe-identify.json`); */ to know*
barred (a verb from the complement after its object); */ that they were* barred (a speech frame - *gave … to know*); */ to
come* barred (a verb chain). The line is past the bound (`pressure` l.237 returns None: forced), but no seam is left, so
`split_line` returns it whole (l.4912) - and publishes it, with no review.

**The outer bound.** Both measures put it past: 27 words over the 25-word proxy (`OUTER`, the one in force; SEAM_W102 is
not shipped) and 38 syllables over FW-SIZE-OUTER's 35. The canon (FW-SIZE-OUTER, w103 (d) / w134 (a)): *"Where no such seam
exists, the line stays long and goes to review with its published layout kept (m41; FW-REVIEW). This holds for every long
line, not only frames."* The engine sends a past-bound line to review only under SEAM_W102 and only in an *it came to pass*
verse (w102 (2)); every other long line with no seam is published long.

**Class.** Engine: FW-SIZE-OUTER's review is not built for a non-frame line (the 1 Nephi gate's class 12 is the other face of
it). Plus an a70 call owed: the relative *which gave unto me to know …* on *an epistle* has no describe / identify verdict; if
the two readers find it describing, the seam before *which* is an S-c the forced split may take (both parts predicate).

**Fix: SEAM_OUTER_ATU** (default off). Past the bound, a line with no complete-ATU seam goes to review (the build's review-held output,
which `publish_edition.hold_drift` reads), its published layout kept. With it on: Mormon 3:4 is reviewed in both bands; the
published lines (…*to come again / to battle against us.*) stay until the a70 call or Stan. **Route:** the relative to the
a70 readers (`describe_queue.py`).

## Alma 52:19 - atomicity (engine + a70 call owed)

**The tree.** Pre-fold: *what they should do* was appos of *council* with a relative inside (S-c, score 2), and *to battle*
an infinitive (S-a). Folded: *what* obj of *do*, *do* acl of *council* (a content clause on the noun), *to battle* a PP. The
51-word input line first splits at */ or that they might by some means flatter them* (S-a, forced). The 37-word left part is
still past the bound; its seams: */ what* `[undecided]` "a finite clause on a noun (a that-clause: its content or a relative)
may restrict it or not" (l.2263); */ to cause*, */ to come* barred; */ and Teancum* a side under 3 words; and */ and many of the
chief captains* - S-b inside the subject series, score -1 (m40 -2, series +1, w48 -2, own dependent +1). Past the bound the
forced split takes the best open seam whatever its score (l.4965 applies only when `p is not None`), so it cut the subject:

> And in the commencement of the twenty and eighth year, Moroni and Teancum
> and many of the chief captains held a council of war--what they should do … to battle;

**Class.** Engine. FW-SIZE-OUTER (w134 (a)): past the bound the line splits *"only at a licensed, guarded seam where both parts
predicate and close, each a complete ATU … nothing is cut inside a constituent"*. *And in the commencement …, Moroni and
Teancum* predicates nothing. (FW-SIZE-OUTER's older w102 (5) sentence still names *"a break inside a subject series, m40"* as an
open seam that a neutral one outranks; w134 (a)'s condition, added after it, shuts it. Flagged for atu-method below.)

**Fix: SEAM_OUTER_ATU.** "Past the bound" is past the engine's forced length (the 25-word proxy) and past the canon's 35
syllables (frame-marker not counted); a line between the two keeps today's forced split, as SEAM_W102's (B) does - Stan's Mosiah
18:9 line (26 words, 31 syllables, *…ye may be in, / even until death*) is laid out only so, and a first build that read the word
proxy alone broke that must-keep. `outer_open` (this branch): past the bound a seam is open only when each part holds a predicate at
its top - a verb, a main-verb auxiliary, or a head with its own copula, whose own head is not in the same part (it attaches
across the seam, or is the root). A part whose only verbs sit inside a phrase it holds (a subject with its relative, an
appositive with one) predicates nothing; so does a part with no verb. The a73 frame-marker's verb (*it came to pass*: the
verb with an expletive *it* and a *to pass* complement) predicates nothing of its own (FW-SIZE-FRAMECOUNT; "a frame never leaves
its main clause"): without that, a build cut Alma 1:2 between its fronted time frame and *there was a man*, against
SEAM_D3_INSIDE's must-join. A second part whose top predicates are all subjectless to-infinitive adjuncts (advcl) is not open
while w135 asks whether a trailing infinitive of purpose is a complete part; a coordinated infinitive (Mosiah 18:9 *and to stand
as witnesses*) is a member and stays open. A shut seam is
skipped; with none left, the verse goes to review. FW-SIZE-OUTER's own example holds: Mosiah 7:1 still splits at its clause
seam (*… for the space of three years, / he was desirous to know …*), and the forced cut the default build then makes before
the trailing phrase *or in the city of Lehi-Nephi* is shut, so Mosiah 7:1 goes to review too. Before / after (read-aloud):

| | lines |
|---|---|
| default | *And in the commencement of the twenty and eighth year, Moroni and Teancum* / *and many of the chief captains held a council of war--what they should do to cause the Lamanites to come out against them to battle;* / *or that they might by some means flatter them out of their strongholds,* / *that they might gain advantage over them* / *and take again the city of Mulek.* |
| SEAM_OUTER_ATU | *And in the commencement of the twenty and eighth year, Moroni and Teancum and many of the chief captains held a council of war--what they should do to cause the Lamanites to come out against them to battle;* / *or that they might …* / *that they might gain advantage over them* / *and take again the city of Mulek.* - and the verse to review: the published lines are kept |

**Route:** the *what they should do* content clause on *council* to the a70 readers (w47 / w93: restrict or not).

## 1 Ne 19:24 - over-merge and atomicity (two engine classes)

**(a) The over-merge.** Pre-fold: *Hear* parataxis of *spake*, the second *hear* conj of it. Folded: *Hear* ccomp of *saying*
(right), the second *hear* **parataxis** of the first *Hear* (the parse audit's PARSE_ASYNDETIC_CLAUSE_CONJ relabel). The
speech-frame bar's parataxis branch (`grammar_bar`, l.2195) bars any parataxis whose governor's lemma is in SAYKNOW - and
*hear* is. So the seam before the second *hear ye* scored "[grammar] a speech frame is cut from what it says". The two S-c
seams before it (*/ ye who are a remnant*, */ a branch who*) are asides whose far edge is that barred seam, so class 1 (vii)
refused them too (the aside close must be licensed, l.4989), and the line stood at 40 words / 50 syllables:

> Hear ye the words of the prophet, ye who are a remnant of the house of Israel, a branch who have been broken off; hear ye the words of the prophet, which were written unto all the house of Israel,

The first *Hear* already has its object, *the words of the prophet*; the second clause is set beside it, not what it hears.
FW-BAR-COMP bars cutting a verb from "a complement it requires"; a verb whose complement stands before the parataxis has it.
`said_slot_filled` (l.943) already reads a filled object this way for the other speech-frame bar.

**Fix: SEAM_PARA_FRAME** (default off): the parataxis branch stands aside when the frame verb has a nominal object or a content
clause (ccomp) between it and the parataxis (`para_slot_filled`). Before / after (read-aloud, with SEAM_GAP_FLOOR too - it is
the published layout exactly):

| | lines |
|---|---|
| default | *Wherefore I spake unto them, saying:* / *Hear ye the words of the prophet, ye who are … broken off; hear ye the words of the prophet, which were written unto all the house of Israel,* / *and liken them unto yourselves,* / *that ye may have hope* / *as well as your brethren from whom ye have been broken off;* / *for after this manner has the prophet written.* |
| both switches | *Wherefore I spake unto them, saying:* / *Hear ye the words of the prophet,* / *ye who are a remnant of the house of Israel,* / *a branch who have been broken off;* / *hear ye the words of the prophet, which were written unto all the house of Israel,* / *and liken them unto yourselves,* / *that ye may have hope as well as your brethren from whom ye have been broken off;* / *for after this manner has the prophet written.* |

**(b) The atomicity break.** Pre-fold: *brethren* conj of *hope* (the seam was `[undecided]` "a postmodifier on the last
member may be shared"). Folded: *brethren* conj of the subject *ye*, after the verb *have*: "ye … as well as your brethren".
`seam_probe.py` l.351 types every non-clausal conj S-b, and `score` (l.4401) gives the member +1 for its own dependent (the
relative *from whom ye have been broken off*): 5 in oral, taken. The conjunct is a single remnant of a gapped clause (*as well
as your brethren [may have hope]*), heavy only because a relative trails off it. FW-TEST-FWD: *"A single remnant is a
coordinated phrase, not a closed clause … a remnant heavy only because a clause trails off its last member still joins (1 Ne
15:14)"*; FW-BAR-CLOSURE makes gapping restoration a bar. The engine never reads the floor: it types the remnant as a list
member and lets the member weights decide.

**Fix: SEAM_GAP_FLOOR** (default off): `gap_single_remnant` - a non-clausal conjunct hung (i) on the verb whose clause it
continues, or (ii) on an argument of a predicate that stands between them, with no second remnant (UD's orphan, or a dependent
only a predicate takes: an adverbial clause or adjunct, an object, a clausal complement), opens no line; unless it and its
parallel member each carry a clause (Mosiah 18:2's two heavy members).

## 4 Ne 1:14 - doubt (engine)

**The tree.** Pre-fold: *and* cc of the later *passed*, the second *year* hanging under the first conjunct (w48 all-or-none
-2: score 1, not taken). Folded: the second *year* conj of *passed* - UD's promotion of the remnant of a gapped clause (*and
also the seventy and second year [passed away]*); *also* is a focusing particle, not a remnant. Typed S-b (seam_probe l.351);
`score`: S-b 1, series of three or more +1 (l.4358), own dependent +1 (l.4401), with pressure 3 = 6 - taken:

> And it came to pass that the seventy and first year passed away,
> and also the seventy and second year,

**Class.** Engine - the same as 1 Ne 19:24 (b): one remnant, FW-TEST-FWD's floor. **Fix: SEAM_GAP_FLOOR.** With it on, both
bands give the published lines (*…the seventy and first year passed away, and also the seventy and second year,*).

## 1 Ne 7:6 - atomicity (canon question)

**The tree.** Pre-fold: *Nephi* and *Ishmael* were conj (bare coordinated words, -3 each). Folded: both appos - *me, Nephi*;
*their father, Ishmael* - right. `seam_probe.py` l.387 opens S-c before a non-restrictive appositive; *their father Ishmael*
is not made restrictive by w79 (4) (SEAM_W79 is not shipped) and FW-SEAM-SC keeps it open in any case. `score`: S-c rank 1,
"interruption" +1 (l.4418) = 2; the 18-word line has pressure 3 in oral: 5, the threshold - taken:

> yea, against me, Nephi, and Sam, and their father,
> Ishmael, and his wife, and his three other daughters.

The aside's far edge (*Ishmael, / and his wife*) is licensed but not taken (a one-word side; m80: licensed suffices, l.4989),
so the line opens on the name and runs into the next members.

**Class: canon.** FW-SEAM-SC says verbatim: *"a possessor + father or mother + a personal name ('my father Lehi', 'his father
Alma') … keeps S-c, an interim `[ours]` rule under test against Stan's gold"*. The engine follows it; the lens's class 6 (*"an
appos is read as an S-c aside for a close apposition or a bare name"*: 2:5 *my mother, / Sariah*, 7:6, 7:21, 17:55) contradicts
it. Nothing structural is mine to build without a ruling. **Routed to atu-method (canon):** does the interim rule's S-c open a
break before a BARE name (no content of its own) in the middle of a series, where the aside cannot be closed (its close is under
the floor)? Three readings the canon could take, each one switch: (1) m105's bare-name test (*"a bare name in apposition … is
not one"*, today subjects only, SEAM_M105_BARE) extended to every apposition; (2) w48 reading a break inside a member of a
3+ series as breaking the series (*"every member is weighted to break alike"*); (3) the aside-close test (class 1 (vii)) made
"taken", not "licensed", for a one-word aside. Until it rules, the verse stays on the hold.

## Does any seam rule read UD parataxis differently from conj?

Yes - many. The parse audit's PARSE_ASYNDETIC_CLAUSE_CONJ relabels asyndetic clause conjuncts conj -> parataxis; each test
below reads a relabelled site differently (lines at d8e4007; `seam_probe.py` where marked).

**Seam typing (the largest):**
- `seam_probe.py` l.31 / l.309: parataxis is in CLAUSAL, so it opens **S-a** (rank 3) at its start, and (l.334) S-a at its
  far edge when its governor is a predicate; `rel == "parataxis"` passes even with no VERB head. A conj opens **S-b** (l.351)
  unless SEAM_CONJ_CLAUSE / PART_CONJ / ORPHAN_GAP retype it. With SEAM_SA_DEFAULT (shipped, over + sent) an S-a seam past the
  span is taken with its weights stripped - a relabelled site now breaks by the clause default where as a conj it was weighed
  as a list member.

**Bars and openers:**
- l.2195 `grammar_bar` speech-frame bar, parataxis branch: a parataxis under a SAYKNOW verb is barred; a conj never. 1 Ne
  19:24's *hear* (SEAM_PARA_FRAME). 50 sites corpus-wide have the frame's object before the parataxis (all clauses set beside,
  not content; 1 Ne 4:3 and 1 Ne 11:17 are the ccomp-filled kind).
- l.795 CLAUSAL_COMP / `said_slot_filled` (l.943): a parataxis after a filled speech verb keeps the frame "open" for the l.1891
  speech-frame bar; a conj does not.
- l.3913 `direct_quote` (9): the quote root must be ccomp, parataxis or obj - a relabelled parataxis can now be read as a
  quotation (which lifts the speech-frame and complement bars); a conj never.
- l.3104 `w96_clause` (SEAM_W96, shipped): a that-clause labelled parataxis can be a w96 site; a conj cannot.
- l.3441 `w108_between`: a parataxis between a predicate and its postponed subject blocks the w108 site; a conj does not.
- l.1708 SEAM_G2 (not shipped): a that-clause on a noun is read as G2's when labelled parataxis.

**Weights and guards:**
- l.4248 SEAM_G4 (subject never ends a line alone): a subject's last dependent labelled parataxis counts as an aside; a conj
  does not.
- l.1560 `_anacoluthon` (SEAM_G4_ANAC, shipped): a parataxis between two subjects counts as the aside clause.
- l.4441 a67 (shared subject, own complement +1): a conj verb with a parataxis child gets the +1; a conj child does not count.
- l.2858 `_w130_phrase` (SEAM_W130, not shipped): a parataxis inside a trailing phrase makes it predicate.

**The list-member family, keyed on conj (a relabelled clause escapes every one):** `grammar_bar` bare member m37 (c) (l.1894,
l.1906), SHARED_OBJ (l.1918), CONJ_PART (l.1986), m40 / HEAVY_PAIR series (l.2297-2315), `parallel_member` (l.2369),
`_w84_series` (l.2415), the m108 V2 pair walk `_chain` / `pair_site` (l.2505-2557), the score's S-b block - series D4 +1,
w48 all-or-none, BROKEN_SERIES, own dependent +1 (l.4354-4401), PAIR_MODAL (l.4344), a67 / D6 (l.4438), and `split_line`'s
BROKEN_SERIES record (l.4972).

**Read alike:** l.2814 (conj, parataxis), `at1_bar` CLAUSAL (l.2951), `_finite_gov` (l.3141), `conj_part_unit` (l.3174),
`_CLAUSE_RELS` (l.3687), `seam_probe.clause_conjunct`'s behold-through (l.88), `repair_wo_clause` (l.1228), `repair_frame_time`
(l.1267). `seam_probe.py` l.460 reads only a parataxis *saith* with a postposed subject (the speech tag's end).

**3 Ne 20:41 runs the other way** (parataxis -> conj). Pre-fold *go* (*go ye out of the midst of her*) was parataxis: S-a, 6,
taken. Folded it is conj of *Depart* with its own subject *ye*: S-b with the list weights (series +1, w48 -2, own dependent +1)
= 1 + pressure 3 = 4, under the threshold, joined (*touch not that which is unclean; go ye out of the midst of her;*). That is
SEAM_CONJ_CLAUSE's class (w83: a conjunct with its own subject is a clause, S-a, whatever its label) - the other agent's.

## Routed

- **a70 readers (describe / identify):** Mormon 3:4 *an epistle …, which gave unto me to know …*; Alma 52:19 *a council of
  war--what they should do …* (a content clause on a noun, w47 / w93). Either verdict decides whether a forced split past the
  bound has an open seam there.
- **atu-method (canon):** (1) 1 Ne 7:6 - FW-SEAM-SC's interim rule keeps S-c for possessor + *father* / *mother* + a name; the
  lens's class 6 reads the break before the bare name as wrong. Which of the three readings above, if any? (2) FW-SIZE-OUTER
  still carries w102 (5)'s *"a break inside a subject series, m40"* as an open seam outranked by a neutral one; w134 (a)'s
  "both parts predicate" shuts it. SEAM_OUTER_ATU follows w134 (a); confirm. (3) SEAM_OUTER_ATU shuts a trailing subjectless
  to-infinitive past the bound pending w135, as FW-SIZE-OUTER says for Omni 1:2 and Mormon 4:1.
- **CONJ_CLAUSE's agent:** 3 Ne 20:41 (the parataxis -> conj relabel; w83's S-a). Not touched here.
- **Nothing to the parse audit:** every tree traced here is a correct correction (*to battle* a PP; *Hear* ccomp of *saying*;
  *Ishmael* appos; *year* conj of *passed*; *brethren* conj of *ye*); each wrong line is an engine rule or a canon question.

## A calibration that failed at d8e4007 (fixed here)

The full run with the shipped switches stopped in calibration at this branch's base: *"SEAM_LINEEND_LONE - 2nephi (30, 4): the
published text no longer ends a line on 'how' (re-anchor)"*. d8e4007 shipped LINEEND_LONE, so v5 now carries its lines for 2 Ne
30:4, Alma 58:34 and Hel 2:8, and the must-find read the break from v5. The check now falls back to the generator's input break
(which still ends on the word) when v5 has taken the switch's line. Calibration-only: the default build is byte-identical to
d8e4007's (both bands, the build's review-held output, the build's split-drops output, `changed-*.json`; d8e4007 run in reach mode past the conflict). Only the build's summary output's aside counter differs (refused 180 -> 184, licensed 100 -> 104): it counts calibration probes too, and the reach-mode run skipped every calibration after the conflict.

## Reach (all three switches on, against the default build; verse names only)

Measured on the shipped flags plus the three switches, read-aloud band unless noted. "Held" = on `ud-fold-held.txt`. Every changed verse's before / after lines, the switch logs and the scripts: `bom-reader-private/02-research/fold-regate-held-traces-2026-12-05/` (the build's reach output, the build's outer-review output, the build's gap-floor output, the build's para-frame output, the build's site_scan output).

**SEAM_OUTER_ATU** - the big one, and FW-SIZE-OUTER says so (*"the cost is accepted: more long lines in review"*). 617 verses go to review (the build's review-held output empty -> 617; 291 of them already on the UD-fold hold, 326 new).
A review keeps the published layout at publish, so a reviewed verse's built lines do not reach v5. 2,011 verse-bands had at
least one licensed seam shut past the bound. Verses whose layout changes WITHOUT going to review (a shut seam let a different
one be taken): 36 (17 not held): 1 Ne 3:24, 1 Ne 22:3, 2 Ne 3:24, Jacob 3:11, Alma 12:4, Alma 16:18, Alma 27:24, Alma 35:15, Alma 52:17, Hel 3:3, Hel 3:13, Hel 9:10, Hel 16:5, 3 Ne 6:28, Mormon 2:8, Mormon 8:37, Ether 13:18; held: 2 Ne 31:13, 2 Ne 31:21, Jacob 2:2, Jacob 2:7, Mosiah 3:11, Mosiah 15:21, Mosiah 25:13, Alma 1:30, Alma 7:20, Alma 11:44, Alma 34:33, Alma 49:27, Alma 49:28, Alma 51:6, 3 Ne 16:7, 3 Ne 17:9, Mormon 3:21, Mormon 5:15, Mormon 9:20. Samples: 1 Ne 3:24 joins *…our gold, and our silver, and all
our precious things.* (two bare members no longer forced off); Hel 3:3 *…unto the land northward to inherit the land.* (the
trailing purpose infinitive waits on w135); Alma 12:4 now breaks *…deceive this people / that thou mightest set them against
us*. These are for the lenses. A first build also cut Moroni 7:14 at its gapped conjoin's orphan remnant (*/ and of God to be
of the devil*): a gapped conjoin with a second remnant now predicates (FW-TEST-FWD's restoration) and an orphan is no clause
head; Moroni 7:14 is a calibration must-not.

**SEAM_GAP_FLOOR** - 76 sites in 67 verses (42 on a verb, 34 on an argument past its predicate);
31 verses change layout (the rest were already joined). Samples: Mosiah 25:4 *…were assembled together, and also all
the people of Zarahemla,*; Alma 16:15 *…go forth, and also many more who had been chosen for the work,*; 3 Ne 27:30 *…the
Father rejoiceth, and also all the holy angels, because of you and this generation;*; Alma 40:14 *…in this state, as well as
the righteous in paradise, until the time of their resurrection.*; 1 Ne 10:6 *…in a lost and in a fallen state,* (a misparse
reached - *state* conj of the participle *lost* - joined, the safe side). Verses changed: 1 Ne 10:6, Mosiah 7:22, Mosiah 14:3, Mosiah 21:32, Mosiah 25:4, Alma 1:32, Alma 16:9, Alma 16:15, Alma 31:18, Alma 40:14, Alma 54:20, Hel 14:20, 3 Ne 5:7, 3 Ne 27:30, 3 Ne 28:29, 4 Ne 1:41, Ether 13:20; held: 1 Ne 19:24, Jacob 4:4, Alma 27:25, Alma 30:2, Hel 6:22, Hel 16:20, 3 Ne 1:23, 3 Ne 9:5, 3 Ne 9:10, 4 Ne 1:14, Mormon 9:31, Ether 9:3, Ether 10:1, Ether 14:24 (those also sent to review by SEAM_OUTER_ATU keep their published lines).

**SEAM_PARA_FRAME** - 14 sites in 14 verses, every one a layout change: 1 Ne 19:2, 2 Ne 9:52, Alma 40:2, 3 Ne 19:32, Mormon 9:29, Ether 5:1; held: 1 Ne 15:11, 1 Ne 19:24, Alma 7:14, Alma 9:23, Alma 41:14, Alma 45:19, Alma 61:21, Ether 3:26. Samples: 2 Ne 9:52 *remember the words of
your God; / pray unto him continually by day,*; Mormon 9:29 *See that ye are not baptized unworthily; / see that ye partake
not …*; Ether 5:1 *I have told you the things which I have sealed up; / therefore touch them not*; 3 Ne 19:32 *And tongue
cannot speak the words which he prayed, / neither can be written by man …*.

## Calibrations (seam_sim.calibrate_new)

- **SEAM_OUTER_ATU** - must-find: Alma 52:19 never ends a line on *Moroni and Teancum* and goes to review; Mormon 3:4 goes to
  review. Must-not: Alma 52:19 keeps its open clause seam */ or that they might by some means flatter them*; Mosiah 7:1 still
  splits at its clause seam (*/ he was desirous to know*, FW-SIZE-OUTER's example); Moroni 7:14 never opens on a gapped
  clause's remnant. Both bands. The existing calibrations held with it on, after two corrections they found (Stan's Mosiah 18:9
  must-keep: the 35-syllable gate; SEAM_D3_INSIDE's Alma 1:2 must-join: the frame-marker). SEAM_REL_END's 1 Ne 11:25
  known-good is read from the published lines when the switch sends the verse to review (its only break, before the coordinated
  phrase *or to the tree of life*, is a trailing-phrase seam past the bound) - flagged to atu-method below.
- **SEAM_GAP_FLOOR** - must-find: 4 Ne 1:14 */ and also the seventy and second year* and 1 Ne 19:24 */ as well as your
  brethren* barred, and no line opens on either in either band. Must-not: 2 Ne 15:20's two-remnant gapped conjoin (*/ and sweet
  for bitter*) keeps its licence.
- **SEAM_PARA_FRAME** - must-find: 1 Ne 19:24 */ hear ye the words of the prophet, which* not barred, and the read-aloud layout
  opens a line there. Must-not (planted): the same tree with the first verb's object re-hung as an obl keeps the bar.

The full calibration run with all three on passes (tail below); the default build is unchanged.

```
4nephi {'oral': 3590, 'silent': 2872}
mormon {'oral': 3725, 'silent': 2981}
ether {'oral': 3969, 'silent': 3173}
moroni {'oral': 4068, 'silent': 3251}
SEAM_LONE_WORD: 0 lone conjunctive adverbs / one-word verbs logged (not barred)
SEAM_OUTER_ATU: 617 verses with a read-aloud line past the bound and no complete-ATU seam (review, layout kept; the build's outer-review output); 2011 verse-bands had a licensed seam shut
SEAM_GAP_FLOOR: a single-remnant conjunct barred a seam at 76 sites in 67 verses
SEAM_PARA_FRAME: the parataxis speech-frame bar stood aside at 14 sites in 14 verses
SPLIT_DROPS: 4 chosen breaks the layout could not take, in 4 verses: ['3nephi 6:17', 'alma 11:25', 'alma 42:19', 'enos 1:23']
```

**One more for atu-method:** 1 Ne 11:25. SEAM_REL_END's known-good (*which led to the fountain of living waters, / or to the
tree of life;*) is a break before a coordinated phrase in a 38-syllable line. Under w134 (a) that seam is not open past the bound
(*"A seam before a trailing phrase is not open"*), so SEAM_OUTER_ATU sends the verse to review with that very layout kept. Is a
coordinated member inside a relative a "trailing phrase" for w123 (a)?
