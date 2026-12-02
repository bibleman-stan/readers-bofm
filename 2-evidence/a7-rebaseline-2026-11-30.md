# a7 re-baseline — 2026-11-30

The commit gate (`run_all.py --baseline-check`) compares one count per validator, so a
fix and a new break cancel out. Decision **a7**: build a per-violation comparison first,
then re-baseline from a known state. This is that record.

## What was compared

- **Deployed text** (before this commit) vs the **regenerated text** under Stan's
  2026-11-30 decisions (a1–a29), with the decisions **on** and, separately, **off**.
- Tool: `5-machinery/scripts/violation_diff.py`. Each violation is identified by
  validator + its record with the location turned into a **verse reference** (line
  numbers shift once lines are added; without that, every record read as
  cleared-and-new). Calibrated: deployed vs itself = 0 new / 0 cleared.
- Attribution: a violation new with the decisions on but absent with them off is
  **decision-caused**; one new in both is **code drift** since the deployed text was last
  generated (atu-method m15 scheduled this one-time regeneration).

## Findings

| class | where | verdict |
|---|---|---|
| Rule 6 (because) | 45 cleared, 2 new | improvement |
| Rule 17 (complement integrity) | 6 → 3, none new | improvement |
| Rule 7 (purpose clauses break) | 60 new | **drift** — present with decisions off too; the validator also predates a21 (trailing purpose joins by default) |
| insomuch-that, Rule 5 (equivalence *or*) | mostly drift | drift |
| Rule 23 date formulas | 6 new | **validator line-mapping artifacts** — the lines are whole (Mormon 2:16, 4:1 checked) |
| Rule 17_ud (3 new) | 1 Ne 2:2, 4:33; Alma 13:27 | **intended** — a2/a18 interjection ("commanded my father, / even in a dream, / that he should …") |
| if-frames, wo/even markers, amplifier close | Alma 22:18, 33:21; Ether 8:24; Mosiah 7:21, 27:6, 27:10; Alma 61:3 | **intended** (a12/a27, a2/a4, a18) |
| decision-caused defects | Mosiah 2:33 ("a / wo"), Mormon 9:11 (triad split), Alma 7:17 (pronoun *that* moved), Alma 46:18 (because inside a relative clause) | **fixed** in code before this commit |

## Parse repair (same commit)

The live parse (`data/parses/v0-cache/`) had 106 damaged sentence trees from the June
lever-2 waves (12 head loops, 94 with ≠ 1 root; counted independently here and in
atu-method). Repaired:

- **12 loops** — the head edits on each cycle reverted to the pre-lever-2 parse
  (45278ed), matched by character position. Verses that had shattered one word per line
  render whole again (2 Ne 27:3, 3 Ne 6:14, 3 Ne 20:45).
- **55 merged multi-root sentences** whose parts are continuous — split back into one
  sentence per root. Rendering-neutral in testing.
- **40 interleaved multi-root sentences — left as they are.** Every repair tried
  (re-attaching roots; cutting at the old boundaries; restoring the old sentences)
  merged lines somewhere (3 Ne 13:25, Mosiah 20:25, Ether 14:17). They render correctly
  today. Listed for atu-method.

Shipped renderings the repair moves: 2 Ne 27:3 (23 one-word fragments → 10 lines),
Helaman 13:19 ("… unto me / save it be the righteous").

## Measured effect of the regeneration

Lines 16,512 → 16,987; about 1,280 of 6,604 verses change; verses gaining lines
outnumber those losing lines about 2 : 1. Gold yardstick (rules alone, 177 verses):
F1 0.727 → 0.764, over-merge 165 → 134 — see `gold-score-2026-11-30.md`.

## Then

`run_all.py --update-baseline` was run on this text; the validators print every record
under `BOFM_FULL_REPORT=1` so the next comparison can diff them individually.

## Re-baseline 2 — AICTP main clause, a30 heads, crossing-arc repairs (same day, later)

Per-violation diff (`violation_diff.py`, deployed = HEAD 4c9c853 in a worktree,
candidate = the regenerated text). Gold yardstick F1 0.750 → 0.751.

