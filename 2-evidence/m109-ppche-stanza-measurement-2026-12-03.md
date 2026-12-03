# m109: how well Stanza parses period English, measured against PPCHE gold (2026-12-03)

Asked by atu-method on Stan's ruling m109 ("err on the side of bringing in as much data as feasible
so you have the best 'clean up the substrate' tool possible"). Counts and rates only: the Penn
annotations are CC BY-NC-SA 4.0, so the corpus and everything derived from it stay in the private
substrate (`Dropbox/bom-reader-private/substrate/ppche-2024`, `…/ppche-work`). Quoted sentences are the
public-domain texts themselves. Scripts: `5-machinery/scripts/ppche/`.

## What was built

- **The corpus**: the Penn Parsed Corpora of Historical English, 2024 release, all three parts (PPCME2
  Middle English, PPCEME 1500-1710 with the 1611 Authorized Version and Tyndale, PPCMBE2 1700-1914):
  786 files, about 6.4 million tokens in 238,612 sentences, every text given its period and genre from
  the corpus's own information files (all but two Chaucer files).
- **Spelling**: MorphAdorner needs Java, which this machine lacks; its standard spellings are in the
  EarlyPrint sample on disk, so the map is built from those (`5-machinery/scripts/ppche/build_spelling_map.py`): 40,768 forms,
  calibrated (vnto, fauour, heauen, euery, vpon standardised; loveth, seekest, hath, doth, thee kept).
- **Gold by sentence** (`5-machinery/scripts/ppche/ppche_build.py`): PPCHE splits a sentence into clause-sized units and marks a
  shared subject with an empty element (`*con*`). The sentence is rebuilt and a clause sharing the
  subject hangs as a conjunct on the clause that supplies it, so the shared-subject coordination class
  (the hidden series of m106) has exact gold. The PCEEC converter needed fixes for UD, each found by
  reading Stanza's disagreements and each asserted on a known 1611 tree: a coordination heads on its
  first conjunct of the conjuncts' own category (Acts 2:19; Deut 3:6 "the men, women, and children");
  an apposition is `appos`; a noun conjunct coordinated at clause level hangs on the noun it joins (Acts
  7:14); a "For …" clause is the reason for the clause before it (John 7:12); Gen 4:1 and Acts 3:24.
- **The measurement** (`5-machinery/scripts/ppche/ppche_eval.py`): Stanza run as the edition runs it (spelling map, then
  `archaic_normalize`, pre-tokenised on the gold tokens), on the 1611 AV and Tyndale in full and a fixed
  random sample of up to 3,000 tokens per period and genre: 20,659 sentences, 555,977 tokens.

## Results

Head attachment (UAS, punctuation excluded) and the constructions that break BoFM lines:

| | head | conj (head) | conj (head + label) | clause-conj, shared subject | clause-conj, own subject | series (all members) | fronted frame | speech (said-clause) | ccomp | acl:relcl | advcl | parataxis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ALL | 74.8% (488,873) | 54% (23,187) | 52% (23,187) | 72% (3,345) | 55% (5,599) | 31% (3,635) | 66% (19,283) | 65% (1,914) | 53% (5,380) | 53% (7,554) | 51% (15,449) | 34% (1,774) |
| PPCME2 | 52.8% (83,438) | 35% (4,479) | 33% (4,479) | 39% (487) | 35% (1,202) | 15% (746) | 38% (4,028) | 41% (113) | 28% (814) | 23% (1,377) | 26% (2,216) | 20% (413) |
| PPCEME | 78.5% (262,956) | 58% (12,934) | 56% (12,934) | 77% (2,251) | 57% (3,224) | 33% (2,135) | 70% (10,054) | 65% (1,529) | 54% (2,995) | 57% (4,260) | 54% (9,047) | 36% (1,002) |
| PPCMBE | 80.9% (142,479) | 61% (5,774) | 59% (5,774) | 79% (607) | 68% (1,173) | 39% (754) | 78% (5,201) | 73% (272) | 62% (1,571) | 66% (1,917) | 58% (4,186) | 47% (359) |
| AV 1611 | 84.6% (64,367) | 64% (3,419) | 62% (3,419) | 83% (760) | 67% (1,077) | 42% (613) | 78% (2,133) | 67% (745) | 58% (660) | 66% (1,171) | 67% (2,365) | 45% (235) |
| Tyndale | 81.4% (63,987) | 62% (3,345) | 59% (3,345) | 80% (928) | 58% (831) | 38% (607) | 76% (2,012) | 64% (564) | 55% (685) | 61% (1,202) | 61% (2,386) | 38% (208) |

