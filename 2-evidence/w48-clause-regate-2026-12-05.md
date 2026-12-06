# SEAM_W48_CLAUSE re-gate: the engine classes atu-method's gate named, fixed behind default-off switches (plus m107 / w141)

**What this answers.** atu-method's two-lens gate ruled SEAM_W48_CLAUSE's reach NOT CLEAR
(`atu-method/2-evidence/bofm-cleared-switches.json`, `defect_classes_owed.classes.W48_CLAUSE_REACH` and
`W131_PAIR_OR_NOR_COUNT`). This report fixes the engine classes it named, so the switch can be re-gated. **Nothing ships.**
Every switch is default off, and v5 is not touched. A full default run was byte-identical to the run before these changes,
both bands. That was measured before the rebase. Every path added since (M107_SPLIT, W141) is gated by its own switch.

**Base.** Rebased onto main d8e4007: the parse-audit second pass, SEAM_CONJ_CLAUSE merged, SEAM_LINEEND_LONE shipped. Every
reach below is measured on that base, except the per-switch rows marked "pre-rebase".

**Read first.** The fixes are not small in reach. Freeing FW-WT-PAIR from the gaps the gate named lets the pair join act
where the canon says it should, and that is most of the reach: 129 of the 172 oral breaks removed are pair joins. Over 50
verses, so this goes to both lenses again.

## The switches (each default off; the re-gate set is all five plus SEAM_W48_CLAUSE; SEAM_M107_SPLIT and SEAM_W141 are below)

| Switch | Gate item | What it does | Calibration (in `seam_sim.calibrate_new`) |
|---|---|---|---|
| SEAM_PAIR_OWN_SUBJ | B1 | The pair's guard (3) reads only the second conjunct's **own** subject (on the conjunct, or under a lone *behold*), not a subject inside a relative, purpose or content clause it carries (FW-SEAM-SA: "tests the conjunct's own subject"). | must-find Alma 8:32 "they went forth and began to preach", Alma 17:34 "and he went forth and stood to contend"; must-not 2 Ne 27:3 "and behold he is faint" is no pair |
| SEAM_W131 | B2, W131 (1)-(3) | The pair rule takes *or* / *nor* as *and*. *whether … or* is a pair (the engine has no correlative bar on it, so (2) needs only (1)). The 6-word bound counts each member's own words, whole, never the UD subtree (details below). A chain with mixed coordinators nests (below). | Alma 22:17 first member = 8 words, no pair; Alma 31:26 "and cried, saying:" = 2 words; must-split Mosiah 19:29 *nor*, Alma 12:31 *whether … or* (m107); must-join Mosiah 23:17 "to preach or to teach" (a pair; joined both bands); Alma 32:19 "only believeth, or only hath cause to believe" (oral, with PAIR_HOST); Alma 32:19's or-group is believeth / hath |
| SEAM_PAIR_HOST | B3 | `_line_is_pair` lets the host line hold the pair's governor: r's ancestors and their own non-clausal words before the pair. A non-finite member of a complement pair (r is xcomp / ccomp / csubj / acl) is no S-a clause (l.25 "not a complement its verb … requires"). Two declines found while tracing: guard (5) counted the governor's clause conjuncts as verb members (3 Ne 6:4), and the hidden-series test read a conjunct inside the second member's complement as a third member (Alma 8:32 "began to preach / and to prophesy"). | must-find 3 Ne 6:4 "And they began again to prosper and to wax great;"; must-not Mosiah 22:3's hidden series stays apart |
| SEAM_W48_SERIES | B5 | A conjunct with its own subject counts toward no series' three and is no member of FW-WT-SHAREDAUX's pair (the same test as W48_CLAUSE (b)), whatever CONJ_CLAUSE says. | must-find Mosiah 27:7 "And the Lord did visit them and prosper them," (SHAREDAUX −1 now applies), 3 Ne 15:24 "ye have both heard my voice, and seen me;"; must-not Mosiah 18:16 still splits |
| SEAM_REMNANT_SIM | bars, m37 (b) | The single-remnant floor (FW-TEST-FWD) applied to the simulation's own lines. The generator has it (`bofm_decisions.remnant_join`), but the simulation re-splits the generator's lines and never applied it. Narrowed to gapped-clause remnants: a conjunct of a finite clause verb, or one with the clause's verb between it and its first conjunct. *also* / *even* / a negator are no remnants, and a subject, object or orphan of its own is a second remnant. | must-find 4 Ne 1:14 "passed away, and also the seventy and second year,"; must-nots Moroni 9:8 (two remnants), Mosiah 18:2 (Stan's line), and as laid out without it: 2 Ne 6:7, Mosiah 13:32, 1 Ne 10:6, 2 Ne 17:25 |
| (inside SEAM_W48_CLAUSE) | Alma 12:1 bar | (a) no longer gives clausal content to a verb coordinated with a noun or inside a PP (a gerund pair: "in his lying and deceiving to destroy him"). | Alma 12:1 stays whole, both bands |