| validator | count | new / cleared | verdict |
|---|---|---|---|
| polysyndetic verb chain | 318 → 312 | 0 / 6 | improvement |
| Rule 7, Rule 17_ud | 572 → 571, 23 → 22 | 0 / 1 each | improvement |
| compound coord | 2 → 2 | 0 / 0 | Alma 57:25 "and also the joy …" fixed by R-CROSS-N before commit |
| **Rule 5 (equivalence *or*)** | 76 → 78 (gate: 72 → 74) | 2 / 0 | **Alma 47:2** "they would not, / or the more part of them would not, obey …" — a *gapped* clause (m37 a/b), waiting on atu-method's gapping repair class; it had been hidden inside the AICTP join. **Alma 51:17** "or they should take up arms …" — a genuine alternative, not an equivalence: false positive of R5's same-POS heuristic (R5 is Category B, review-only). |
| Rule 10_ud | 6 → 7 | 1 / 0 | record names "mormon sent=17 drive → them" in the validators' own parse; not traced to a changed verse (the only *drive … them* change, Mosiah 10:20, keeps verb and object on one line) |
| participial phrases | 40 → 40 | 1 / 1 | Alma 17:13 "trusting in the Lord …" now its own line after the a30 split |
| Rule 18_ud, Rule 23_ud, Rule 28 | equal | 1/1, 6/6, 2/2 | record re-wording at equal counts (Rule 23: the known line-mapping artifact) |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 3 — 2026-12-01: AICTP parataxis, expletive subjects, a32 anchors, R-VOC

Per-violation diff (`violation_diff.py`, deployed = HEAD c1933d4 in a worktree,
candidate = the regenerated text). Gold yardstick F1 0.752 → 0.776 (over-merge 145 → 128,
over-split 69 → 70): of the gold verses that change, 17 new breaks match the gold, 1 does
not (Alma 32:34, an a32 later member the gold joins), none lost. 161 verses change, none
lose a line.

| validator | count | new / cleared | verdict |
|---|---|---|---|
| Rule 7 | 571 → 560 | 0 / 11 | improvement |
| m4 subject orphan | 31 → 30 | 0 / 1 | improvement |
| **Rule 15 vocative** | 236 → 238 | 2 / 0 | **intended, a35**: 1 Ne 7:17, Alma 18:41 "saying: / O Lord, …" — the vocative opens the address (R-VOC repair; the parser had tagged "O Lord" the object of "saying"). a35 supersedes Rule 15's own-line requirement |
| **Rule 17 (both)** | 2 → 4, 22 → 24 | 2 / 0 each | **intended, a32**: Mormon 9:7 "say that they are done away, / that there are no revelations …", Mosiah 26:26 "know that I am the Lord their God, / that I am their Redeemer" (gold agrees), Helaman 5:24 — later members of a *that*-series |
| **Rule 5** | 78 → 80 | 2 / 0 | false positives of its same-POS heuristic: Alma 54:11 and 3 Ne 28:37 are independent "it"-clauses ("or it supposeth me that thou art a child of hell") |
| according-to (ep_01) | 7 → 8 | 1 / 0 | the validator's own "ambiguous: discourse-context-needed" class |
| Rule 1 | equal | 1 / 1 | the validator's own "SKIP line_map artifact" |
| Rule 23, Rule 28 | equal | 4/4, 2/2 | re-wording at equal counts (known line-mapping artifact) |

Tried and reverted before commit: excluding *after/when* complements from the AICTP main
clause (merged Alma 14:14 into 45 words); the expletive rule for every "there" (split
"and there build up …", 3 Ne 7:12); a nesting-blind a32 anchor (Moroni 10:19, Alma 7:20,
Helaman 10:11, Alma 33:23, 1 Ne 18:20, 1 Ne 13:28 — each now guarded structurally).

Then `run_all.py --update-baseline` on this text.

## Re-baseline 4 — 2026-12-01: canon R21 implemented; R-CC, R-THERE repairs