| | head | conj (head) | conj (head + label) | clause-conj, shared subject | clause-conj, own subject | series (all members) | fronted frame | speech (said-clause) | ccomp | acl:relcl | advcl | parataxis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PPCEME e1 | 77.7% (109,735) | 57% (5,461) | 54% (5,461) | 78% (1,077) | 54% (1,234) | 32% (921) | 69% (4,030) | 64% (638) | 54% (1,229) | 58% (1,805) | 53% (3,854) | 34% (431) |
| PPCEME e2 | 80.7% (109,818) | 60% (5,566) | 59% (5,566) | 79% (988) | 63% (1,529) | 36% (933) | 73% (4,258) | 66% (811) | 54% (1,195) | 60% (1,779) | 59% (3,841) | 41% (430) |
| PPCEME e3 | 74.7% (43,403) | 53% (1,907) | 51% (1,907) | 63% (186) | 51% (461) | 28% (281) | 66% (1,766) | 74% (80) | 57% (571) | 50% (676) | 43% (1,352) | 27% (141) |
| PPCME2 m1 | 24.6% (16,240) | 12% (716) | 9% (716) | 10% (111) | 5% (98) | 3% (108) | 14% (945) | 50% (6) | 15% (140) | 14% (289) | 10% (414) | 9% (66) |
| PPCME2 m2 | 47.1% (10,504) | 30% (520) | 25% (520) | 33% (45) | 37% (114) | 16% (81) | 29% (473) | 55% (11) | 20% (80) | 11% (205) | 20% (245) | 12% (52) |
| PPCME2 m3 | 59.7% (29,498) | 36% (1,554) | 33% (1,554) | 44% (193) | 30% (438) | 13% (263) | 44% (1,340) | 43% (53) | 32% (361) | 27% (551) | 27% (829) | 25% (171) |
| PPCME2 m4 | 68.9% (21,750) | 52% (1,174) | 50% (1,174) | 62% (126) | 46% (331) | 24% (187) | 61% (1,024) | 33% (43) | 35% (200) | 39% (265) | 43% (594) | 25% (109) |
| PPCME2 m? | 45.8% (5,446) | 36% (515) | 35% (515) | 17% (12) | 42% (221) | 19% (107) | 26% (246) | - | 15% (33) | 7% (67) | 13% (134) | 20% (15) |

