# Open Work — readers-bofm

Work Claude owes that is **not** a decision for Stan. Decisions waiting on Stan are in
[`Pending-Decisions.md`](Pending-Decisions.md); decisions made are in
[`Decision-Log.md`](Decision-Log.md). "Nothing pending" there never means nothing is
left to do here (Stan, 2026-12-02: *"i thought you said there was nothing pending, but
you still haven't built m90 yet...?"*). An item leaves this file when its commit lands;
say which commit.

Last checked against the repo: 2026-12-02.

## Before Stan judges the w37 simulation (`5-machinery/scripts/seam_sim.py`)

1. ~~m90 backward containment is not in the simulation~~ — **built** (`bc_fails`, `SEAM_BC=1`,
   reach 1, `[ours]`): a new line's third-person pronoun needs a possible antecedent before it on its
   own line or on the line just before, or the same pronoun there (chain-continuity). Not tested:
   "it" (mostly non-referential here), reflexives, a pronoun heading a relative ("they that …"),
   anaphoric demonstratives ("these things") - a gap, listed. Calibrated: 2 Ne 7:4 "/ he waketh"
   refused; Alma 44:15 "their" (many) passes. Refuses 17 verses' breaks book-wide (e.g. 1 Ne 17:43,
   2 Ne 16:9, Moroni 7:48); none in Mosiah; every anchor holds. Reach counts the simulation's
   OUTPUT lines (checked after layout, refused breaks re-laid). Measured (atu-method on aaebb10):
   reach 1 rejoins 21 verses, reach 2 rejoins 3, reach 3 none; at reach 2 and 3 the must-find
   2 Ne 7:4 is no longer refused ("house of Israel" two lines up counts as a possible antecedent),
   so reach 1 is adopted by atu-method's rule. An addressed noun (a vocative phrase, or apposition
   to thee / thou / you / ye) is never an antecedent (atu-method on 560101a); with it, reach 1
   rejoins 27 verses, and reach 2 still loses 2 Ne 7:4 to "word" and "season" two lines up (no
   animacy check, by atu-method's choice), so reach 1 stays. m90 closed on atu-method's side.
   **The way to reach 2 (not built; only when worth its calibration):** an animacy test for
   he / him / she / her only - the antecedent must be a proper noun, a word on a closed person-noun
   list, or a quantifier, never "word" / "season"; they / them unchanged (collectives: "people …
   they"). A reach that runs past the verse start passes
   (the previous verse is not in view) - a gap, listed.
2. ~~A short time phrase left alone on a line~~ — **done** (wiki w54): the frame is re-attached
   to the clause it opens in the simulation (`repair_frame_time`; the live parse is a61's), and
   the time-frame point scores only the break before the frame. Mosiah 18:7 is whole again.
3. **Lines that run from the end of one clause into the next** — atu-method ruled m99: a check,
   not a guard or weight; classify and fix the engine. Fixed: the complement bar now needs its
   governor on the line (1 Ne 18:22), the speech-frame bar releases a filled "said" slot
   (1 Ne 7:16; calibrated on Alma 44:17), the shared-auxiliary bar covers a bare first member,
   a shared postmodifier on a pair is listed as undecided (Mosiah 2:11 "a ruler and a king over
   this people"). 58 -> 32 straddling breaks; the rest are listed in the classifier output
   (scratch `classify_straddle.py`). Mosiah 2:11 "kept / and preserved" still splits: the parse
   hangs "to serve you" on "kept" (a61). **Open:** atu-method read "bare" as "no auxiliary of its
   own"; the framework (§2.1, m37 (c)) says "with no complement or adjunct of its own". The sim
   keeps the framework's wording until atu-method rules (its reading would join 89 Mosiah breaks,
   e.g. 18:23 "observe the sabbath day, / and keep it holy").
4. **Rank-first selection loses breaks Stan made** (1 Ne 19:10, Jacob 3:3, Mosiah 3:5).
5. **a70's v3 readers ran on Mosiah only.** Other books' unclassified relatives are not
   split (1 Ne 19:10: 6 of Stan's 11 breaks).
6. **`boundary_matrix.py` grades the pre-w37 matrix** (clause sites only, no size). The
   wiki's matrix page now describes the w37 design. The self-consistency audit runs, but
   it cannot judge phrase-level breaks.

7a. **Stan's reactions on Mosiah 18 (2026-12-02) are calibration data, not fixes**
   (Stan: *"just my reactions; i don't want to swat flies; i want you to have some data to
   feed into criteria/weights"*). In `seam_sim.py` as anchors / must-nots. Status (m100 build):
   - **met:** 18:7 joined (w54 + the frame repair); 18:10 "/ as a witness before him" split
     (S-h, framework m100; "being baptized / in the name of the Lord" also qualifies and is a
     named row on the sheet, not taken).
   - **missed:** 18:9 "/ even until death" (w53 needs the parse to hang it on "stand": a61);
     18:9 "at all times and in all things" (should resolve once that seam opens).
   - ~~Mosiah 2:21's a19 join splits at onset 14~~ — **fixed** (atu-method on 05a652c): at a
     join-default site only the positive signs (D3, D4, D5) count, against 2, or 1 past onset 14
     (framework §2 step 3); all seven a19 joins hold.
   - ~~18:10 pair weight~~ — **done**: atu-method m101 applied (framework f0ac7f9), on by default
     since its calibration gate passes (18:10 fires; 18:9, 1 Ne 4:32, Hel 5:26, 3 Ne 19:14,
     Alma 62:36, 3 Ne 12:43, 2 Ne 14:1 do not). 12 joins book-wide:
     [`2-evidence/m101-pair-sites-2026-12-02.md`](2-evidence/m101-pair-sites-2026-12-02.md).
   - **Irregular pasts lemmatized as themselves** (slain, slew, withstood, rent, borne, forsaken,
     awoke, swore, stricken, clave, wrung, brake, sware: 210 tokens) are repaired where the
     simulation loads the parse (`irregular_pasts.py`). Writing them into `v0-cache-conllu`
     changes what the live generator reads, so it goes with the shipping gates (item 9).
   - **S-h candidates the verb list holds back** are written to `sh-suppressed.txt` in each run for
     review (264 in Mosiah).

## After Stan judges the simulation, before anything ships

7. **a61 aimed parse check** — **run** (Stan, via atu-method: *"then what are you waiting for"*):
   two line-blind UD readers on 16 queued verses; 34 corrections both agreed on, all passing the
   tree-validity gate, in `data/text-files/v3-adjudication/a61-parse-overlay.json`
   (`5-machinery/scripts/a61_merge.py`). The SIMULATION reads it; writing it into `v0-cache-conllu`
   waits for the shipping gates. **Round 2 queue:** Mosiah 18:30 ("eyes" made the predicate of
   "are they"), Alma 56:51 (two subjects on "began"; "and" hung on it), 2 Ne 24:4 / 24:2 / 24:19 /
   3 Ne 23:6 tokens the readers split on, and the extras the readers flagged outside their questions
   (Mosiah 18:13 "as a testimony that", Mosiah 2:11 "kept", 2 Ne 24:12 "O Lucifer", 3 Ne 23:6
   "he said").
8. **a68: the 166 held verses** get the restored parse, then are measured.
9. **Shipping gates:** `violation_diff.py` (a7's per-violation set-diff; built) on the
   candidate; `quality_meter.py`; a7's re-baseline from a known-good state (never done; the
   baseline has not controlled since 2026-05-29); bump `sw.js`; verify the live site.

## Older loose ends

10. **a47 follow-ups** ([`2-evidence/a47-audit-2026-12-01.md`](2-evidence/a47-audit-2026-12-01.md)):
    `data/parses/llm-direct/2nephi.conllu` has 8 sentence blocks with restarted token IDs;
    `validate_severed_complement_ud.py:118` and `validate_frame_predication_merges_ud.py:143`
    still match only `acl:relcl`; Rule 17 precedence is unimplemented in
    `validate_rule_19_ud.py`.

## Stan's own (not Claude's to do)

- a25 (b): restrict or rotate the old Google API key in the Google console.
- a28: audio stays hidden until you decide whether the edition has audio.