The whole set must-finds **Omni 1:26** ("and offer your whole souls as an offering unto him, / and continue in fasting and
praying, / and endure to the end;", oral) and keeps **Mosiah 2:21** "may live and move and do according to your own will"
on one line in both bands. Both pass.

### W131 (3): what "own words" counts (`_own_word_ids`)
- **In:** the member's head and its subtree, which takes in its subject, auxiliary, copula and subordinator. A shared subject hung on the first member counts there.
- **Out:**
  - the coordinator, and any coordinator or discourse word on the head (the *yea* of Alma 22:17, so its member is 8 words);
  - the other members;
  - a paratactic clause, or an adverbial clause with a subject of its own ("shall look pale, / even as if death had come upon him", Hel 9:33);
  - a direct quote after a speech verb (SPEECH_VERBS; a ccomp / parataxis / obj clause with no *that* / *whether* / *if*);
  - for the first member, any dependent after the second member (it is shared).
- **Measured:** Alma 22:17 = 8, Alma 31:26 second member = 2.

### Mixed coordinators (`_coord_group`): `[ours]`, a canon question
A chain whose later conjuncts all carry and / or / nor, but not the same one, is read as nested:
- The coordinator used most often spans the chain.
- A less frequent one groups with the conjunct just before it.
- On a tie, the earlier coordinator nests.

Two examples:
- Alma 32:19: [believeth *or* hath] *and* falleth.
- Alma 1:32: *and*-group sorceries / idolatry / babblings / envyings; *or*-pair idolatry / idleness.

Only the series count, the pair rule and its hidden-third test read this grouping. It is how Alma 32:19's must-join is met. Quirk is not cited for the nesting rule: it is ours.

## Calibration
**Main's own calibration fails at d8e4007, in the default build.** SEAM_LINEEND_LONE is shipped, and its must-find reads the
*published* text, which the shipped switch itself changed: "SEAM_LINEEND_LONE - 2nephi (30, 4): the published text no
longer ends a line on 'how' (re-anchor)". That is not this branch's code, and it is left to that switch's owner. Here:
- **Calibration runs** hold LINEEND_LONE off (`SEAM_LINEEND_LONE=0`) so every other calibration runs to the end.
- **Corpus reach runs** use `SEAM_REACH_MODE=1`, which records that conflict and continues.
- **Order:** this branch's calibrations run before LINEEND_LONE's in `calibrate_new`, and pass in every run.

All pass in each of these runs (LINEEND_LONE=0):
- **A:** SEAM_W48_CLAUSE + the five + SEAM_M107_SPLIT + SEAM_W141;
- **B:** SEAM_CONJ_CLAUSE + SEAM_M107_SPLIT + SEAM_W141;
- **C:** B + SEAM_PAIR_HOST;
- **D:** SEAM_M107_SPLIT + SEAM_W141 alone.

Tail of run A:

```
watch alma 56:51 'began to give way' oral: kept (not a rule failure)
watch alma 56:51 'began to give way' silent: kept (not a rule failure)
watch 1nephi 1:20 'whom he hath chosen' oral: kept (not a rule failure)
watch 1nephi 1:20 'whom he hath chosen' silent: kept (not a rule failure)
must-join 1nephi 2:10 oral: SPLIT by the engine (held at Stan's line by a final pin) [w84 / framework l.109: 1 Ne 2:10's trio on one line (Stan 2026-12-04)]
must-join 1nephi 2:10 silent: SPLIT by the engine (held at Stan's line by a final pin) [w84 / framework l.109: 1 Ne 2:10's trio on one line (Stan 2026-12-04)]
must-join 1nephi 3:22 oral: joined [...]
must-join 1nephi 3:22 silent: joined [...]
must-join mosiah 18:32 oral: joined [...]
must-join mosiah 18:32 silent: joined [...]
class check INV_COP (live v5 cuts, fronted predicate / inverted copula): 1 - alma 26:5 ...
```

The anchor and watch lines are identical to the default run's. The 1 Ne 2:10 split is there in default too, and is pinned.

## Reach (base d8e4007; seam_sim off run vs on run)

| Run vs default | Band | Verses | Breaks + / − | Skousen toward / away | Published toward / away | UD-fold-held |
|---|---|---|---|---|---|---|
| **W48_CLAUSE + the five (the re-gate set)** | oral | 225 | +62 / −172 | 154 / 80 | 56 / 178 | 103 |
| | silent | 100 | +33 / −76 | 61 / 48 | 36 / 73 | 43 |
| W48_CLAUSE alone (the gated build) | oral | 72 | +75 / −3 | 35 / 43 | 29 / 49 | 41 |
| | silent | 46 | +46 / −5 | 31 / 20 | 32 / 19 | 23 |
| the five without W48_CLAUSE (pre-rebase) | oral | 187 | +24 / −170 | 138 / 56 | 45 / 149 | 84 |
| | silent | 79 | +12 / −73 | 45 / 40 | 23 / 62 | 32 |
| PAIR_OWN_SUBJ alone (pre-rebase) | oral / silent | 14 / 4 | +0 / −15 ; +0 / −5 | 12 / 3 ; 4 / 1 | | 5 / 3 |
| W131 alone (pre-rebase) | oral / silent | 16 / 7 | +1 / −15 ; +3 / −7 | 12 / 4 ; 3 / 7 | | 6 / 3 |
| PAIR_HOST alone (pre-rebase) | oral / silent | 79 / 19 | +0 / −82 ; +0 / −19 | 72 / 10 ; 18 / 1 | | 32 / 8 |
| W48_SERIES alone (pre-rebase) | oral / silent | 52 / 40 | +24 / −30 ; +9 / −33 | 24 / 30 ; 15 / 27 | | 31 / 14 |
| REMNANT_SIM alone (pre-rebase) | oral / silent | 6 / 2 | +0 / −6 ; +0 / −2 | 0 / 6 ; 0 / 2 | | 2 / 1 |

"Published toward" means that for an added break the published edition breaks there, and for a removed break it does not.
"UD-fold-held" counts verses listed in `5-machinery/scripts/ud-fold-held.txt`, which publish at their published lines
until gated.

Note on Skousen: the default lines are the engine's, not Stan's. Skousen is evidence, never a rule. The set's oral
reach runs toward him 154 / 78. The W48_CLAUSE build alone ran away from him (37 / 46), because without the pair join it
split short verb pairs that he joins.

**Deciding rule per break** (`5-machinery/scripts/reach_decider.py`, now naming post-layout joins). Full list in
`w48-clause-regate-deciders-2026-12-05.txt`.
- **oral, removed (172):**
  - 129: the FW-WT-PAIR pair join;
  - 7: the m37 (b) remnant floor;
  - 36: weighed at the threshold. Mostly series / hold weights gone under W48_SERIES; a few are FW-WT-SHAREDAUX's −1.
- **oral, added (62):**
  - 46: weighed "member with its own dependent" (W48_CLAUSE (a)), mostly m107 verb pairs;
  - 14: "series of three or more".
- **silent:** removed 32 pair, 3 remnant, the rest weighed; added 31 weighed.

Every changed verse, both bands, is in `w48-clause-regate-lines-2026-12-05.txt`. Each entry gives:
- published / off / on lines;
- each added or removed break, and whether the published edition breaks there;
- whether the verse is UD-fold-held.

Skousen's yes / no per break, with his lines, is only in Stan's private folder
(file w48-clause-regate-skousen-2026-12-05, at the folder's top level).

## The gate's named verses (before = W48_CLAUSE alone, after = the set; base d8e4007)
Full lines, both bands: `w48-clause-regate-named-2026-12-05.txt`.

| Verse | Item | Before → after (oral unless noted) | Verdict |
|---|---|---|---|
| Omni 1:26 | must-find | Stan's three lines, before and after | **right** |
| Mosiah 2:21 | must-not | "may live and move and do …" one line, both | **right** |
| Alma 8:32 | B1 | "went forth / and began to preach" → "went forth and began to preach" (= default) | **right** (FW-WT-PAIR (1), go + bare) |
| Alma 17:34 | B1 | "went forth / and stood to contend…" → joined (= default) | **right** |
| Alma 47:27 | B1 | "let him go forth, / and pursue his servants…" → "let him go forth, and pursue his servants that they may be slain." (the published pairing) | **right** |
| Alma 22:17 | B2 / W131 | "…upon the earth, / and cried mightily, saying:" both | **right by the rule** (first member 8 words, splits). Published joins it |
| Alma 30:52 | B2 | "put forth his hand / and wrote, saying:" → "put forth his hand and wrote, saying:" | **right** (5 + 2 words) |
| Alma 31:26 | B2 / W131 | "lifted up his voice to heaven, / and cried, saying:" both | **right by the rule** (2nd member now 2 words; first is 7, so it splits). Published joins it: **for the lenses** |
| Hel 9:33 | B2 | "shall he tremble, / and shall look pale," → "And then shall he tremble, and shall look pale, / even as if…" | **right** (4 + 3) |
| Mosiah 7:18, Hel 10:9 | B2 | not changed by W48_CLAUSE on the folded parse ("lift up your heads and be comforted"; "Be thou cast down and become smooth") | right, no longer reached |
| Mosiah 19:29 | W131 must-split | "did not molest them / nor seek to destroy them" both | **right** (m107; pair_site declines *nor*) |
| Alma 12:31 | W131 must-split | "whether to do evil / or to do good" oral, both | **right** (m107). Silent joins it, before and after, by layout |
| Mosiah 23:17 | W131 / B3 must-join | "authority to preach or to teach" one line, both bands, both runs | **right** (now a recognized pair) |
| Alma 32:19 | W131 must-join | "than he that only believeth, / or only hath cause to believe, / and falleth…" → "…only believeth, or only hath cause to believe, / and falleth into transgression?" | **right** (oral). Silent puts the whole tail on one 15-word line |
| 3 Ne 6:4 | B3 | "began again to prosper / and to wax great; / and the … years passed away, / and there was…" → "And they began again to prosper and to wax great; / and the … years passed away, and there was great order in the land;" (= default) | **right** for the pair. The second join is W48_CLAUSE's own change undone (= default, = published minus one break) |
| Mosiah 27:7 | B5 | "did visit them / and prosper them," → "did visit them and prosper them," | **right** (SHAREDAUX −1) |
| 3 Ne 15:24 | B5 | "heard my voice, / and seen me;" → "heard my voice, and seen me;" | **right** |
| Mosiah 9:1 | B5 | not changed on the folded parse ("come upon them and destroy them" joined) | right, no longer reached |
| 4 Ne 1:14 | bar m37 (b) | "passed away, / and also the seventy and second year," → joined | **right** |
| Alma 3:2, 4 Ne 1:6 | bar m37 (b) | not changed by W48_CLAUSE on the folded parse; the floor covers the class | right, no longer reached |
| Alma 12:1 | bar (gerund pair in a PP) | "in his lying / and deceiving to destroy him" → whole | **right**. Also: silent now joins "and to explain things beyond, or to unfold the scriptures…" (the nesting reads the *or* as a nested pair, so no series of three). **For the lenses** (a corrective *or*: held open, see below) |
| Alma 45:14 (m105), Hel 15:12 (m37 (c)) | bars | not changed by W48_CLAUSE on the folded parse; no cut inside the free relative, "and be hunted" stays with "driven" | right, no longer reached; no engine change made |
| Mosiah 27:19 | over-merge (oral) | "taken by those that were with him, / and carried helpless, even until he was laid before his father." **unchanged** | **still open.** The added break is m107's (obl + xcomp); the lost "/ even until" is size. No gate class covers it. UD-fold-held |
| Alma 1:30, 3 Ne 9:13 | over-merge (silent) | not changed by W48_CLAUSE on the folded parse | no longer reached |
| 1 Ne 20:12 | parse (B4-like) | unchanged; "O Jacob, and Israel my called" stays whole in every run | parse item, reported, not fixed |
| Hel 3:9 | B4 parse | unchanged in every run | parse item, reported, not fixed |
| Alma 19:18, Jacob 7:26 | inherited bars | the switch adds a clause-conjunct seam ("And there came a multitude, / and to their astonishment, they beheld…"; "passed away with us, / and also our lives passed away"); the object list stays whole | the inherited bar is in the **published** lines (held), not in ours |
| Alma 42:23, Ether 3:4 | inherited bars | Alma 42:23 unchanged. Ether 3:4 silent now joins "touch these stones, O Lord, with thy finger, and prepare them…" by weighing (both verbs carry objects; the m107 split is a pair-rule statement, not a layout bar) | Ether 3:4: **for the lenses** (over-merge candidate) |

## Added scope: m107's split in the pair weight's path (atu-method's CONJ_CLAUSE gate, class (b))

**The defect.** FW-WT-PAIR says "Two verbs that each carry an object, oblique or clausal complement still split (m107)",
and "m107 splits whatever the coordinator". The engine enforced m107 only as `pair_site`'s refusal to *join*. A pair that
the layout's own scoring left on one line stayed joined. That happens in the silent band generally, and in the oral band
once CONJ_CLAUSE takes a clause conjunct out of the series and its +1 goes.

**The fix: SEAM_M107_SPLIT** (default off; `m107_split` / `_m107_site`, called in `_simulate_r7` before the pair join).
It is a post-layout split at each m107 site inside a line, and only where the seam is licensed and no bar or floor refuses
it (`score` is not None). A site needs all of these:
- exactly two members (a conjunct with its own subject is a clause, no member);
- joined by and / or / nor / but;
- both verbal (a copular predicate counts: "and wast angry with mine enemies");
- each carrying an obj / iobj / obl / ccomp / xcomp of its own.

Two exceptions:
- **FW-WT-SHAREDAUX's pair keeps its join** (Stan's Mosiah 18:10). Its member count is read with clause conjuncts out. Under this switch a reflexive first object no longer licenses SHAREDAUX: the rule already excludes a pronoun that maps to the subject (3 Ne 12:43), and a reflexive maps to the subject by grammar ("hell hath enlarged herself, and opened her mouth", 2 Ne 15:14, whose subject is a noun).
- **m131 scope (Stan to the wiki, pending):** nothing splits inside a clause marked *lest*, *except*, or *that* + a modal auxiliary (`_m131_scope`, read from the clause's own mark and aux).

**Calibration** (`calibrate_new`, switch on):
- must-finds, both bands: 2 Ne 15:14 "/ and opened her mouth without measure", 2 Ne 28:22 "/ and telleth them there is no hell", Mosiah 19:6 "/ and was about to get upon the tower", Alma 33:10 "/ and wast angry with mine enemies", Jacob 3:6 "/ but will be merciful unto them";
- must-not-change, both bands (built lines identical with the switch on and off): 1 Ne 4:36, Alma 26:25, Mosiah 2:4, Alma 58:15 (m131), Mosiah 18:10 and Mosiah 27:7 (SHAREDAUX).

**Band.** The split acts in the read-aloud band by default; `SEAM_M107_SPLIT=both` adds the silent band. Measured there, it
reaches 450 silent verses (+464 breaks; Skousen 210 toward / 253 away; published 423 / 41). The silent band joins such pairs
by design (the Mosiah 18:16 calibration already said so), so silent is left out unless asked for.

**The m131 freeze is replaced by w141 (a)** (ruled; FW-WT-PAIR, atu-method d1e0d9d / b30be41).
- **`_w141_frame`** (shared by both switches) tests three things:
  - the pair stands in a *that* / *so that* / *in order that* clause (adverbial only), or a *lest* / *except* / *for fear that* clause, or a purpose *to*-clause with one *to*;
  - its modals are from {can, could, may, might, should, would} or none; *lest*, *except* and *for fear that* also take will / shall / wilt / shalt;
  - the second member repeats no subject or operator, has no negation of its own, and keeps its tense.
- **Inside the frame m107 does not act. The size rule decides**, on the members' own words (`_own_word_ids`). This is read before SHAREDAUX: Alma 58:15 and Mormon 5:24 are shared-modal pairs with a back-reference, and still split on size.
- **SEAM_W141** (W141_PURPOSE_PAIR_JOIN, default off) lets `pair_site` join an in-frame both-complement pair within the bound, instead of m107's refusal.

**w141 anchors** (calibrated as `W141_ANCHORS`: frame / m107 site / pair join):

| Verse | Pair (own words) | Frame | m107 site | W141 pair join | Lines (oral) |
|---|---|---|---|---|---|
| 1 Ne 4:36 | pursue / destroy (5+2) | yes | no | yes | joins "lest they should pursue us and destroy us." **only with PAIR_HOST**: on d8e4007 the default already splits it, with "that the Jews might not know…" on the host line (B3's gap). Run A joins it |
| Alma 26:25 | overrun / destroy (4+2) | yes | no | yes | the same: joined with PAIR_HOST |
| Mormon 5:22 | repent / turn (4+5) | yes | no | yes | joined (it already is) |
| Mosiah 2:4 | rejoice / be filled (4+9) | yes | no (*rejoice* carries no complement) | no, on size | split, as in default |
| Alma 58:15 | come out … / kill (9+2) | yes | yes, on size | no | "except they should come out to battle against us / and kill us" (**newly split**; default joined it) |
| Alma 44:14 | deliver up … / depart (9+6) | yes | yes, on size | no | split, as in default |
| Mormon 5:24 | go forth … / tear (16+4) | yes | yes, on size | no | split, as in default |
| Mosiah 19:29 | molest / nor seek | no (negation) | yes | no | "did not molest them / nor seek to destroy them" (**newly split**) |
| Mosiah 18:16 | baptized / filled | no | yes | no | split (Stan's line), as in default |

Our counts are a word above the wiki's for Mosiah 2:4 (9 vs 8), Alma 58:15 (9 vs 8) and Alma 44:14 (9 vs 8), because the
subordinator counts ("subordinator included"). None changes a decision.

**Class (b) must-finds by CONJ_CLAUSE state (oral).** 2 Ne 15:14, 2 Ne 28:22, Mosiah 19:6, Alma 33:10 and Jacob 3:6:
- With CONJ_CLAUSE **off**, all five already split in the default build: the series +1 from the clause conjunct after them carries the seam.
- With CONJ_CLAUSE **on**, all five join in the CONJ_CLAUSE build and split again with SEAM_M107_SPLIT.
- **All five need the fix only under CONJ_CLAUSE.**
- 2 Ne 15:14 also needs the reflexive reading of SHAREDAUX: under CONJ_CLAUSE its pair would otherwise count as SHAREDAUX's.

**Reach (oral; silent unchanged in the default scope):**

| Run vs its base | Verses | + / − | Skousen toward / away | Published toward / away | UD-fold-held |
|---|---|---|---|---|---|
| M107_SPLIT + W141 vs default (CONJ_CLAUSE off) | 33 | +29 / −4 | 10 / 23 | 8 / 25 | 16 |
| CONJ_CLAUSE + M107_SPLIT + W141 vs CONJ_CLAUSE | 31 | +27 / −4 | 8 / 23 | 9 / 22 | 12 |
| W141 alone vs default | 4 | +0 / −4 | 4 / 0 | 0 / 4 | 2 |
| (context) CONJ_CLAUSE alone vs default, oral / silent | 87 / 120 | +79 / −20 ; +93 / −58 | 69 / 30 ; 99 / 52 | 47 / 52 ; 77 / 74 | 54 / 64 |

- **The m107 split runs away from Skousen** (10 / 23). He joins short reported-event pairs; m107 is Stan's reading.
- **The −4 are W141's joins:**
  - Mosiah 21:31 and 21:32 "to serve him and keep his commandments" (a purpose *to* with one *to*);
  - Alma 44:4;
  - Alma 62:51 "so that they did wax strong and prosper in the land". **For the lenses:** a *so that* with no modal (*did* is do-support), which the rule's "or none" admits, but it reads as a result clause, not a purpose.

Every changed line (M107_SPLIT + W141, CONJ_CLAUSE off) is in `m107-split-lines-2026-12-05.txt` (our lines only). The
Skousen-beside copy is in Stan's private folder (file m107-split-skousen-2026-12-05).

## What remains open, and why
- **Uneven single breaks in 3+ series** (Alma 32:30, 41:14, Mosiah 3:9, 19:10, Alma 8:13, Moroni 7:12): flagged, not touched. FW-IU-NOT-ATU (w133 (a)) says nothing new is built on w84 / w91's prosodic grounds. Mosiah 3:9, 19:10 and Alma 8:13 change in the silent band under W48_CLAUSE alone, and do not change further under the set.
- **What waits on CONJ_CLAUSE:** the S-a typing of a clause conjunct's own seam (its clause default, and dropping the list weights at that seam: `CLAUSE_CONJ_NOW`). W48_SERIES fixes only the counting (series' three, SHAREDAUX's pair), which is independent. CONJ_CLAUSE is now merged (main d8e4007). The one shared spot, `pair_site`'s guard (5), takes main's F5 test and PAIR_HOST's own-subject test together.
- **Main's LINEEND_LONE calibration fails at d8e4007 in the default build** (it reads the published text, which the shipped switch changed: 2 Ne 30:4). It needs re-anchoring by its owner. Not touched here.
- **1 Ne 4:36 and Alma 26:25 split in the default build on d8e4007** ("lest they should pursue us / and destroy us"). W141's pair rule recognizes both (5+2, 4+2), but the post-layout join can make them only with PAIR_HOST. W141 alone leaves them split.
- **m107 in the silent band** (`SEAM_M107_SPLIT=both`, 450 verses): measured, not proposed.
- **Held open, nothing built:** a corrective *or* opening an afterthought seam (Quirk §13.29). The nesting rule changes how such an *or* is counted (Alma 12:1 silent, Mosiah 15:22 oral). It builds no seam, but the lenses should read those verses with this in mind.
- **Canon questions for atu-nlp-wiki** (beyond the gate's own three, which w131 answered):
  - (i) the mixed-coordinator nesting;
  - (ii) whether a discourse word on a member's head (*yea*, *behold*) counts as the member's own word. This build leaves it out, which is what makes Alma 22:17's member 8 words;
  - (iii) whether the pair join's host line may carry material inside the governor's own clause (Alma 32:19's "and doeth it not, than he that") — PAIR_HOST allows it.
- **Mosiah 27:19** (above) is not a gate class. It needs its own reading.
- **The size of the pair reach** (PAIR_HOST alone: 79 oral verses, all joins, Skousen 72 / 10 toward). This is FW-WT-PAIR doing what its text says once `_line_is_pair` stops declining on the governor. Neither lens has read these joins.

## Files
- `5-machinery/scripts/seam_sim.py`:
  - changed: `pair_modal`, `pair_site`, `_line_is_pair`, `score` (the S-b series block), `_pair_guards`, `_simulate_r7` (the remnant hook), `_clausal_content`, `_own_subject` (now a wrapper), `calibrate_new`;
  - new: `_nominal_coordination`, `_subj_of`, `_conj_own_subject`, `_cc_word`, `_coord_group`, `_nested_cc`, `_quote_root`, `_own_word_ids`, `_own_subject_raw`, `_series_clause`, `_two_remnants_sim`, `_gapped_remnant`, `remnant_floor`;
  - m107 / w141: `_m107_site`, `m107_split`, `_w141_frame`, `w141_sites_` (calibration helper), `W141_ANCHORS`. `pair_modal` takes `clause_out`, and reads a reflexive object as the subject's under M107_SPLIT.
- `5-machinery/scripts/w48_regate_reach.py` (new): the reach with published / Skousen per break, and `--named`.
- `5-machinery/scripts/reach_decider.py`: names the pair join and the remnant floor for a removed break. Also fixes a crash on Words of Mormon (book key).
- Our lines only: `2-evidence/w48-clause-regate-lines-2026-12-05.txt`, `w48-clause-regate-named-2026-12-05.txt`, `w48-clause-regate-deciders-2026-12-05.txt`, `m107-split-lines-2026-12-05.txt`.
