# w65 basis column — group B: the WEIGHTS in `seam_sim.py` `score()` / `grammar_bar()`

Read-only research, 2026-12-03. No repo file edited.

**Sources (all read this session).**
- S = `C:\Users\bibleman\repos\readers-bofm\5-machinery\scripts\seam_sim.py` (`score()` is now l.1843–1974; `grammar_bar()` appends weights at l.1126, 1190–1192, 1321)
- F = `C:\Users\bibleman\repos\atu-method\1-method\framework.md` (step 3 is l.80–127)
- C = `C:\Users\bibleman\repos\readers-bofm\1-method\colometry-canon.md`
- DLa / DLm / DLw = the three Decision-Logs; RL = `atu-method\Rulings.md`
- MX = `atu-nlp-wiki\wiki\boundary-decision-matrix.md`; SM = `atu-nlp-wiki\wiki\seam.md`; GGA = `atu-nlp-wiki\wiki\guard-grounding-audit.md`
- INV = `readers-bofm\2-evidence\engine-canon-conformance-2026-12-03.md`. **Its S line numbers are stale by about +87** (for example it gives a63 at S 1779–1780; it is now S 1866–1867).

**One standing fact about every size.** MX l.15: "No source supplies the weights or thresholds, and none compares one dimension's strength with another's." MX l.145: "*Claude's design: the rule, thresholds and weights are Claude's proposals. The literature supplies the dimensions and their directions.*" S l.33: "The weights, the curve and the threshold are starting values [ours], to be fit on Stan's own lines". Stan adopted that framing in w20 (DLw l.34: "your open items are approved w/your recommendations" … "Weights and thresholds are calibration starting points"). So **no weight's size (−3 / −2 / −1 / +1 / +2) has a literature basis**; at most a direction does. The table says "size: none" only where that is the whole story.

## Table

