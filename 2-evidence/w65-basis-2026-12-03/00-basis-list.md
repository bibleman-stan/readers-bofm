# w65 basis list: the engine's rules and constants, each with its basis (2026-12-03)

**What this is.** atu-nlp-wiki w65 requires every rule and constant in the line engine to state what it rests on. This list does that for `seam_sim.py` (S) and `seam_probe.py` (P), for atu-method to read and forward to the wiki for grading. Rules already graded are left out: the BOFM-R canon, m104, m105, a73, w61, w62.

Each row gives:
- the rule or constant, with its current file:line;
- its **basis**: *literature* (a source with page, the page read), *ruling* (an ID with Stan's own words), *calibration* (a number tuned on a named set), *chosen* (no recorded reason), *witness-only* (another edition or a corpus count), or *none found*;
- the override classes that bear on it (`override-classes-2026-12-03.md`), as breaks, then Skousen's side (with the override / with the engine), then the provenance split for batch-set overrides (drop / evidence) and any hand-set break.

**Receipts.** Every quote and page check is in the three receipt files in this folder: `receipts-constants.md`, `receipts-weights.md` and `receipts-rules.md`. Each pastes the grep or read line behind each quote, and the `find_reference.py` output for every source. Three parallel researchers wrote them this session, read-only. I re-checked the load-bearing claims myself:
- the Nasselqvist p.129–130 text;
- R7_CAP's comparison against counted words (S l.1742);
- the `W57D_PURPOSE_CEIL` default (S l.2053);
- the absence of any −3 / −2 complement or relative subtraction in `score()`;
- Mosiah 2:26's published "And I,";
- Hoek p.363.

**Correction (2026-12-03).** The override counts in this list come from the first classification run. Jacob 3:3 is now excluded (the generator garbles it without its override; see `override-classes-2026-12-03.md`). That changes S-a to 99 breaks (Skousen 67 / 32), generator break kept to 59 (41 / 18), no seam opened to 35 (29 / 6), and batch drops / evidence to 135 / 286. Every finding stands.

**One fact about every size.** No weight's *size* and no threshold has a literature basis. The wiki matrix says so (`boundary-decision-matrix.md` l.15: "No source supplies the weights or thresholds"), and Stan adopted the sizes only as starting points (w20). Where a row says *literature*, the literature grounds a direction or a concept, never the number.

---

## Findings the wiki should see first

1. **The 3-word floor has no basis.** Its citation, Nasselqvist-2015 p.130, counts Greek *syllables*, and its "3" is the low end of a *comma* (3–9 syllables, p.129). It is not a floor for a line. The floor is a hard bar, and the framework names "too short" only as a counterforce (F l.121). It blocks 30 override breaks, and Skousen sides with the override on 20 of them.
2. **S-a is taken where both judges join.** The largest class: the engine splits a clause seam the override joins on 100 breaks, and Skousen sides with the override 68 / 32. What takes the seam is constants with no source: the threshold of 5 (chosen), S-a's rank of 3 (chosen), and the oral pressure step of 2 at 6–13 words (m92's calibration on Stan's lines; the 13 is Claude's design).
3. **The generator's breaks ship unchecked.** seam_sim only splits, so a break the generator made under older rules is never tested. No ruling, decision or pending entry covers this. It is 62 override breaks (Skousen with the override 44 / 18).
4. **Several weights run against the sources they cite:**
   - the fronted *place* frame (+1) fires on its own, though Levinsohn says place should not count "independent of changes of cast or time";
   - the member-with-its-own-dependent (+1) cites Hoek p.363, which tests NP coordination, and Hoek's ex. (7) is counter-evidence;
   - BOFM-EP-1's −1 hits every *according to* seam, though its canon entry says "ground first … a REVIEW tiebreaker".
