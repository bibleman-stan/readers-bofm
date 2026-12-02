# The boundary-matrix pass: step-3 audits (2026-12-01)

**What was audited:** `5-machinery/scripts/matrix_pass.py`, the matrix's break decision applied in the engine, behind `BOFM_MATRIX` (off). It covers decision **a56** (apply the matrix where it scores a break) and wiki **w36 (b)** (inside a line past the 14-word ceiling, the threshold drops from 2 to 1). Framework §2 step 3 lets the matrix into an engine only after a two-lens audit, a self-consistency audit and a grounding audit. These are their results. Nothing in the edition has changed.

## The audits

**Sample.** 100 proposed breaks, drawn at random and stratified:
- 35 where the matrix scores a break (a56);
- 35 that came only from w36's lowered threshold;
- 30 that came only from counting a reason or purpose clause's own opening word as a cue (variant A).

The ids were blinded, and the key was kept out of the reviewers' reach.

**Guard lens:** do both lines stand under framework §2.1? **61 pass, 27 fail, 12 in doubt.** The failures fell into classes, and every class is now blocked in the pass and asserted in its calibration:

| Failure class | Example |
|---|---|
| two-word subordinator split | Mormon 1:18 "insomuch / that the inhabitants …" |
| "it came to pass" cut from its *that*-clause | Hel 7:1 |
| "and behold," left alone | Alma 61:6 |
| a line with no finite verb of its own | Alma 12:27 "even that same judgment …"; Hel 3:35 "because of their yielding …" |
| what a speech verb says cut from it | Alma 26:35 "I say unto you, / there never were men …" |
| a series under one auxiliary split while a member is bare (m37 (c)) | Jacob 5:11 |
| a single remnant made a line | 3 Ne 19:23 "and also for all those …" |
| a clause that doesn't run unbroken from the cut to its head | 3 Ne 19:23's parse |

Fixed earlier, from reading samples:
- a stranded connective;
- a verbless frame (Mosiah 9:14);
- a relative or content clause cut from its noun (Ether 12:22);
- a relative *when* or *where* (Mormon 8:31);
- a break inside a subject, or inside a fronted noun phrase (2 Ne 26:8).

**Held as in doubt:** an *until*, *before* or *except* clause inside a negation ("did not … / until …"). Read alone, the first line says the opposite of the sentence (framework §2.1 defers the related negation case, m36).

**Grounding lens:** is each cue real, and is it independent of the join-default it overrides? **23 grounded, 54 not, 23 in doubt.**

| Ungrounded class | Items | Where it was fixed |
|---|---:|---|
| The reason or purpose word counted as its own "cause turn", which is circular against the a21–a23 join-defaults | 26 | the pass: `BOFM_MATRIX_SELFCUE` default 0 |
| Guard failures (above) | 9 | the pass |
| A break inside the scope of a negation | 6 | the pass: held |
| A cue firing on a preposition or an expletive ("because of", "look for that", "before him", expletive "there") | 5 | `boundary_matrix.grade`: a cue word counts only as a subordinator or clause adverb |
| "even as" + clause counted as a marker | 3 | the wiki's: D5's set is not the BoFM registry |
| A coordination counted as its own parallel | 2 | the pass (m37 (c)); the definition is the wiki's |

