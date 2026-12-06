# SEAM_W48_CLAUSE re-gate: the engine classes atu-method's gate named, fixed behind five default-off switches

**What this answers.** atu-method's two-lens gate ruled SEAM_W48_CLAUSE's reach NOT CLEAR
(`atu-method/2-evidence/bofm-cleared-switches.json`, `defect_classes_owed.classes.W48_CLAUSE_REACH` and
`W131_PAIR_OR_NOR_COUNT`). This report fixes the engine classes it named, so the switch can be re-gated. **Nothing ships.**
Every switch is default off, and v5 is not touched. A full default run is byte-identical to the run before these changes,
both bands.

**Read first.** The fixes are not small in reach. Freeing FW-WT-PAIR from the gaps the gate named lets the pair join act
where the canon says it should, and that is most of the reach: 129 of the 170 oral breaks removed are pair joins. Over 50
verses, so this goes to both lenses again.

## The switches (each default off; the re-gate set is all five plus SEAM_W48_CLAUSE)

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

## Calibration (full run, SEAM_W48_CLAUSE=1 plus the five)
Every calibration passes. The tail of the run (`seam_sim.py <out>`; all calibrations run first, then the corpus):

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

## Reach (the parse-audit-folded live parse; seam_sim off run vs on run)

| Run vs default | Band | Verses | Breaks + / − | Skousen toward / away | Published toward / away | UD-fold-held |
|---|---|---|---|---|---|---|
| **W48_CLAUSE + the five (the re-gate set)** | oral | 223 | +62 / −170 | 154 / 78 | 55 / 177 | 102 |
| | silent | 98 | +33 / −74 | 61 / 46 | 36 / 71 | 42 |
| W48_CLAUSE alone (the gated build, re-run on the folded parse) | oral | 77 | +80 / −3 | 37 / 46 | 32 / 51 | 44 |
| | silent | 49 | +49 / −6 | 31 / 24 | 35 / 20 | 26 |
| the five without W48_CLAUSE | oral | 187 | +24 / −170 | 138 / 56 | 45 / 149 | 84 |
| | silent | 79 | +12 / −73 | 45 / 40 | 23 / 62 | 32 |
| PAIR_OWN_SUBJ alone | oral / silent | 14 / 4 | +0 / −15 ; +0 / −5 | 12 / 3 ; 4 / 1 | | 5 / 3 |
| W131 alone | oral / silent | 16 / 7 | +1 / −15 ; +3 / −7 | 12 / 4 ; 3 / 7 | | 6 / 3 |
| PAIR_HOST alone | oral / silent | 79 / 19 | +0 / −82 ; +0 / −19 | 72 / 10 ; 18 / 1 | | 32 / 8 |
| W48_SERIES alone | oral / silent | 52 / 40 | +24 / −30 ; +9 / −33 | 24 / 30 ; 15 / 27 | | 31 / 14 |
| REMNANT_SIM alone | oral / silent | 6 / 2 | +0 / −6 ; +0 / −2 | 0 / 6 ; 0 / 2 | | 2 / 1 |

"Published toward" means that for an added break the published edition breaks there, and for a removed break it does not.
"UD-fold-held" counts verses listed in `5-machinery/scripts/ud-fold-held.txt`, which publish at their published lines
until gated.

Note on Skousen: the default lines are the engine's, not Stan's. Skousen is evidence, never a rule. The set's oral
reach runs toward him 154 / 78. The W48_CLAUSE build alone ran away from him (37 / 46), because without the pair join it
split short verb pairs that he joins.

**Deciding rule per break** (`5-machinery/scripts/reach_decider.py`, now naming post-layout joins). Full list in
`w48-clause-regate-deciders-2026-12-05.txt`.
- **oral, removed (170):**
  - 129: the FW-WT-PAIR pair join;
  - 6: the m37 (b) remnant floor;
  - 35: weighed at the threshold. Mostly series / hold weights gone under W48_SERIES; 3 are FW-WT-SHAREDAUX's −1.
- **oral, added (62):**
  - 46: weighed "member with its own dependent" (W48_CLAUSE (a)), mostly m107 verb pairs;
  - 14: "series of three or more".
- **silent:** removed 32 pair, 2 remnant, 40 weighed; added 31 weighed.

Every changed verse, both bands, is in `w48-clause-regate-lines-2026-12-05.txt`. Each entry gives:
- published / off / on lines;
- each added or removed break, and whether the published edition breaks there;
- whether the verse is UD-fold-held.

Skousen's yes / no per break, with his lines, is only in Stan's private folder
(`bom-reader-private/w48-clause-regate-skousen-2026-12-05.md`).

## The gate's named verses (before = W48_CLAUSE alone, after = the set; folded parse)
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

## What remains open, and why
- **Uneven single breaks in 3+ series** (Alma 32:30, 41:14, Mosiah 3:9, 19:10, Alma 8:13, Moroni 7:12): flagged, not touched. FW-IU-NOT-ATU (w133 (a)) says nothing new is built on w84 / w91's prosodic grounds. Mosiah 3:9, 19:10 and Alma 8:13 change in the silent band under W48_CLAUSE alone, and do not change further under the set.
- **What waits on CONJ_CLAUSE:** the S-a typing of a clause conjunct's own seam (its clause default, and dropping the list weights at that seam: `CLAUSE_CONJ_NOW`). W48_SERIES fixes only the counting (series' three, SHAREDAUX's pair), which is independent. Every edit here keeps clear of CONJ_CLAUSE's code (another branch is building it).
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
  - new: `_nominal_coordination`, `_subj_of`, `_conj_own_subject`, `_cc_word`, `_coord_group`, `_nested_cc`, `_quote_root`, `_own_word_ids`, `_own_subject_raw`, `_series_clause`, `_two_remnants_sim`, `_gapped_remnant`, `remnant_floor`.
- `5-machinery/scripts/w48_regate_reach.py` (new): the reach with published / Skousen per break, and `--named`.
- `5-machinery/scripts/reach_decider.py`: names the pair join and the remnant floor for a removed break. Also fixes a crash on Words of Mormon (book key).
- Our lines only: `2-evidence/w48-clause-regate-lines-2026-12-05.txt`, `w48-clause-regate-named-2026-12-05.txt`, `w48-clause-regate-deciders-2026-12-05.txt`.