5. **The rules and the engine disagree in places:**
   - m119 is ruled, but `SEAM_M119` is off, so the live engine still joins *for / because* reason clauses (28 override breaks: Skousen with the override 26 / 2).
   - The motion-verb list (`SEAM_R7INF`) runs, though the canon retired it.
   - The `[ours]` *that / those / such* head cue is a hard bar, and the code adds *these* and *same*, which w47 does not name.
   - The backward-containment guard runs hard on a tendency grade.
6. **The constants have unit and attribution errors:**
   - R7_CAP (26) is its anchor's *total* words but is compared against *counted* words, so it sits 5 words looser than the anchor and 1 past the outer bound.
   - The purpose ceiling's calibrated 17 is not the default; the code falls back to 25.
   - `W57D_STRONG`'s 13 is credited to w40, which says no 13.
   - `JD_ONSET`'s comment says 13; the value is 14.
7. **The N=3 series cliff has literature for its direction.** Levelt-1989 p.386 says "three or more constituents of the same type … invites 'listing intonation'". The wiki's grounding audit (l.35) says "no ground". Only the pair-versus-three line itself is ours.
8. **Not recorded as a decision anywhere:** the Mosiah 2:26 "And I," clash, a63 against m105 / F l.26. The published edition carries a line the framework bars ("Never after a bare pronoun subject", F l.26), and the engine misses Stan's break before "am no better". It needs its own ID.

---

## A. Constants (`receipts-constants.md`)

| constant | S line | basis | where the number came from | override evidence (breaks; Skousen o / e; batch drop / evidence; hand-set) |
|---|---|---|---|---|
| `MIN_SIDE = 3` (the 3-word floor; a hard bar) | 59; 1847 | **none found**. The citation is checked and does not support it (Nasselqvist p.129–130 counts syllables). a18 uses the phrase for one class with no words of Stan's | d5681c9, unexplained | barred: a side under 3 words: 30; 20 / 10; 10 / 18; hand-set 1 (Alma 37:10, Skousen with Stan). Also feeds w48's all-or-none (3 breaks; 0 / 3 evidence) |
| `OUTER = 25` | 59; 183 | **literature + conversion**: Marschall-2024 p.147 L2, "Côla do not extend beyond 35 syllables"; adopted by w37 (Stan: "w37 - b") | 35 syllables → about 25 words is Claude's estimate (matrix l.47). Marschall's T1 uses 25 as a *syllable* figure on the same page | none directly |
| `THRESHOLD = 5` | 59 | **chosen**: "starting values [ours], to be fit on Stan's own lines" (S l.33–34) | d5681c9; no sweep recorded | the S-a class below (100; 68 / 32; 30 / 61), S-b (18; 10 / 8), below-threshold classes (about 30 breaks, mixed) |
| pressure bands: oral 0/**2**/3 at 6/13/25, silent 0/1/3 at 13/19/25 | 53–58, 182–188 | **calibration** (oral middle step, m92), **ruling** w40 (oral band governs: "our primary target audience as children/non-native english readers"), **literature** for the 6 (Chafe-1988 p.407), **chosen** for 13 and 19 | m92 swept 0/1/3, 0/2/3, 0/2/4 on Stan's lines (S l.51–52 comment, 4f9448c; no evidence file). 13 is Claude's design (seam.md l.145). 19: no record. The S l.29 docstring still says oral "1 to 13" | S-a (100; 68 / 32): the step of 2 at 6–13 words is what lets a 3-ranked S-a reach 5 |
| `RANK`: S-a 3, S-g 2, S-h 0 | 50 | **chosen** values. The order is from Levelt p.304, but w52 itself says Levelt's options are "not a ranking" | d5681c9; w52 (delegated) for S-h last | S-a (100), S-h (5 + 6 below threshold) |
| `JD_ONSET = 14` | 84 | **calibration** (witness): the 95th percentile of Skousen's 28,875 sense-line lengths (`length-scrutiny-2026-12-01.md` l.6), adopted as a ceiling by w36 (Stan: "w36 - b …") | w36 does not state the number. The S l.80–82 comment says 13 (stale) | S-a at a join-default site: 37; 11 / 26; **26 / 10**. Here Skousen sides with the engine; most are a13 drops |
| positive-sign need, 1 past `JD_ONSET`, else 2 | 2218 | **ruling** w36 (b), as written in Claude's option | Claude's option, ruled as written | as above |
| join-default weight −2 | 1968, 1974 | **chosen**. It only orders seams; the take / hold decision counts positive signs | d5681c9 | a21 hold: 28; 26 / 2; 2 / 24 |
| `W57D_STRONG = 13` | 2051 | **ruling names the concept** (w57 (d), "w57 - d"); **the number is mis-attributed**. The comment cites w40, which has no 13; it is the silent band's top, Claude's design | inert at default (`SEAM_W57D=0`) | none (inert) |
| `W57D_CEIL = 25` | 2052 | = OUTER; F l.157 | inert | none |
| `W57D_PURPOSE_CEIL` | 2053 | **calibration** on Stan's lines: 17 (`m119-purpose-ceiling-2026-12-03.md` l.17–19), under m119 (Stan: "let's follow the literature and split in a more nuanced fashion") | **the code default is 25, not 17**; 17 applies only when set. Conflicts with Stan's w57 remark that 18:12 and 18:26 "feel correctly fused" | inert at default |
| `R7_CAP = 26` | 133; 1742 | **calibration on one anchor, with mismatched units**: 26 is Mosiah 18:7's total words; the cap is compared against counted words (21 there) | ec20b4b | none directly |
| `A73_PEN = 4` | 2054 | **chosen**; the four a73 calibration verses pass at 4 | 2b7a325 | inert at default |
| `BC_REACH = 1` | 149 | **calibration** under w46 (a′) / m92 (4): reaches 1–3 swept; 1 is the largest that keeps must-find 2 Ne 7:4 | 560101a (commit message and the S l.2729 assertion only) | none classed |
| N=3 series cliff (+1 at ≥3 members); `PAIR_N` | 1417, 1898; 1426 | **literature for the direction** (Levelt p.386), **[ours] for the cliff** (w46). PAIR_N: **calibration** + ruling (m108, "m108 v2", N=6); off (0) | N=6 is the finest bound holding 18:25 (`m104-m106-sim-deltas` l.39) | S-b; series of three: 10; 8 / 2; 1 / 8. S-a / S-b series: 4 breaks; batch drop / evidence 2 / 2 |
| `depth > 12` recursion stop | 2168 | **none found** | — | — |
| `W48 = 2`, all-or-none −2 | 155, 1918 | **chosen** under w48 (delegated) | — | all-or-none: 3; 3 / 0; 0 / 3 |