Also from this lens:
- A fronted *when*/*after* frame was split from its main clause. Blocked: the canon's forward-frame bind is Category A, and a27 loosened it for *if* only.
- **The definition faults went to the wiki:**
  - D5's marker set;
  - "since" missing from the time words;
  - D4's first-word match ignoring what the word is doing.
- **The framework fault went to atu-method:** framework §2 still said length has "no weight". That is now amended (atu-method 4af2c0d). The lowered threshold applies only where a **ratified** join-default holds, and the pass now does that.

**Self-consistency** (`boundary_matrix.py audit`, measured on variants A and B before the fixes): the share of graded sites on the minority side of a mixed vector is 20.8% live, 20.9% under A and 20.7% under B. That is neutral. Lines over 20 words fall from 3,515 to 3,165 (A) or 3,318 (B).

## How the proposal narrowed

| Run | Verses | Breaks | a56 (score ≥ 2) | w36 only |
|---|---:|---:|---:|---:|
| first draft | 1,414 | 1,677 | 605 | 1,072 |
| A, after the first guard fixes | 907 | 1,017 | 310 | 707 |
| B (the self-cue not counted) | 555 | 609 | 251 | 358 |
| C (B + the guard and grading fixes) | 337 | 360 | 164 | 196 |
| E (C + w36 only at ratified join-defaults, atu-method 4af2c0d + forward-frame bind + the wiki's amended cue definitions, c5dc643) | 88 | 92 | 57 | 35 |
| F (E + round-2 fixes: the pass acts **only** at ratified join-default sites; participants from a WordNet lexicon; time frame must be fronted inside the clause; D4 same function) | 20 | 20 | 4 | 16 |
| G (F + the reason word must open the clause; "for that" and a reason inside a question held in doubt) | 17 | 17 | 3 | 14 |
| H (G + no heightened weight in a verse that reads as narration, wiki c21e823) | **16** | **16** | 2 | 14 |

## Round 2 (all 92 of run E's breaks)

**Guard lens:** 72 pass, 18 fail, 2 in doubt. Failure classes, now blocked and calibrated:

| Failure class | Example |
|---|---|
| A speech verb cut from its content, or a line ending on a dangling word | "Now I say unto you, that /", Mosiah 29:16 — the parse tags that "that" as a pronoun, so the check reads the word |
| A *when* defining a time noun, even extraposed | "the time cometh, / when the fulness …", 3 Ne 20:30 |
| *lest* after a word of fearing — the content of the fear, not a purpose | Alma 22:21 |
| A clause inside a defining relative | "they that have died / before Christ came", Mosiah 15:24 |
| "behold," stranded at a line end | Mormon 9:2 |

Two failures are parser misreadings no rule can see ("before" as a preposition in Mosiah 15:6; "look / for that", Mosiah 8:13). The second is now held as in doubt.

**Grounding lens:** 22 grounded, 67 ungrounded, 3 in doubt. The decisive finding is structural: the pass scored joins that have no ratified join-default. 18 were trailing time clauses and 6 contrastive *while*. The framework allows join-default scoring only where a ratified join-default holds. **The pass now acts only at ratified reason/purpose sites**, and every other join is decision a58's class. Also fixed:
- an abstract or inanimate subject counted as a participant. Now judged from WordNet's first sense: `data/lexicon/participant-nouns.json`, built by `build_participant_lexicon.py`;
- a trailing time clause's own subordinator counted as a fronted frame;
- a complement "that" matched as parallel with a purpose "that".

The reviewer flagged the register grading of third-person narration as heightened in Ether 3:26 and Mosiah 29:3. The wiki confirmed the grading is wrong under its definition (c21e823: narration is never part of a speech span). The fault is in register_spans.py: a speech span stays open until "it came to pass", so a narrated verse in between is graded as speech.

I tried a verse-level narration test (no first or second person; a past-tense main verb). Graded across the corpus it moved 330 verses to NARRATIVE. A sample of 20 showed it right only about half the time: it fires on sermons and prophecies told in the third-person past (Alma 13:17, Mosiah 14:7, Mosiah 29:20). It also cut speech spans apart, so five published verses of real speech would have lost breaks (1 Ne 20:1, 2 Ne 23:2, Mosiah 16:2). **The register grading is unchanged.** In the pass, the test only **vetoes** the heightened weight, which can only keep a join (run H). That drops Ether 3:26. The register fault stays open: it is the same grading a53 class 2 reads in the live engine.

**Self-consistency at run G** (`boundary_matrix.py audit`, corrected grading): sites on the minority side of a mixed vector are 23.3% live and 23.3% with the pass on. That is neutral. The rise from 20.8% under the old grading comes from the stricter cues regrouping the graded sites, not from the pass.

## What the audits found beyond the matrix

The matrix's layer 5a treats **every** join the rules make at a licensed site as a join-default. Most of those joins have no ratified join-default:

- **ratified:** 620 (reason/purpose, opening the clause; run G);
- **unratified:** 4,457.

There, framework step 3 says the break **is taken** without any score, so these are joins the rules make that the method does not license. That defect class belongs to the rules, not the matrix, and it is filed for Stan.

## Still open before switch-on

- Stan's decision on the 16 (sheet: `2-evidence/a56-matrix-sheet-2026-12-01.md`).
- Register v2's narration-inside-a-speech-span fault (above): needs a test that can tell a narrator from a speaker recounting the past; open.
- The extraposed-subject cut (3 Ne 6:24) from run C no longer arises: that site has no ratified join-default.