Per-violation diff vs HEAD 564ff7e. 8 verses change, none lose a line; no gold verse
changes.

| validator | count | new / cleared | verdict |
|---|---|---|---|
| **frame-predication merges** | 7 → 9 | 2 / 0 | **intended, canon R21** (Participial Absolute Integrity, Category A, active; "applier not yet implemented" until now): Mosiah 18:12 "Alma took Helam, / he being one of the first, / and went …", 29:42 "…the first chief judge, / he being also the high priest," — a subject-bearing absolute stands on its own line |
| polysyndetic verb chain | equal | 1 / 1 | the 18:12 series *took / went / cried* is now interrupted by the R21 absolute line — R21's consequence |
| Rule 28 | equal | 1 / 1 | record id swap |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 5 — 2026-12-01: a38 camera angle live (a39: "Ship all three")

Per-violation diff vs HEAD 5737a32; 144 verses change, none lose a line.

| validator | count | new / cleared | verdict |
|---|---|---|---|
| frame-predication merges | 9 → 20 | 11 / 0 | **intended, a38 S2**: a fronted *when / after* frame now stands apart from its main clause when a new character takes over |
| severed complement (both) | 1 → 6 · records 16 → 17 | 6 / 0 | **intended, a38 S2**: "And it came to pass that when Alma had made an end of speaking these words, / the people began to be more astonished" (Alma 12:19; also 22:17, Enos 1:12, Mosiah 26:14, 3 Ne 18:38) — the validator reads the whole AICTP *that*-clause as one complement |
| Rule 17 complement integrity | 4 → 5 | 1 / 0 | **intended, a38 S1**: Ether 12:41 "…seek this Jesus…, / that the grace of God … may be and abide in you" — a purpose clause with a new subject |
| Rule 6, Rule 7, Rule 10, Rule 15 | 116 → 109, 559 → 548, 7 → 6, 238 → 237 | cleared 7, 12 (1 new), 1, 1 | improvement |
| insomuch-that (both), Rule 28, Rule 23 | down or equal | swaps | a38 S1 splits at *insomuch that* move records |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 6 — 2026-12-01: a53 law-decided places (R-REL, four pin joins)

Per-violation diff vs HEAD 5fbbef1; 15 verses, each a join the framework requires.

| validator | count | new / cleared | verdict |
|---|---|---|---|
| Rule 19 (relatives) | 1001 → 1013 | 12 / 0 | **intended**: R-REL keeps a relative with its light pronoun ("feed them that oppress thee", "do good to them that hate you"). The validator still enforces the cataphoric PRON/DET *split* the fabric retired (canon text pending a48) |
| Rule 7 (purpose) | 548 → 549 | 1 / 0 | **intended**: 1 Ne 11:7 "for a sign, that after thou hast beheld …" — the content of "sign", joined per Stan's group-A law; R7 also predates a21 |
| Rule 10, Rule 17 | 6 → 5, 24 → 23 | 0 / 1 each | improvement |
| Rule 1, Rule 28 | equal | 1 / 1 | record swaps |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 7 — 2026-12-01: a53 Class 3 (21 pin joins become breaks)

Per-violation diff vs HEAD c8c6afa; 17 verses, 21 new breaks (`apply_pin_class3.py`, criterion in [`a53-class3-criterion-2026-12-01.md`](a53-class3-criterion-2026-12-01.md)).

| validator | count | new / cleared | verdict |
|---|---|---|---|
| Rule 5 (equivalence *or*) | 80 → 81 | 1 / 0 | **intended**: 3 Ne 13:25 "what ye shall eat, / or what ye shall drink" — flagged as review only (both members over 4 words); Rule 5's own substitution test fails ("what ye shall eat, *that is to say* what ye shall drink"), so it is disjunction, not restatement |
| Rule 28 | equal | 1 / 1 | record swap (3 Ne 17:14, line numbers moved) |
| all others | equal | 0 / 0 | — |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 8 — 2026-12-01: a54, heightened-speech series lines on (`BOFM_A53H=sib`)