## B. Weights (`receipts-weights.md`)

| weight | S line | basis (direction) | sizes | override evidence |
|---|---|---|---|---|
| bare coordinated word −3 `[ours m37 (c)/m39]` | 172, 1125 | **ruling** m37 (c), m39 (Stan: "we'll go w/your recs"), w46 (a′) narrowing it to lexicalized or given pairs; Scheppers p.30 / Chafe p.118 for the narrowed direction. **The detector does not implement w46's narrowing** (it tests "no dependents") | chosen | below threshold, [ours m37]: 3; 2 / 1; 1 / 2 |
| list member without its own phrase −2 `[tendency m84]` | 171, 1184–1192 | **ruling** m84 (Stan: "i want the ruling that loosens where line breaks can go") + Marschall T3(b) p.154 **by inference**. Marschall says when a phrase *is* a côlon; the −2 is the inverse. m84 is "not yet admitted" | chosen | 4; 1 / 3; 2 / 1 |
| inside a subject −2 `[ours m40]` (bar elsewhere) | 173, 1309–1321 | **ruling** m40 ("we'll go w/your recs on m39-m45"), m93 (delegated) for the −2 sites; no literature (GGA: "a collision for coordinated subjects") | chosen | barred m40: 1; hand-set 1 (Alma 12:17, Skousen with Stan) |
| appositive to a subject +1 `[tendency a63]` | 176, 1866 | **literature**: Quirk §17.68 pp.1303–04 (nonrestrictive appositives in "separate tone units"), checked; w46 made it a weight. The code does not test nonrestrictive | chosen | Mosiah 2:26 (finding 8) |
| new participant (D3a) +1 | 1868–1872 | **literature** (Zwaan p.179, checked) + matrix (w20) | chosen | 2 breaks, both evidence |
| fronted time frame (D3b) +1 | 1873–1884 | **literature**: Levinsohn §17.2.2, "it must be a point of departure", checked; w54 (delegated) | chosen | 1 (stan-rule) |
| fronted place frame +1 | 1885–1888 | **contradicted by its source**: Levinsohn §17.2.2, "should not normally be cited as supporting evidence independent of changes of cast or time"; the code fires on place alone (ca366ba, delegated) | chosen | none classed |
| *according to*: manner binds −1 `[ours BOFM-EP-1]` | 1893–1895 | **ruling: "ground first"** (w67 (a)); the canon says "a REVIEW tiebreaker" (C l.2329). The code applies −1 to every *according to* seam and never tells manner from source | chosen | inside the S-h classes (11) |
| series of three or more +1 `[ours]` | 1896–1899 | **literature for the direction** (Levelt p.386, checked); the cliff is ours (w46, w66 (5)) | chosen | 15 breaks, mostly evidence |
| series already broken +2; all or none −2 `[ours w48]` | 155, 1900–1918 | **ruling (delegated)** w48; Levelt p.386 for breaking every member, **none for the hold half** | chosen | all-or-none: 3; 0 / 3 |
| `SEAM_W48_PHRASE` (on) | 86, 1912–1916 | **witness-only**: Stan's 18:9 line, given as "just my reactions … data", not a ruling. The S l.1915 comment says "measured not adopted", yet it defaults on | — | in all-or-none |
| member with its own dependent +1 | 1919–1923 | **none**: Hoek p.363 (checked) tests NP coordination, and its ex. (7) cuts against the code; Chafe p.118 says "new idea", not "dependent". No ruling | chosen | 8 breaks (7 S-b + 1 S-a/S-b); batch drop / evidence 1 / 6; 1 stan-rule |
| D4 repeated opener / parallel member +1 / +2 | 1924–1933 | **literature** (Scheppers p.193, Levelt p.386) + **ruling** (w60 delegated; m47, "we'll go w/your recs on m46-m47"; m102 delegated) | chosen (the matrix calls them "Initial weight (Claude's proposal)") | 3 breaks, all evidence |
| D5 marker (yea / or rather) +1 | 1934–1936 | **ruling**: a1 (Approved); w67 lists the registry under Weights | chosen | 2; both a13 drops |
| interruption / resumption (S-c / S-f) +1 | 1937–1938 | **literature**: Levelt p.386, checked | chosen | 3, all evidence |
| new referent (*a / an*) +1 | 1939–1940 | **none**: no ruling, no citation. Lambrecht p.185 speaks of the clause, not the line | chosen | 1, evidence |
| relative describing a named noun (0) | 1941; 459–460 | **literature**: Hoek p.373, checked; "a name ⇒ describes" is [ours] (a70, delegated) | — | — |
| shared subject, own complement +1 `[tendency a67]` | 174, 1943–1948 | **literature**: Chafe p.118, verbatim, checked; "own complement" stands in for "new idea" [ours] | chosen | 1; drop |
| same subject continues (D6) −1 | 1949–1950 | **literature** (Givón-1983, the scale on p.17; p.13 not pinned) + matrix. Tension: F l.120 "One tail sign never joins" | chosen | — |
| pair under one auxiliary −1 (`SEAM_PAIR_MODAL`, m101) | 85, 548–579, 1889 | **ruling (delegated)** m101, from Stan's 18:10 line; Marschall p.153 "grouped by two", read as a reason to hold | chosen | — |
| docstring's complement −3 and common-noun relative −2 | S l.19–21 only | **not weights**: no version of `score()` subtracts them; the code bars these cases. **The docstring is stale** | — | — |