Columns: *conj* every gold conjunct; *clause-conj, shared subject* a clause whose subject is `*con*`
("shee conceiued, and bare Cain, and said"); *series* a head with 2+ conjuncts, all right; *fronted
frame* an advcl / obl / advmod before its verb; *speech* the clause a say-verb introduces. Labels for
ccomp / acl:relcl / advcl / parataxis are heads only (the converter's labels there are approximate).

## How far to trust it: a hand check of 30 disagreements (1611 AV)

30 disagreements drawn at random (9 conjuncts, 8 clause conjuncts, 7 fronted frames, 6 others), each
read and judged: **14 Stanza wrong, 11 gold or convention, 5 genuinely ambiguous** (gapping, nested
coordination after a colon). So these rates are lower bounds; about half the measured error is real.
The gold-side problems left, all in the converter or the sentence rebuild:
- clauses coordinated **inside direct speech** hang on the narrative verb ("said") instead of the
  speech's first clause (3 of the 8 clause-conjunct cases);
- "do" and "have" used as main verbs are tagged as auxiliaries, so an auxiliary heads the clause;
- some when-clauses head on the WH-word; imperative "Behold" heads a clause.
Real Stanza errors in the sample: a list chained member to member ("in cattell, in siluer, and in gold"
with "gold" on "siluer"; "when thou sittest …, and when thou walkest …, and when thou risest");
a conjunct on a noun inside the first conjunct ("Iudge not according to the appearance, but iudge" with
the second "iudge" on "appearance"); a shared subject given to the wrong clause ("you would not heare,
but rebelled …, and went" hung on an earlier "I spake").

## What it says for BoFM

- **The 1611 Bible is where Stanza does best of all the older English** (84.6% head; Tyndale 81.4%;
  Early Modern overall 78.5%; Middle English 52.8%, and 24.6% for the earliest). BoFM's register is the
  AV's, so the AV numbers are the ones that transfer.
- **Coordination is the weak spot, and it is the one that matters for lines.** In the AV a shared-subject
  clause conjunct is right 83% of the time, a clause conjunct with its own subject 67%, any conjunct 64%,
  and a series with every member right 42%. Fronted frames 78%, speech clauses 67%.
- **A mechanical repair is not the answer to the coordination errors.** Tested against the gold:
  flattening every chained conjunct onto the first conjunct fixes 77 heads in the AV and breaks 110
  (worse in every period: many of Stanza's chains are real nested coordinations). A narrower repair -
  a verb conjunct Stanza hangs on a noun goes to the nearest verb above it - is a small net gain (AV 13
  fixed / 6 broken; Tyndale 15 / 9; Middle English 78 / 3).

**For lever 2 (LLM corrections with worked examples):** the AV and Tyndale gold - 148,488 hand-parsed
tokens in BoFM's register - is the source of worked examples for the coordination and series cases,
where Stanza is weakest and no mechanical rule helps. A correction prompt for a BoFM verse can carry the
nearest AV sentences of the same shape (a list of prepositional phrases, a run of shared-subject verbs)
with their gold trees.

**For parse_repair classes:** the gold is the test bench. A repair class is kept only if it helps on the
AV / Tyndale gold, as above: the verb-on-noun conjunct repair passes on every text; blanket flattening
fails and should not be built. Every future class can be scored this way before it touches the edition.

**For m110 (Stan's: does this gold reopen parser training?):** the measured gap is concentrated, not
spread: coordination and series, then speech and parataxis. That argues for trying targeted, gold-tested
repairs and lever-2 examples first; a fine-tune would have to beat those on the same gold and pass the
same blind two-adjudicator gate that closed the route.

## The verb-conjunct repair (SEAM_VCONJ), measured on the edition (2026-12-03, default off)

Built as a parse repair in `seam_sim.py` (`repair_verb_conj`), applied before seam detection, behind
`SEAM_VCONJ` (default off). Against the current default engine: every anchor, must-not and a19 join as
before; 0 parity mismatches. **Lines move**, so it goes to the two-lens audit before it goes on:
- read-aloud band: 13 verses - 9 lose a break, 4 gain one (Jacob 3:5, Alma 1:27, Alma 19:12, Ether 9:12);
- silent band: 15 verses - 4 removals, 7 additions, 4 displacements (Mosiah 2:4, 11:9, Alma 1:27, 3 Ne 29:4).
Two suspect outcomes come from tagging, not attachment: where the parse tags an adjective or noun as a
VERB, the repair moves it ("to the poor, / and the needy, and the sick, and the afflicted", Alma 1:27).
A VERB tag test on the gold's own tags would not show this, since the gold test used the gold's tags.

Read-aloud verses:

```
## jacob 3:5 (5 -> 6)
  - and concubines they should have none, and there should not be whoredoms committed among them.
  + and concubines they should have none,
  + and there should not be whoredoms committed among them.
## jacob 7:26 (10 -> 8)
  - by saying that the time passed away with us,
  - and also our lives passed away like
  - we being a lonesome
  - and a solemn people, wanderers, cast out from Jerusalem, born in tribulation, in a wilderness,
  + by saying that the time passed away with us, and also our lives passed away like
  + we being a lonesome and a solemn people, wanderers, cast out from Jerusalem, born in tribulation, in a wilderness,
## mosiah 2:4 (8 -> 7)
  - and had appointed just men to be their teachers, and also a just man
  - to be their king,
  + and had appointed just men to be their teachers, and also a just man to be their king,
## mosiah 7:13 (5 -> 4)
  - For I am Ammon,
  - and am a descendant of Zarahemla,
  + For I am Ammon, and am a descendant of Zarahemla,
## mosiah 11:9 (3 -> 2)
  - And he also built him a spacious palace, and a throne in the midst thereof,
  - all of which was of fine wood
  + And he also built him a spacious palace, and a throne in the midst thereof, all of which was of fine wood
## mosiah 12:11 (3 -> 2)
  - by the beasts
  - and trodden under foot.
  + by the beasts and trodden under foot.
## alma 1:27 (4 -> 5)
  - every man according to that which he had, to the poor, and the needy, and the sick, and the afflicted;
  + every man according to that which he had, to the poor,
  + and the needy, and the sick, and the afflicted;
## alma 19:12 (4 -> 5)
  - and said: Blessed be the name of God, and blessed art thou.
  + and said: Blessed be the name of God,
  + and blessed art thou.
## alma 52:33 (3 -> 2)
  - and having an unconquerable spirit,
  - he led the Lamanites forth to battle with exceeding fury against Moroni.
  + and having an unconquerable spirit, he led the Lamanites forth to battle with exceeding fury against Moroni.
## helaman 1:13 (7 -> 6)
  - to be a chief judge
  - and a governor over the people,
  + to be a chief judge and a governor over the people,
## 3_nephi 4:7 (10 -> 9)
  - and great and terrible was the appearance of the armies of Giddianhi, because of their armor,
  - and because of their being dyed in blood.
  + and great and terrible was the appearance of the armies of Giddianhi, because of their armor, and because of their being dyed in blood.
## 3_nephi 29:4 (5 -> 4)
  - then ye need not any longer spurn at the doings of the Lord,
  - for the sword of his justice is in his right hand;
  + then ye need not any longer spurn at the doings of the Lord, for the sword of his justice is in his right hand;
## ether 9:12 (3 -> 4)
  - yea, even all, save it were thirty souls, and they who fled with the house of Omer.
  + yea, even all, save it were thirty souls,
  + and they who fled with the house of Omer.
verses changed: 13
```

Silent verses:

```
## 1_nephi 2:11 (5 -> 6)
  - because he was a visionary man, and had led them out of the land of Jerusalem,
  + because he was a visionary man,
  + and had led them out of the land of Jerusalem,
## jacob 7:26 (9 -> 8)
  - we being a lonesome
  - and a solemn people, wanderers, cast out from Jerusalem, born in tribulation, in a wilderness,
  + we being a lonesome and a solemn people, wanderers, cast out from Jerusalem, born in tribulation, in a wilderness,
## mosiah 2:4 (7 -> 7)
  - and had appointed just men to be their teachers, and also a just man
  - to be their king, who had established peace in the land of Zarahemla,
  + and had appointed just men to be their teachers, and also a just man to be their king,
  + who had established peace in the land of Zarahemla,
## mosiah 11:9 (2 -> 2)
  - And he also built him a spacious palace, and a throne in the midst thereof,
  - all of which was of fine wood and was ornamented with gold and silver and with precious things.
  + And he also built him a spacious palace, and a throne in the midst thereof, all of which was of fine wood
  + and was ornamented with gold and silver and with precious things.
## mosiah 12:11 (3 -> 2)
  - by the beasts
  - and trodden under foot.
  + by the beasts and trodden under foot.
## mosiah 21:24 (3 -> 4)
  - but that they were his brethren, and had come from the land of Zarahemla,
  + but that they were his brethren,
  + and had come from the land of Zarahemla,
## alma 1:27 (4 -> 4)
  - And they did impart of their substance,
  - every man according to that which he had, to the poor, and the needy, and the sick, and the afflicted;
  + And they did impart of their substance, every man according to that which he had, to the poor,
  + and the needy, and the sick, and the afflicted;
## alma 15:15 (4 -> 5)
  - for they were of the profession of Nehor, and did not believe in the repentance of their sins.
  + for they were of the profession of Nehor,
  + and did not believe in the repentance of their sins.
## alma 39:5 (2 -> 3)
  - yea, most abominable above all sins save it be the shedding of innocent blood or denying the Holy Ghost?
  + yea, most abominable above all sins save it be the shedding of innocent blood
  + or denying the Holy Ghost?
## alma 52:33 (3 -> 2)
  - and having an unconquerable spirit,
  - he led the Lamanites forth to battle with exceeding fury against Moroni.
  + and having an unconquerable spirit, he led the Lamanites forth to battle with exceeding fury against Moroni.
## helaman 7:23 (5 -> 6)
  - save it be unto those who repent of their sins, and hearken unto my words.
  + save it be unto those who repent of their sins,
  + and hearken unto my words.
## helaman 13:18 (4 -> 5)
  - save he be a righteous man and shall hide it up unto the Lord.
  + save he be a righteous man
  + and shall hide it up unto the Lord.
## 3_nephi 4:7 (10 -> 9)
  - and great and terrible was the appearance of the armies of Giddianhi, because of their armor,
  - and because of their being dyed in blood.
  + and great and terrible was the appearance of the armies of Giddianhi, because of their armor, and because of their being dyed in blood.
## 3_nephi 29:4 (4 -> 4)
  - then ye need not any longer spurn at the doings of the Lord,
  - for the sword of his justice is in his right hand; and behold, at that day,
  + then ye need not any longer spurn at the doings of the Lord, for the sword of his justice is in his right hand;
  + and behold, at that day,
## moroni 7:12 (4 -> 5)
  - for the devil is an enemy unto God, and fighteth against him continually, and inviteth and enticeth to sin,
  + for the devil is an enemy unto God, and fighteth against him continually,
  + and inviteth and enticeth to sin,
verses changed: 15
```

## Round 2 of the measurement (converter gaps closed; atu-method on 49a8cf1)

Fixed in `5-machinery/scripts/ppche/ppche_build.py`, each on a known 1611 tree (eleven asserted): coordination inside direct speech
hangs on the speech's own clause, not "said" (John 16:29), using the outermost speech clause (Gen 20:6,
a bug of the first version of this fix, found by the hand check below and fixed with it); "do" / "have"
as main verbs head their chain (Num 14:28 "so will I doe"); a bare P before a clause in a clause is its
mark (John 6:24 "When"); a one-word "Behold" clause is discourse (John 4:35).

Head attachment and the BoFM constructions, round 2 (the speech-anchor fix re-measures after this):

| | head | conj | shared-subject clause conj | own-subject clause conj | series all right | fronted frame | speech clause | parataxis |
|---|---|---|---|---|---|---|---|---|
| AV 1611 | 85.4% | 63% | 83% | 63% | 42% | 80% | 70% | 46% |
| Tyndale | 82.3% | 63% | 80% | 59% | 38% | 78% | 66% | 39% |
| Early Modern (PPCEME) | 79.4% | 58% | 77% | 57% | 33% | 71% | 68% | 37% |
| Late Modern (PPCMBE) | 81.7% | 62% | 80% | 70% | 40% | 78% | 75% | 47% |
| Middle English (PPCME2) | 53.1% | 36% | 40% | 35% | 15% | 38% | 41% | 21% |

**The hand check, re-drawn** (30 AV disagreements, new seed: 9 conjuncts, 8 clause conjuncts, 7 fronted
frames, 6 others): **16 Stanza wrong, 10 gold or convention, 4 ambiguous** (round 1: 14 / 11 / 5).
Gold-side gaps left: Penn's flat names and NP-internal pairs head on the rightmost word ("Simon
Zelotes", "Cretes and Arabians", "lower, second, and third"); a copula with a PP predicate heads on
"was" where UD heads on the PP's noun; a clause headed by "behold" as a verb; an infinitive Penn hangs
on the main verb where it complements an earlier verb; the speech-anchor bug above (now fixed). Real
Stanza errors again mostly in coordination: a member hung on a verb or on the wrong member ("the heauens
and the earth were finished, and all the hoste of them" with "hoste" on "finished"; "Canaan begate
Sidon …, and Heth, …, and the Arkite" with each name on "borne"), a shared-subject clause on the nearest
verb instead of the first ("hath euerlasting life, and shall not come …: but is passed"), fronted
clauses made the root ("as the lame man … helde Peter and Iohn, all the people ranne").

## The verb-conjunct repair, with the mis-tag guard: drop it

atu-method asked for a guard (the conjunct must carry a verb's own dependents) after Alma 1:27's
mis-tagged "needy". Reading the guarded moves on BoFM added a second guard: a noun that heads its own
clause (a copula or subject on it) is a predicate, and a conjunct on it is rightly attached ("their works
are in the dark; and they say", 2 Ne 27:27). With both guards the class moves 10 conjuncts in the whole
Book of Mormon, about half right on reading (Enos 1:23 "and stirring them up" to "reminding", right;
3 Ne 8:23 "mourning and howling and weeping", a mis-tagged noun, wrong). On the gold, against atu-method's
gate for a mechanical repair (net positive in every period and on AV + Tyndale combined):

| | unguarded | guarded |
|---|---|---|
| AV 1611 | +10 / -7 | +1 / -1 |
| Tyndale | +14 / -9 | 0 / 0 |
| Early Modern | +30 / -15 | +4 / -3 |
| Late Modern | +21 / -13 | +6 / -2 |
| Middle English | +80 / -4 | +18 / 0 |

Guarded, AV + Tyndale combined is +1 / -1: not net positive, so it fails the gate. Unguarded it passes on
the gold but splits lists in BoFM, because the tags it trusts are wrong there. **Recommendation: drop the
class.** It stays in the code behind `SEAM_VCONJ` (off), with Alma 1:27 asserted, as the record.

## The lever-2 pilot, step 0: detector counts (no calls made)

| | sentences | C1 series-membership questions | C2 shared-subject questions |
|---|---|---|---|
| held-out test (AV + Tyndale New Testament) | 3,555 | 998 | 992 |
| Book of Mormon | 8,190 | 4,342 | 3,011 |

Calls with two readers (Sonnet + Opus): one question per call, 3,980 for the test set and 14,706 for
BoFM; 20 questions per call, 200 and 736. No Isaiah in the example pool: the AV and Tyndale Old Testament
samples are Genesis 1-22, Numbers 13-20 and Deuteronomy 1-11; Gen 13:2 ("in cattell, in siluer, and in
gold", a calibration item) comes out of the pool.

**The lesson of this class (atu-method on 2bfa329):** the gold test passed the unguarded repair and the
edition failed it, because the gold test runs on the gold's own correct word tags and the edition's parse
does not have them ("needy" tagged VERB in Alma 1:27). This is the first repair to pass on gold and fail
on BoFM for that reason. Every future class tested on gold must also be read on BoFM's own tags before it
is trusted; where a class keys on a tag, it is tested with Stanza's tags on the gold too.

## Narrowing C1 by structural shape (atu-method on 2bfa329): it barely narrows

Shapes from Stanza's own parse and tags only, no punctuation (`5-machinery/scripts/ppche/lever2_c1_shapes.py`), chosen on the OT
gold (the example pool; the calibration item Gen 13:2 left out):

| shape | C1 questions | Stanza wrong | error rate |
|---|---|---|---|
| member of a different word class (mixed) | 298 | 210 | 70% |
| more than 3 members (many) | 847 | 495 | 58% |
| member with its own dependents (heavy) | 908 | 472 | 52% |
| member with its own conj (nested) | 188 | 108 | 57% |
| a verb between the members | 13 | 11 | 85% |
| the member is a verb | 653 | 292 | 45% |
| more than 8 words apart | 677 | 330 | 49% |
| **all C1 questions** | **1,345** | **764** | **57%** |

Stanza is wrong on 57% of C1 questions, and every shape sits between 45% and 85%: there is no large set
of easy lists to cut. Greedy choice reaches 74% of the errors with three shapes (verb between, mixed,
many: 968 of 1,345 questions) and 92% with four (plus heavy: 1,261). On the NT test the four-shape
detector keeps 930 of 998 questions at 91% recall of Stanza's errors; on BoFM 4,115 of 4,342. Part of the
57% is gold convention (about a third of disagreements in the hand checks), so the true error rate is
lower, but the conclusion holds: C1 is error-dense as it stands. The Gen 20:6 speech-anchor fix, re-run,
changes no table figure at the precision shown (verified in the gold: "tell" and "heard" now hang on
"wote").