Per-violation diff vs HEAD 13ef17e; the 44 verses of [`a53-class2-register-sheet-2026-12-01.md`](a53-class2-register-sheet-2026-12-01.md).

| validator | count | new / cleared | verdict |
|---|---|---|---|
| M4-BoFM-1 subject orphan | 29 → 31 | 3 / 1 | **intended, a54**: 3 Ne 20:41 "Depart ye, depart ye, / go ye out from thence, / touch not …"; Moroni 7:45 "… / seeketh not her own, / is not easily provoked …" — series members share their subject by design (a30); the check predates a30 (its retirement is in a48) |
| EP-01 *according to* | 8 → 9 | 1 / 0 | **defect, carried**: 2 Ne 31:13 "yea, by following your Lord and your Savior down into the water, / according to his word," — a knock-on: once *witnessing* is its own line, the comma before *according*, which the parser hangs on a later clause, cuts the *following* clause in two. A general fix (a comma rides with the clause it sits inside) was built and rejected: it changed 26 verses, most for the worse ("verily / I say"; "from whence / they were taken"). To be fixed as a class |
| participial phrases (records only) | 40 → 41 records | 1 / 0 | length review flag (Mosiah 15:9), not a placement |
| Rule 7, polysyndetic chain | 549 → 548, 310 → 309 | 0 / 1 each | improvement |
| Rule 23, Rule 28 | equal | 1 / 1, 2 / 2 | record swaps |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 9 — 2026-12-01: N=3 cliff (Stan, Mosiah 18:1)

Per-violation diff vs HEAD 53d61ba; 87 verses (79 live): in a run of three or more coordinated verbs, a member with its own adjunct keeps its line (framework §2.1).

| validator | count | new / cleared | verdict |
|---|---|---|---|
| Rule 12 compound verb | 4 → 5 records | 1 / 0 | **intended, false flag**: Alma 19:3 "Ammon did as he was commanded, / and went in unto the queen" — *did* is the main verb *do*, not an auxiliary shared with *went* |
| Rule 27 (*insomuch that*) | 56 → 57 | 1 / 1 | **intended, false flag**: Alma 62:38 "Moroni marched forth on the morrow, / and came upon the Lamanites, insomuch that they did slay them" — the parser hangs the result clause on *marched*; it is the result of *came upon*, on its line |
| Rule 5 (equivalence *or*) | — | 0 / 0 after the fix | Alma 12:31 "placing themselves in a state to act, or being placed …" was split by the first build; an *or*-joined member is now left to BOFM-R5 and stays on one line |
| polysyndetic chain, Rule 7 | 309 → 293, 548 → 547 | 2 / 18, 0 / 1 | improvement |
| Rule 23, Rule 28 | equal | 2 / 2 each | record swaps |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 10 — 2026-12-01: a48 (retraction log ratified; BOFM-M4-1 and BOFM-R19's PRON/DET split superseded)

No text change. Two validators change what they enforce, by ruling:

| validator | count | verdict |
|---|---|---|
| Rule 19 (relatives) | 981 → 6 | **ruled, a48**: the PRON/DET-head STRONG-SPLIT branch is superseded by framework §2.1 restrictive relative clause binding; the 975 records it no longer reports were the retired split |
| M4-BoFM-1 subject orphan | 31 → out of the gate | **ruled, a48**: BOFM-M4-1 is superseded (retraction log 2026-05-17); `run_all.py` RETIRED; the file stays on disk for the record |

Then `run_all.py --update-baseline` on this text.

## Re-baseline 11 — 2026-12-01: a47 (BOFM-R19 reads bare `relcl`; canon Exclusions 9 and 11 implemented)

No text change. Rule 19: 6 → 5 — the a47 change adds one STRONG-MERGE (2 Ne 9:1, a line-map artifact) and the newly implemented Exclusions 9/11 route it and the Alma "Pachus" row (gap 9) to REVIEW. REVIEW 2583 → 2813 (the bare-`relcl` relatives). Audit: [`a47-audit-2026-12-01.md`](a47-audit-2026-12-01.md).

Then `run_all.py --update-baseline` on this text.