## C. Bars, seams and rules (`receipts-rules.md`)

| rule | file:line | basis | Stan's words | open question for w65 | override evidence |
|---|---|---|---|---|---|
| a21 join-default at a clause seam (*because, for, lest, insomuch, that … may*) | S 1951–1968 | **ruling-only** for reason clauses; **literature** for purpose (Givón-2001a p.346, checked). Ford-1993 pp.90, 102 (checked) are *against* joining reason clauses | "a21 - yes" (transcript l.1032); m119: "let's follow the literature and split in a more nuanced fashion" | m119 is ruled, but `SEAM_M119` is off; is *insomuch* still in scope (BOFM-R27 is a split default)? | a21 hold: 28; 26 / 2; 2 / 24; hand-set Mosiah 18:8 agrees with m119 |
| a21 as the long-line keep-reason (w57 (d)) | S 2037–2160 | **ruling-only** (w57 (d), w74 (b)); no detector has passed (purpose 56%) | "w57 - d", "w74 - b" | w74 is ruled; the inventory still calls it open | inert at default |
| `SEAM_R7INF` motion-verb list | S 129–134, 1664–1692 | **witness-only** (AV-gold 80% precision / 24% recall); the list's membership: **none found**; the canon retired the list (C l.619, F l.154) | none about the list | keep as an interim, or switch off until w74 passes? | in a21 hold |
| a36: a sentence-initial reason *For* joins a one-clause sentence before it (generator) | `bofm_decisions.py` 1134–1175 | **ruling-only**; Skousen starts a line at *For* in 5 of 5 such cases | "lets's do a" (transcript l.1531); the DLa entry carries none of his words | does m119 retire a36? | upstream of seam_sim; not classed |
| Mosiah 2:26 "And I,": a63 against m105 / F l.26 | S 176, 1294–1303, 2405 | **ruling-only on both sides, colliding**; Quirk §17.68 / §17.80(c) checked | a63: "a63 - a"; m117: "i do not think bare names can stand alone" | **not recorded as a decision**; needs its own ID | one verse |
| m37 (c): a bare verb never splits from the auxiliary it shares | S 1090–1109 | **ruling-only** per F l.73, but the wiki audit grades it GRAMMAR (Quirk §13.53, heading checked) | "for m36/37 we'll go w/your recs" | which basis is it? the code tags it [grammar] | 1; drop |
| m100: the obligatory PP bar and `PREP_VERBS` | S 191–207, 1213 | the bar: grammar (w46). **The list's contents: none found** ([ours]); *say, give, pray, look, eat, drink* sit beside *put, set* | none (m91 delegation) | cite Quirk ch.16 for membership? | 1; evidence |
| m99: a shared postmodifier on the last member is held and listed | S 1215–1224 | **ruling-only** (delegated) | none | is holding (not breaking) Stan's default or Claude's? | 2; both evidence |
| w47: *that*-relative bar; `[ours]` *that / those / such* head bar; a70 reader; a48 | S 1251–1291 | *that*-relative: **literature** (Quirk §17.22, §17.28, checked). *those / such*: **ruling-only, [ours]**, a hard bar; the code adds *these* and *same* | w47: delegation only; a48: "a48 - approved per your rec" | under w65 an [ours] cue should be a weight | that-relative: 7; all evidence. *those / such* head: hand-set 1 (Alma 37:14, Skousen with Stan) |
| m80 (vii): an aside broken off before is licensed after | S 2230–2256 | **ruling-only** ("order of work approved") | — | F l.227 and l.240 (the inventory said "not found") | — |
| backward containment guard (m86 / m90 / w46) | S 148–149, 528, 2303 | **ruling-only**, [ours]; the audit grades it a tendency but it runs hard | m86: "grammar and syntax should absolutely remain on the matrix and can't be broken; my fear is we were claiming breaks were ungrammatical…" | is a tendency allowed to run as a guard? | — |
| w50 *save / except*; w51 distributive absolute | S 1039–1069, 723 | **literature** (Quirk §9.58, §15.44, §15.60, checked); w51 is Claude's analysis | delegation only | `repair_save_clause` is not gold-scored | — |
| w54 `repair_frame_time`; w60 supplementive participle | S 749–768; 793–840, 1140 | **literature** (Levinsohn; Quirk §15.60–61, checked); the computable tests are [ours] | delegation; Stan on 18:21: "you're missing how structures and even specific words clue us in to seams" | the repair is not gold-scored | undecided participle: 5 breaks; batch drop / evidence 1 / 3; hand-set Mosiah 27:35 (Skousen with Stan) |
| S-h adjunct-phrase seam (w52); *even*-phrase S-c (w53) | S 286–340 | S-h: **literature** for the break option (Levelt pp.304, 385; Marschall p.154; Scheppers p.198, checked); rank [ours]. w53: **ruling-only**, fitted to one mark of Stan's | Stan's reactions quoted in DLw l.66–67 | — | S-h taken 5; below threshold 6 |
| m84 switches (`SEAM_M84_*`) | S 62–64, 1170–1192 | **none found** for the three switches (undecided; "not yet admitted") | "i want the ruling that loosens where line breaks can go" | the live defaults have no basis | in the m84 weight row |
| m117: a bare name in apposition to a subject never ends a line (gated off) | S 395–400, 851; P 109 | **ruling-only**, held against the literature (Quirk §17.68); witness: Skousen runs on in 158 of 159 | "i do not think bare names can stand alone…" | flip gated on 6 held verses | — |
| **the generator's own breaks, kept unchecked** | S l.6–7 docstring | **none found**: an architecture choice inside w37 (b), in no decision entry | — | should seam_sim test every break, not only the ones it makes? `generator-breaks-vs-grammar-bars-2026-12-03.md`: 1,613 boundaries with no seam, 1,759 bar-refused | taken: no seam: 62; 44 / 18; 15 / 39; hand-set 1 (Mosiah 18:8, Skousen with the engine) |
| **the seam inventory (what seams exist)** | P 80–183; S 286–404 | F step 1 (S-a … S-h); the wiki already graded the BOFM-R and m104 / m105 parts | — | which seam types are missing? | **no seam opened: 40; 33 / 7; 6 / 30; hand-set 3** (Alma 12:15, 12:21, Mosiah 18:8) |
| speech-frame and complement bars (BOFM-R17 → guard, w71 (b)) | S 1084–1087, 1209–1244 | graded (BOFM-R canon); listed for the evidence only | — | SEAM_QUOTE v3 narrows it | speech frame: 15; 11 / 4; 4 / 10; complement: 10; 8 / 2; 2 / 7; hand-set Alma 32:17 (both, Skousen with Stan) |

## Stale items found on the way (no basis question; listed for the record)

- **Inventory** `engine-canon-conformance-2026-12-03.md`:
  - its S line numbers run about 87–90 low;
  - it lists w74 as open (it is ruled, DLw l.86);
  - it says m80's framework line is not found (F l.227, l.240);
  - its C1 accepts the Nasselqvist citation unchecked;
  - it has no row for `W57D_PURPOSE_CEIL`;
  - it misses R7_CAP's unit mismatch.
- **seam_sim comments:**
  - S l.29 docstring: the oral band is "1 to 13", but the code has 2;
  - S l.19–21 docstring: lists the −3 / −2 counterforces that are not weights;
  - S l.80–82: says the onset is "past 13 words", but the value is 14;
  - S l.2051: credits 13 to w40;
  - S l.1915: says W48_PHRASE was "measured not adopted", but it is on.
- **wiki** `guard-grounding-audit.md` l.35: "N = 3+ cliff … no ground". Levelt p.386 grounds its direction.

These comment and inventory fixes wait until the wiki grades this list, so that one commit can correct them together.
