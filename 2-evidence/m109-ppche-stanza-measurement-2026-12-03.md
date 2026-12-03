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
  EarlyPrint sample on disk, so the map is built from those (`build_spelling_map.py`): 40,768 forms,
  calibrated (vnto, fauour, heauen, euery, vpon standardised; loveth, seekest, hath, doth, thee kept).
- **Gold by sentence** (`ppche_build.py`): PPCHE splits a sentence into clause-sized units and marks a
  shared subject with an empty element (`*con*`). The sentence is rebuilt and a clause sharing the
  subject hangs as a conjunct on the clause that supplies it, so the shared-subject coordination class
  (the hidden series of m106) has exact gold. The PCEEC converter needed fixes for UD, each found by
  reading Stanza's disagreements and each asserted on a known 1611 tree: a coordination heads on its
  first conjunct of the conjuncts' own category (Acts 2:19; Deut 3:6 "the men, women, and children");
  an apposition is `appos`; a noun conjunct coordinated at clause level hangs on the noun it joins (Acts
  7:14); a "For …" clause is the reason for the clause before it (John 7:12); Gen 4:1 and Acts 3:24.
- **The measurement** (`ppche_eval.py`): Stanza run as the edition runs it (spelling map, then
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