| weight (value) | file:line | tag | basis type | source / ruling | verbatim quote (with file:line) | literature page checked? |
|---|---|---|---|---|---|---|
| a bare coordinated word (−3) | S 172 (W), 1090 (detector), 1125–1126 (applied), 1835–1840 (`is_bare`) | `[ours m37 (c)/m39]` | **ruling** + **literature for the narrowed direction only**. The `[ours]` tag carries rulings (m37, m39, w46). | m37 (c) (Stan, at m36: "for m36/37 we'll go w/your recs"); m39 (Stan: "we'll go w/your recs on m39-m45"); w46 (a′) (Stan: "w46: a′") narrowed it to lexicalized or given pairs. Lit: Scheppers-2011 p.30; Chafe-1994 pp.118–19 | DLm l.50 m37: "(c) a bare coordinated verb sharing subject and mood is a tail in every corpus (Mark 5:23)". DLm l.53 m39: "a bare coordinated verb that names the same event or its result joins". DLw l.60 w46: "OURS rules stay as rulings tagged [ours] … the m39 same-event test (narrowed to lexicalized or given pairs)". Scheppers p.30: "short lexicalized parallel structures like `slow but dependable' regularly occur within a single IU". **Gap:** the detector (S 1090, 1840) tests "no dependents", not "lexicalized or given"; the w46 narrowing is not implemented. **Contrary in the same source:** Scheppers p.30 (Croft): "a coordinated or otherwise complex GU is almost always broken into several IUs". Size −3: none. | yes: Scheppers p.30 (printed header "30 The Colon Hypothesis"); Chafe p.119 ex. (38) |
| a list member without its own phrase (−2) | S 171 (W), 1184–1192 | `[tendency m84]` | **ruling** + **literature (direction by inference)** | m84 (Stan: "for m84, i want the ruling that loosens where line breaks can go; it is clear to me that there are too many 'not reflecting atus/atu parts'"); graded TENDENCY in GGA l.50; Marschall-2024 T3(b) p.154 | S 171: `"m84": -2, # TENDENCY: Marschall T3(b) p.154 "they tend to correspond to ... qualified by at least one dependent"`. Marschall p.154: "T3(b): When côla do not encompass a single clause, they tend to correspond to either a) a combination of two clauses, or b) a nominal or prepositional phrase which is qualified by at least one dependent." **Notes:** (1) Marschall states when a phrase IS a côlon; the −2 against a member WITHOUT a dependent is the inverse, an inference. (2) Marschall p.153 also admits phrases "grouped by two" and "associated with a pronoun". (3) Chafe p.118 ex. (36) puts bare conjuncts "Gallbladder and, / … heart trouble and, / … back problems." each in its own unit, against this direction. (4) DLm l.86 m84: "**Not yet admitted:** the m81 gate still holds", yet the engine runs the weight. Size −2: none. | yes: Marschall pp.153–54 |
| inside a subject (−2, at m93's sites only) | S 173 (W), 1309–1321 | `[ours m40]` | **ruling** (`[ours]` carries rulings) | m40 (Stan, at m39: "we'll go w/your recs on m39-m45"); w46 (a′) tagged it `[ours]`; m93, decided by Claude under Stan's delegation, made it −2 at three sites | DLm l.54 m40: "never inside a subject whose verb is still to come." DLm l.105 m93 (delegation, Stan: "better, more granular line splits. Mosiah 18 is my random sampling passage … Make the correct decisions on anything open on your side (including m90) … and proceed."): "It becomes the w46 weight (−2) at an apposition, at a relative wiki w47 classes as describing, and between the members of a series of three or more (w48)." GGA l.48: "OURS; a collision for coordinated subjects". F l.74, l.104. Literature: none for the bar; GGA cites Croft via Scheppers p.30 "conjoined subject NPs are often non-final" as a **collision**. Size −2: none. | Scheppers p.30 read: yes (the collision line is there) |
| an appositive to a subject (+1) | S 176 (W), 1865–1867 | `[tendency a63]` | **literature** (direction) + **ruling** (weight status) | Quirk-1985 §17.68 pp.1303–04; w46 (a′) ("w46: a′") made it a weight; a63 (Stan: "a63 - a") is about the m40 exemption, not this +1 | S 176: `# TENDENCY: Quirk §17.68 pp.1303-04, nonrestrictive appositives in "separate tone units"`. Quirk §17.68: "The appositives in nonrestrictive apposition are in separate information units (cf 18.3f). This fact is indicated, in speech, by their inclusion in separate tone units". DLa l.69 a63: "**(a): keep a20 as a named exception to m40** (Stan: *"a63 - a"*)". DLa l.73 a67: "Also from w46: a63's appositive subject gets a weight toward its own unit". **Note:** the code does not test restrictive vs nonrestrictive; Quirk's claim is for nonrestrictive only. Size +1: none. | yes: §17.68, page break 1303→1304 seen |
| a new participant as subject (D3a, +1) | S 1868–1872 | none in reason string ("new participant (D3a)") | **literature (direction) + ruling (matrix as starting point)** | MX D3 row (l.57); w20 (Stan: "your open items are approved w/your recommendations"); m43 (camera angle may activate); camera angle is Stan's seed (MX l.13). Lit: Zwaan-1998 p.179; Levinsohn-2000 ch.1 | MX l.57 grounding: "processing load "varies as a function of the number of situational indexes shared"; discontinuities add"; weight column "**+1 each**". Zwaan p.179 text found on disk: "…hension varies as a function of the number of situational indexes" / "and causal discontinuities have additive effects". DLm l.56 m43: "camera angle may *activate* a licensed, guarded break a join-default holds (m27)". F l.89. Size +1: MX's "Initial weight (Claude's proposal)". | Zwaan p.179: yes (phrase on the page headed 179). Levinsohn ch.1 not checked |
| a fronted time frame (D3b, +1) | S 1873–1884 | none ("fronted time frame (D3b)") | **literature** + **ruling** (w54, delegated) | Levinsohn-2000 §17.2.2 / §2.2; w54 decided by Claude under Stan's delegation | Levinsohn-2000.txt l.20155: "For a temporal change to be supporting evidence for a boundary, reference to it must therefore be initial; i.e., it must be a point of departure." Levinsohn l.662 (Chafe quoted): "sets a spatial, temporal or individual domain within which the main predication holds." DLw l.68 w54: "D3(b) scores the break before a fronted time frame, never the break between the frame and the clause it opens." MX l.255 fn m50: "Levinsohn writes about paragraph-level boundaries; its use at the line is Claude's proposal." Size +1: none. | yes (Levinsohn is a .txt; section, not page) |
| a fronted place frame (+1) | S 1885–1888 | none ("fronted place frame (D3b, ca366ba)") | **contradicted by its own literature**; framework edit ca366ba (m100, delegated) | F l.89 "a discontinuity of place scores the same way"; atu-method ca366ba | ca366ba message: "a point of departure is a fronted time OR place frame, per the wiki's reading of w54". **Against:** Levinsohn-2000.txt l.20156: "such changes should not normally be cited as supporting evidence independent of changes of cast or time". MX l.57 D3(b): "or a new place that comes with a new cast or time". The code scores the place frame alone (an `elif` with no cast or time test). Size +1: none. | yes: Levinsohn §17.2.2 |
| *according to*: manner binds (−1) | S 1893–1895 | `[ours BOFM-EP-1]` | **ruling: "ground first"** (no basis yet; the canon says a REVIEW tiebreaker) | w52 (delegated) made EP-1 the S-h weight; w67 (Stan: "w67 - a") put BOFM-EP-1 under "Ground first" | C l.2329: "**Force:** ground first (atu-nlp-wiki w67 (a), Stan 2026-12-03). It needs a source that separates the standard reading of *according to* from the warrant reading; until then it stays a REVIEW tiebreaker." C l.2333–34: manner → MERGE; source / authority → SPLIT. DLw l.66 w52: "BOFM-EP-1 (manner vs source *according to*) becomes the weight on an S-h seam, not a merge rule over it." **Gap:** the code puts −1 on **every** S-h *according to* seam; it never tells manner from source, so it also pushes against the canon's SPLIT case. Literature: none. | n/a (no source cited) |
| a series of three or more (+1) | S 1896–1899 (value from `d4w(t, False)`, S 1420–1423) | `[ours]` (w46) | **literature for "3+ invites a break"; `[ours]` for the cliff (2 does not)**; ruling w46 / w66 (5) | Levelt-1989 p.386 (cited for D4 (ii) by w60 and F l.90; not cited in the code); w46 ("w46: a′") lists "the N=3+ cliff" as OURS; w66 (5) (Stan: "for w66, we'll go w/your recs"): "the N≥3 cliff survives only as w46's weight" | Levelt p.386: "the succession of three or more constituents of the same type (the barbecue, the charcoal, and the icebox), which invites "listing intonation"--i.e., one intonational phrase per constituent." GGA l.35: "N = 3+ cliff \| OURS \| searched "three or more" + coordinate/conjoin/clause … no ground". GGA predates w60, which does cite Levelt p.386 for the series. Levelt says nothing about pairs, so the cliff itself stays `[ours]`. Size +1: none. | yes: p.386 (header "Chapter 10 \| 386") |
| a series already broken (+2) | S 155 (`W48 = 2`), 1900–1901 | `[ours w48]` | **ruling (delegated) + literature for direction**; size none | w48, decided by Claude under Stan's delegation; Levelt p.386 | DLw l.62 w48: "once a series of three or more is broken at all, the weight goes to breaking every member alike (Levelt-1989 p.386, listing intonation, "one intonational phrase per constituent"). The all-or-none reading is [ours], a weight under w46 to be tuned in the simulation." The +2 is not in w48; it is the code's constant. | yes: Levelt p.386 |
| all or none (−2) | S 1902–1918; `SEAM_W48_PHRASE` S 86, 1912–1916 | `[ours w48]` | **ruling (delegated)**; no literature for the hold direction | w48 (as above). Levelt supports breaking each member, not holding the whole series | DLw l.62, as above. S 1902–1904: "A member that cannot stand as a line (under 3 words: "and redemption,") holds the whole series". Size −2: none. | Levelt p.386 read; it does not state the hold half |
| a member with its own dependent (+1) | S 1919–1923 | **none** (reason string "member with its own dependent") | **literature cited, but it does not state the code's criterion; a candidate ruling basis not cited** | Code comment: Hoek-2018 p.363; Chafe-1994 p.118. Candidate: F l.97 "heavy parallel members (m40)", a TENDENCY weight under w46 (GGA l.32 grounds it on Chafe p.118 and Croft via Scheppers p.30) | S 1919–1920: "a member with a dependent of its own carries a separate idea unit (Hoek-2018 p.363; Chafe-1994 p.118)". **Hoek p.363:** "coordinated structures within a single phrase cannot be segmented"; ex. (9) is "two separate idea units" because the objects "are, arguably, not coordinated within a single noun phrase". The test is NP coordination, not "own dependent". Hoek's ex. (7) "[the Commissioner] and [other colleagues who are here tonight.]" is marked **#** (bad) even though its last member has its own dependent: **counter-evidence**. **Chafe p.118:** "whenever the conjuncts do express separate new ideas, we find them in separate intonation units". His ex. (36) members are bare nouns, so "own dependent" as the stand-in for "new idea" is ours. INV l.234 says "none found". Size +1: none. | **yes, both.** Hoek p.363 says something narrower and partly contrary. Chafe p.118 is verbatim as cited, but the criterion is new idea, not dependent |
| D4: repeated opener / parallel member (+1, or +2 on a pair in a heightened span); D4 (ii) series (+1) | S 1924–1933; `d4w` S 1420–1423; `D4_REGISTER` S 93 | none in reason strings | **literature (direction) + ruling** | w60 (delegated); m47 (Stan, at m46: "we'll go w/your recs on m46-m47"); w7 (Claude's proposal (d), ruled by Stan); m102 (delegated: +2 on pairs only) | F l.90: "a parallel member (D4), on two grounds (w60): (i) a pair … (Scheppers-2011 p.193, "a parallel structure in itself concerns at least two cola" …); (ii) a series of three or more of the same type, coordinated or not (Levelt-1989 p.386)… D4 counts in any register and is weighted by register (m47, w37)." MX l.58 weight: "**+1** in narration of events; **+2** in a heightened passage (w7, m47, w37)", in the column "Initial weight (Claude's proposal)". DLm l.114 m102: "The D4 register weight of +2 applies to pairs (D4 (i)) only; a series stays at +1 under w48". Sizes +1 / +2: Claude's proposals. | Levelt p.386: yes. Scheppers p.193 found by grep but its page not confirmed |
| D5 registry marker, *yea* / *or rather* (+1) | S 1934–1936 | none ("marker (D5)") | **ruling** | a1 (Approved: a *yea*-type amplifier "starts a new line"); w67 (Stan: "w67 - a") lists "the §2.2 marker registry" under Weights; m86 ("§2.2's registry becomes the D5 motivation's closed list") | DLa l.14 a1: "**Approved:** a *yea*-type amplifier — a phrase with no verb of its own that restates or intensifies the line before — starts a new line." DLm l.95 m86: "§2.2's registry becomes the D5 motivation's closed list". MX l.59 grounding cites Passonneau-1997 p.119 (cue phrases treated individually), which supports a per-word registry, not the break. Size +1: MX proposal. | Passonneau on disk; page not checked |
| an interruption or its resumption, S-c / S-f (+1) | S 1937–1938 | none ("interruption") | **literature** | Levelt-1989 p.386 (and p.308 via SM fn s8); F l.92 | Levelt p.386: "Chapter 8 above mentioned the boundaries of parentheticals, tag questions, non-restrictive relative clauses as attractors of intonational breaks." SM l.129 gives this motivation "none" in the matrix column, but MX l.149 lists "an S-c interruption" at 5c. Size +1: none. | yes: p.386. p.308 not checked |
| a new referent introduced by *a / an* (+1) | S 1939–1940 | none ("new referent") | **literature for the idea (not cited in code or framework); the *a/an* detector is ours** | F l.93 "a new referent." (no citation); MX l.149 lists it at 5c with no grounding; SM l.131 "Information load" cites Lambrecht-1994 p.185 and maps it to "none" in the matrix | Lambrecht p.185: "a simple pragmatic maxim: "Do not introduce a referent and talk about it in the same clause."" That is about the clause (presentational and detached NPs), not about a break before any *a/an* in the second line's first four words. No ruling found. Size +1: none. | yes: Lambrecht p.185 (header "Implications for syntactic theory 185") |
| a relative describing a named noun (0) | S 1941–1942 (label only); docstring S 20–21; `_named` S 459–460 | none / `[ours]` at S 460 | **literature (direction) + ruling (delegated)**. The 0 is a label: the effect comes from lifting the `[undecided]` bar | Hoek-2018 p.373; a70 (Claude under Stan's delegation: "better, more granular line splits"); m45 (ii) for "a name ⇒ describes", `[ours]` at S 460 | S 20–21: "a relative on a name 0 (non-restrictive, Hoek-2018 p.373)". Hoek p.373: "non-restrictive relative clauses do not seem integral to the conceptualization of referents, and have traditionally been regarded as discourse segments." DLa l.77 a70: "Only where both answer *describes* does the clause become a seam, weighted like a relative on a name (0)." The step from "a name" to "non-restrictive" is `[ours]` (S 459–460: "(m45 (ii); Hoek-2018 p.373) [ours]"). | **yes:** Hoek p.373 says what the docstring claims |
| shared subject with its own complement (+1) | S 174–175 (W), 1943–1948 | `[tendency a67]` | **literature + ruling**; the proxy is `[ours]` | a67 via w46 (a′) (Stan: "w46: a′"); Chafe-1994 p.118 | S 174–175: `# TENDENCY: Chafe-1994 p.118 "whenever the conjuncts do express separate new ideas, we find them in separate intonation units"; "own complement" stands in for "new idea" [ours]`. Chafe p.118: "It is interesting to observe, therefore, that whenever the conjuncts do express separate new ideas, we find them in separate intonation units." **The quote is verbatim.** DLa l.73 a67: "In `seam_sim.py`, "its own complement" stands in for "a new idea" [ours]." Size +1: none. | **yes:** p.118 (page header "118 FLOW") |
| the same subject continues (D6, −1) | S 1949–1950 | none ("same subject continues (D6 -1)") | **literature (direction) + ruling (matrix as starting point)** | MX D6 row (l.60), w20; Givón-1983 pp.13, 17 | MX l.60: "zero anaphora and unstressed pronouns sit at the "most continuous" end of Givón's scale; distance 1 is "maximally continuous"", weight "**−1**" (Claude's proposal). Givón text found on disk: "is thus 1 clause, which is maximally continuous" and "(10) most continuous/accessible topic". **Tension:** F l.120: "One tail sign never joins (w20 matrix; m88)". D6 alone subtracts here; at a sub-clausal seam that can hold a break on one sign. Size −1: none. | Givón: phrases found (scale (10) under header "INTRODUCTION 17"); the p.13 page not pinned |
| a complement, ccomp or *that* + clause under say / know (−3); a relative on a common noun (−2) | docstring only, S 19–21 | none | **not a weight at all: the docstring is stale** | — | S 19–21: "counterforces binding: a complement … -3; a relative clause on a common noun or pronoun (may be restrictive) -2". No `sc -= 3` and no complement or relative subtraction exists in `score()` (grep receipts below; also absent from the five earliest versions of S, back to d5681c9). The code bars these instead: S 1209–1212 ("[grammar] a complement is cut from what requires it"), S 1244–1246, S 1289–1290 ("[undecided] a relative may define its noun …"). Basis for the bars is outside this group (w46: "a verb with its required complement, a restrictive relative with its head" stay GRAMMAR). | n/a |
| `SEAM_PAIR_MODAL`: pair under one auxiliary (−1) | S 85 (default "1"), 548–579, 1889–1892 | `[m101 rev 2]` (F l.101–105 lists it under "Weights tagged `[ours]`") | **ruling (delegated) + literature for "grouped by two"** | m101, decided by Claude under Stan's delegation, from Stan's own 18:10 line; Marschall-2024 p.153 | DLm l.113 m101: "Stan wants Mosiah 18:10 "that ye will serve him and keep his commandments" kept on one line … a step-3 `[ours]` weight of −1 … grounded in Marschall 2024, 153, "grouped by two"." Marschall p.153: "or grouped by two (the last côlon in example 5). It seems that these characteristics invest such phrases with enough semantico-syntactic independence to allow them to stand on their own as côla." **Note:** in Marschall, "grouped by two" is a reason two phrases can together STAND as a côlon. Using it to hold two verbs together is a fair reading but ours. F l.116: "The weight reports only after its calibration passes." readers-bofm 2080418 says "on by default behind its passing calibration gate" (not re-run here). Size −1: none. | yes: Marschall p.153 |
| `SEAM_W48_PHRASE`: all-or-none counts a member with no phrase of its own | S 86 (default "1"), 1912–1916 | `[ours w48]` (inherits) | **witness-only**: Stan's own 18:9 line, given as calibration data, not a ruling | w48 (delegated); Open-Work l.54–58 | S 86: "(wiki: within w48; Stan 18:9)". Open-Work l.55–58: Stan: *"just my reactions; i don't want to swat flies; i want you to have some data to feed into criteria/weights"* … "w48 all-or-none counts a member with no phrase of its own, `SEAM_W48_PHRASE`, -77 lines book-wide". **Stale comment:** S 1915: "(atu-method on eb4dec1, measured not adopted)", yet the default is "1" (also INV l.141, l.283). | n/a |

### Weights tagged `[ours]`, and whether a ruling stands behind each
- **bare −3** `[ours m37 (c)/m39]`: yes, m37 (c), m39 and w46. Stan's words are only "we'll go w/your recs". The w46 narrowing ("lexicalized or given pairs") is not implemented in the detector.
- **m40 −2** `[ours m40]`: yes, m40 and w46, plus m93 (delegated) for the −2 sites.
- **BOFM-EP-1 −1** `[ours BOFM-EP-1]`: the ruling w67 classes it **"ground first"**. Its own canon entry says it "stays a REVIEW tiebreaker", and the code runs it as a blanket −1.
- **series of three or more +1** `[ours]`: yes, w46 and w66 (5). Its direction has literature (Levelt p.386, via w60); only the 2-vs-3 cliff is ungrounded.
- **series already broken +2** `[ours w48]`: w48 (delegated, not Stan's own words). Direction from Levelt p.386; the +2 is the code's constant.
- **all or none −2** `[ours w48]`: w48 (delegated). No literature for the hold half.
- **SEAM_PAIR_MODAL −1** (`[ours]` per F l.101–105): m101 (delegated). Its literature is Marschall p.153 as read by us.
- **SEAM_W48_PHRASE** (`[ours w48]`): no ruling of its own, only Stan's 18:9 line as calibration data.
- `[ours]` proxies inside non-`[ours]` weights: a67's "own complement" stands in for "new idea"; `_named`'s "a name ⇒ describes" (S 460).

### Weights with no basis beyond `[ours]`, or with none at all
1. **member with its own dependent (+1)**: no tag and no ruling. Hoek p.363 is cited but states a different criterion, and its ex. (7) cuts against the code. Chafe p.118 states "new idea", not "dependent". The nearest ruling, F l.97 "heavy parallel members (m40)", is not cited by the code.
2. **new referent via *a / an* (+1)**: no ruling and no citation in the code or framework. Lambrecht p.185 is on disk but speaks of the clause, not the line.
3. **BOFM-EP-1 (−1)**: "ground first", with no source.
4. **fronted place frame (+1)**: only the delegated ca366ba edit; Levinsohn, the cited source, says the opposite unless cast or time also change.
5. **all or none (−2)**, **W48 = +2**, and **SEAM_W48_PHRASE**: `[ours]` under a delegated w48 (Stan's 18:9 line is data, not a ruling).
6. **every size** (−3, −2, −1, +1, +2): Claude's proposals per MX l.15 and l.145, adopted as starting points in w20.

---

## Receipts

### find_reference.py output (`python C:\Users\bibleman\repos\atu-method\5-machinery\scripts\find_reference.py <regex>`)
Every run printed this header:
```
shelves: 21 searched · 4328 files
calibration — must pass before this tool may report
  [PASS] 'blass|bdf' found=True (want True)
  [PASS] 'quirk' found=True (want True)
  [PASS] 'zz-phantom-grammar-zz' found=False (want False)
```
Hoek:
```
       2.5 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Hoek-2018.pdf
       0.6 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Hoek-2018a.pdf
       0.6 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Hoek-2019.pdf
       (+ copies in Downloads, Dropbox atu-nlp-wiki-raw, Zotero GB33C9AD / RATBSNRZ / ZXH24DRA)
```
Chafe:
```
      16.0 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Chafe-1994-complete.pdf
       2.9 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Chafe-1988.pdf
       2.0 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Chafe-1984.pdf
       2.1 MB  C:\Users\bibleman\work\segment-criticism-wiki\raw\Chafe-1994.pdf
      16.0 MB  C:\Users\bibleman\Dropbox\03-Biblical_Studies\Greek\discourse\Chafe-Discourse-Consciousness-and-Time.pdf
       (+ copies)
```
Marschall: `14.5 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Marschall-2024.pdf` (+ 2020, 2020a, copies)
Scheppers: `7.4 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Scheppers-2011.pdf` (+ copies)
Quirk: `196.8 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Quirk-1985.pdf` (+ copies)
Levinsohn: `0.9 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Levinsohn-2000.txt`
Levelt: `134.7 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Levelt-1989.pdf` (+ copies)
Passonneau: `2.6 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Passonneau-1997.pdf` (+ copies)
Givon-1983: `3.9 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Givon-1983.pdf` (+ copies)
Zwaan: `2.4 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Zwaan-1998.pdf` (+ copies)
Lambrecht: `21.2 MB  C:\Users\bibleman\work\atu-nlp-wiki\raw\Lambrecht-1994.pdf` (+ copies)

The text was extracted with `pdftotext -layout` into this scratchpad folder (hoek.txt, chafe.txt, marschall.txt, scheppers.txt, levelt.txt, quirk_part.txt [PDF pp.1300–1340], lambrecht.txt, zwaan.txt, givon.txt).

### Hoek-2018 p.363 (hoek.txt l.294–334)
```
Segmenting discourse  363
correspond to a unit of thought. Fragment (6), for instance, expresses only one
unit of thought, even though it contains a compound subject. ...
(7) # [I want to thank the rapporteur,] [the Commissioner] and [other colleagues
       who are here tonight.] {ep-97-11-18}
It seems therefore necessary to also include a rule resembling Pander Maat's
(2002) or Wolf and Gibson's (2005) in order to prevent segmentation of coordi-
nated structures within a single phrase. By adding this, we exclude segmenta-
tion of for instance coordinated nouns, as in (7), or coordinated verbs, as
in (8). ...
(9) [I want to congratulate Mrs van den Burg for an enormously well done job]
       and [the Commissioner for introducing this directive.] {ep-02-11-20}
The fragment in (9) contains two direct objects, but they are, arguably, not
coordinated within a single noun phrase. This results in the segmentation
indicated in (9). Unlike (7) or (8), (9) appears to contain two separate idea
units, ...
```
### Hoek-2018 p.373 (hoek.txt l.751–757)
```
       Segmenting discourse                                    373
conceptually complete another clause, but rather a noun phrase, or referent. In
contrast with restrictive relative clauses, non-restrictive relative clauses do not
seem integral to the conceptualization of referents, and have traditionally been
regarded as discourse segments.
```
### Chafe-1994 p.118 (chafe.txt l.5535–5568) and p.119 (l.5580–5587)
```
118 FLOW
...
                                      Conjoining
Another construction that offers a potential for combining separate new
ideas within a single intonation unit is that in which two or more referents,
events, or states are conjoined with and, or, or but. It is interesting to
observe, therefore, that whenever the conjuncts do express separate new
ideas, we find them in separate intonation units. In the follOwing example
the speaker was listing some medical problems:
(36) a Gallbladder and,
      b ... heart trouble and,
      c ... back problems.
...
                                                    THE ONE NEW IDEA CONSTRAINT 119
(38) kitchen and dining room
      hands and knees
     John and Mary (a known couple)
```
### Marschall-2024 pp.153–154 (marschall.txt l.7652–7706)
```
2. Identifying Côla and Commata  153
... We may note that the phrases-côla mentioned above are either quali-
fied by dependents (...), associated with a pronoun (...), or grouped by two
(the last côlon in example 5). It seems that these characteristics invest such
phrases with enough semantico-syntactic independence to allow them to stand
on their own as côla.
...
154        Chapter 3: Towards a Method of Colometric Analysis
T3(b): When côla do not encompass a single clause, they tend to correspond to
either a) a combination of two clauses, or b) a nominal or prepositional phrase
which is qualified by at least one dependent.
```
### Scheppers-2011 p.30 (scheppers.txt l.2147–2170)
```
30 The Colon Hypothesis
       (a) parallelism (Croft 1995, 850-856)
               What Croft calls `the parallelism constraint' consists in the claim that coordinate
               structures cannot appear within the same IU ... a coordinated or otherwise complex GU is
               almost always broken into several IUs, whatever the syntactic status of a constituent
               (from NP to sentence). ...
                - the parallel structure is always GU-final; one major exception can be noted:
                      conjoined subject NPs are often non-final;
               ...
               short lexicalized parallel structures like `slow but dependable' regularly occur within
               a single IU (see also Chafe 1994, 110-119).
```
### Quirk-1985 §17.68 (quirk_part.txt l.1633–1645)
```
17.68  Nonrestrictive and restrictive apposition
       Apposition may be nonrestrictive or restrictive {cf 1 7.3#). So far, all our
       examples have shown nonrestrictive apposition. The appositives in nonre-
       strictive apposition are in separate information units (c/18.3^). This fact is
       indicated, in speech, by their inclusion in separate tone units (c/App 11.16^);
      1 304 The noun phrase
      in writing, by their separation by commas or heavier punctuation.
```
### Levelt-1989 p.386 (levelt.txt l.19174 header "Chapter 10 | 386"; l.19208–19217)
```
       8 above mentioned the boundaries of parentheticals, tag questions, non-
        restrictive relative clauses as attractors of intonational breaks. They are all .
       sentential constituents. Another syntactic factor discussed in chapter 8 is
        the succession of three or more constituents of the same type (the barbecue,
        the charcoal, and the icebox), which invites "`listing intonation''--1.e., one
       intonational phrase per constituent.
```
### Levinsohn-2000.txt
```
l.662: Thus, Chafe (1976:50) says that such a constituent "sets a spatial, temporal or individual domain within which the main predication holds."
l.20155: ... For a temporal change to be supporting evidence for a boundary, reference to it must therefore be initial; i.e., it must be a point of departure.
l.20156: ... In other words, whereas changes of location may coincide with the presence of a boundary, such changes should not normally be cited as supporting evidence independent of changes of cast or time.
```
### Lambrecht-1994 p.185 (lambrecht.txt l.8495, 8506–8508)
```
                                         Implications for syntactic theory 185
... The communicative motivation of this principle can be captured in the form
of a simple pragmatic maxim: "Do not introduce a referent and talk
about it in the same clause."
```
### Zwaan-1998 (zwaan.txt l.1098 "179"; l.1108, 1114) and Givón-1983 (givon.txt l.389, 561; header l.533 "INTRODUCTION 17")
```
zwaan l.1108: ...hension varies as a function of the number of situational indexes
zwaan l.1114: ...and causal discontinuities have additive effects on the processing
givon l.389: is thus 1 clause, which is maximally continuous. Since it is impossible to deal
givon l.561: (10) most continuous/accessible topic
```

### S grep: every score change (`sc -= | sc += | wts.append(`) in seam_sim.py
```
1126:        wts.append((W["bare"], f"[ours m37 (c)/m39] a bare coordinated word ({W['bare']})"))
1190:            wts.append((W["m84"], f"[tendency m84] a pair stays whole (setting PAIR_RULE=whole) ({W['m84']})"))
1192:            wts.append((W["m84"], f"[tendency m84] a list member without a phrase of its own ({MEMBER_TEST}) ({W['m84']})"))
1276:            amplified = True; wts.append((0, "[w47 (ii)] a perfective participle describes (definite head)"))
1278:            amplified = True; wts.append((0, "[a70 v3] both readers: describes"))
1281:            amplified = True; wts.append((-1, "[ours w47 (iii)] a comma + which/who relative describes (-1)"))
1321:            wts.append((W["m40"], f"[ours m40] inside a subject whose verb is still to come ({W['m40']})"))
1864:        sc += d; why.append(r)
1867:        sc += W["a63"]; why.append(f"[tendency a63] appositive to a subject (+{W['a63']})")
1872:        sc += 1; why.append("new participant (D3a)")
1884:        sc += 1; why.append("fronted time frame (D3b)")
1888:        sc += 1; why.append("fronted place frame (D3b, ca366ba)")
1892:        sc -= 1; why.append("[m101 rev 2] a pair under one auxiliary, the second refers back (-1)")
1895:        sc -= 1; why.append("[ours BOFM-EP-1] according to: manner binds (-1)")
1899:            sc += d4w(t, False); why.append("[ours] series of three or more (D4; the N=3+ cliff, w46) (+1)")
1901:                sc += W48; why.append(f"[ours w48] the series is already broken: members alike (+{W48})")
1918:                sc -= 2; why.append("[ours w48] all or none: a member cannot stand as a line (-2)")
1923:            sc += 1; why.append("member with its own dependent")
1926:        sc += d4w(t); why.append(f"repeated opener (D4) (+{d4w(t)})")
1930:            sc += d4w(t); why.append(f"parallel member: repeats '{pm}' in the same function (D4 i) (+{d4w(t)})")
1933:            sc += d4w(t, False); why.append("series of three or more of the same type (D4 ii) (+1)")
1936:        sc += 1; why.append("marker (D5)")
1938:        sc += 1; why.append("interruption")
1940:        sc += 1; why.append("new referent")
1948:            sc += W["a67"]; why.append(f"[tendency a67] shared subject, own complement (+{W['a67']})")
1950:            sc -= 1; why.append("same subject continues (D6 -1)")
1968:        sc -= 2; why.append("join-default: reason / purpose (-2)" + ...)
1974:        sc -= 2; why.append("join-default: fronted if (-2)")
2189:            sc -= A73_PEN; ...
```
There is no −3 complement and no −2 relative. In the five oldest versions of S (d5681c9 … 85ee6d3), the only `sc -= 2` lines were the two join-defaults, and no version had `sc -= 3`.

### S weight table (S l.171–176) and constants
```
155: W48 = 2                  # [ours] w48: a series already broken weights its other members toward a break
171: W = {"m84": -2,          # TENDENCY: Marschall T3(b) p.154 "they tend to correspond to ... qualified by at least one dependent"
172:      "bare": -3,         # [ours] m37 (c) / m39 tail, narrowed by w46 to lexicalized or given pairs (Scheppers p.30)
173:      "m40": -2,          # [ours] m40's subject bar, when SEAM_M40=weight
174:      "a67": 1,           # TENDENCY: Chafe-1994 p.118 "whenever the conjuncts do express separate new ideas, we find
175:                          #   them in separate intonation units"; "own complement" stands in for "new idea" [ours]
176:      "a63": 1}           # TENDENCY: Quirk §17.68 pp.1303-04, nonrestrictive appositives in "separate tone units"
 85: PAIR_MODAL = os.environ.get("SEAM_PAIR_MODAL", "1") == "1"
 86: W48_PHRASE = os.environ.get("SEAM_W48_PHRASE", "1") == "1"   # w48 all-or-none counts a member with no phrase of its own (wiki: within w48; Stan 18:9)
1420: def d4w(t, pair=True):
1423:     return 2 if pair and D4_REGISTER and getattr(t, "register", None) == "HEIGHTENED" else 1
1915: # SEAM_W48_PHRASE (atu-method on eb4dec1, measured not adopted): a member with no phrase of
1919: # a member with a dependent of its own carries a separate idea unit (Hoek-2018 p.363;
1920: # Chafe-1994 p.118): "and the redemption of the people"
1090: bare = rel == "conj" and is_bare(t, by, kids)
1840: return not [k for k in kids[int(t.id)] if (by[k].deprel or "").split(":")[0] not in ignore]
```
S docstring l.19–21:
```
  counterforces binding: a complement (ccomp, or "that" + clause under a verb of saying/knowing)
                -3; a relative clause on a common noun or pronoun (may be restrictive) -2; a relative
                on a name 0 (non-restrictive, Hoek-2018 p.373). Continuity: a verb sharing the
```
Origin of the +1 for its own dependent: `git show d5681c9` (2026-12-02, the first version). There the same Hoek p.363 / Chafe p.118 pair was cited for a then-hard "never: … a bare coordinated noun or verb with no dependent of its own (no separate idea: Hoek-2018 p.363, Chafe-1994 p.118; m37 (c))".

### Decision-Log rows (grep `^\| \*\*<ID>\*\*`; quoted lines are in the table above)
- DLa l.14 a1; l.69 a63; l.73 a67; l.77 a70
- DLm l.49 m36 (Stan: "for m36/37 we'll go w/your recs"); l.50 m37; l.53 m39 (Stan: "we'll go w/your recs on m39-m45"); l.54 m40 ("same words"); l.56 m43; l.59 m46 (Stan: "we'll go w/your recs on m46-m47"); l.60 m47; l.86 m84; l.95 m86; l.105 m93; l.113 m101; l.114 m102
- DLw l.34 w20; l.60 w46; l.62 w48; l.66 w52; l.68 w54; l.74 w60; l.80 w66; l.81 w67 ("Ground first: BOFM-EP-1, BOFM-R-INV, BOFM-R-WLD"; "§2.2 marker registry" under Weights; "Parallel-List Uniformity (into w48)")
- RL status: m37, m39, m40 amended (by w46 and others); m84, m93, m101, m102, a67, a70, w46, w48, w54, w60, w67 in force; a63 amended by m93
- GGA l.32 (heavy parallel members, TENDENCY), l.33 (bare verb), l.35 (N=3+ cliff OURS, "no ground"), l.48 (m40 subject bar OURS), l.50 (m84 TENDENCY)
- F l.89–93 (motivations), l.94–100 (TENDENCY weights, incl. l.97 "heavy parallel members (m40)"), l.101–118 (`[ours]` weights incl. m101), l.119–125 (counterforces)
- C l.2329, 2333–2336 (BOFM-EP-1)
- atu-method `git show -s ca366ba`: "framework §2 step 3 (m100): a point of departure is a fronted time OR place frame, per the wiki's reading of w54 (Levinsohn's 'spatial, temporal or individual domain'); only removes a motivation after a place frame, no guard touched"
- readers-bofm 2080418 subject: "seam_sim.py pair weight per framework f0ac7f9, on by default behind its passing calibration gate"
