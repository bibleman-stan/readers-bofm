# SEAM_INPUT_GUARD=SUBJ: the input-break guard's SUBJ tag, built (default off)

**Origin.** The design is `2-evidence/input-break-guard-design-2026-12-05.md`, revision 2 (e18df85). atu-method's §7.3 re-audit of that revision (`atu-method/4-process/records/audit-input-break-guard-2026-12-06.md`, "Revision 2 re-audit") cleared SUBJ to build, PASS-WITH-CHANGES. **Only SUBJ is built.**
- TRAIL_BARE stays blocked (N1, N3; w149 with Stan).
- TRAIL_DEP is out of the design.
- Naming either in `SEAM_INPUT_GUARD` stops the run at import.

**Nothing ships from this commit.** The switch is off by default, and the edition's build is byte-identical (§4). Shipping SUBJ needs atu-method's two lenses on the reach below. Then it goes through `switch_gate_hold.py` with its own release list. The re-audit's T1, the union with the held list on disk, is in that script since c751bec.

**Where things are.**
- The build is in `5-machinery/scripts/seam_sim.py`. The reach script is `5-machinery/scripts/input_guard_reach.py` (read-only).
- The frozen fixtures are in `5-machinery/scripts/calibration-fixtures.json` (27 verses added).
- In bom-reader-private:
  - the probes are in `05-scripts/input-guard-subj-2026-12-06/`;
  - the run logs, the before/after lines and Skousen beside every changed line are in `reviews/input-guard-subj-2026-12-06/` (the file the private sites list).
- Only Skousen counts appear here.

---

## 1. The build

**The switch.** `SEAM_INPUT_GUARD=SUBJ`, default empty (seam_sim.py l.5891).

**The pass.** `input_guard_join` (l.6193) runs in `_simulate_inner` (l.6275) after the input passes. Those passes (`g1_join` … `w99_join`, now `_input_passes`, l.6284) are unchanged. The guard runs before GEN_MOVE and the layout (`_layout_tail`, l.6040).
- **It judges INPUT lines,** not published ones: the generator's `v4-assembled` lines as they stand after the input passes. It judges each input break once, on its own two input lines. A kept join is laid out by the normal splitter; there is no new splitting logic.

**The detector.** `subj_cut` (l.5912) fires when:
- the break is no candidate seam;
- the last word before it lies inside a subject (`nsubj` / `csubj`) that sits wholly before the break;
- that subject's predicate head is after the break, in the same parser sentence.

The head chain is walked up from the last word, so a relative or an aside inside the subject is found. `input_guard_sites` (l.5945) calls it only at no-candidate breaks. **The assert is inside `subj_cut`:** called at a candidate seam, it raises, and the calibration plants such a call (§2).

**V0, the protections** (`_guard_protections` l.5964, `guard_protected` l.5999). A protected verse is never joined; its site is logged as "V0 protected". These count as protections:
- the final pins and `stan-overrides.json`;
- `data/text-files/v4-editorial/overrides.json`;
- the holds in `edition-flags.json`;
- **`ud-fold-held.txt` and `switch-gate-held.txt`;**
- DASH_HELD, and publish_edition's DRIFT_HELD (imported, so there is one list);
- every seam_sim `*_HELD` set (a verse, or a verse and band);
- any line holding a verse marker (a cross-verse line);
- **the frozen pre-guard review list:** the verse's own guard-off layout. If that layout puts the verse on OUTER_REVIEW or W102_REVIEW for this band, it is V0.

**Trials** (`guard_trial`, l.6048). A trial lays the verse out with one join (or none), through the same tail `_simulate_inner` uses.
- **Everything is snapshotted and restored around every trial** (`_guard_snapshot`, l.6016). That covers every module-level set, list and dict of seam_sim and seam_probe, including:
  - the review lists OUTER_REVIEW, W102_REVIEW, OUTER_SHUT and W102_REVIEW_BROAD;
  - the report logs SPLIT_DROPS, DO_AS_REVIEW, PART_REVIEW_LIST and W99_JOINED, and every other log.

  The scalars `PAIR_SCORE_LIVE`, `M119`, `R7INF`, `CURRENT_BAND`, `CURRENT_SENTS` and `CURRENT_VERSE` are restored too. The veto's own `score` calls are wrapped the same way.
- **Re-entrancy.** A trial never calls `simulate()`; it replays `_simulate_inner`'s tail. So `simulate`'s `finally`, which sets `PAIR_SCORE_LIVE` back to True, cannot fire inside an enclosing pair-score round. `GUARD_TRIAL` turns the pass off inside a trial.

**The veto** (`guard_veto`, l.6102; `guard_judge`, l.6182). Each join is judged against the guard-off layout `out0` alone, in this order:

| | condition |
|---|---|
| V1 | every `out0` break outside the joined span is unchanged |
| V2 | every `out0` break inside the span, other than the joined one, survives |
| V3 | every break the join adds inside the span is a candidate seam and passes `score` on its own two lines. **SEAM_G4 is not applied** (see the table in §2) |
| V4 | the trial puts the verse on the review list, or leaves a span line past 35 syllables: review |
| V4b | an added break with no S-a type, while the span is over 25 counted words and within 35 syllables. An S-a break is exempt |
| V5 | for a join-default tag only: the breaks with the join are a subset of those without it. No built tag is a join-default, so V5 is calibrated by planting |
| V6 | no span line holds two independent clauses that the input kept on different lines |

**How V6 works now.** Each word is mapped to its independent clause through its head chain (`_indep_clause`, l.6078). An independent clause is a root, or a `conj` / `parataxis` with its own subject that hangs on one. The parser sentence is the floor: a word whose chain breaks keys on its sentence. "Kept apart" means no input line held words of both clauses.

**Several joins in one verse.** Accepted joins are applied together only if two conditions hold:
- no two of them are adjacent (a run of three input lines goes to review);
- the combined layout equals each join's own.

Otherwise the verse goes to review with no join.

**The review queue.** A vetoed join keeps the published lines: the engine does not join. The site goes to the v3/v4 queue, the input-guard-review output, beside the review-held output in the run folder. Every detector site and its verdict goes to the input-guard output.

## 2. The re-audit's items that touch SUBJ, and where each is applied

| item | applied |
|---|---|
| no-candidate assert inside the detector, with a planted firing (N4 / N5) | `subj_cut` raises at a candidate. Calibration (1) plants a call at a candidate in Ether 2:12 and requires the raise |
| V6 under-fires at 1 Ne 4:35 | head-chain clause mapping with the parser-sentence floor. "which I spake. / Now Zoram was the name" is now a must-not: VETO V6, both bands |
| re-entrancy: a guard-off flag; `simulate` resets PAIR_SCORE_LIVE in its finally | `GUARD_TRIAL`; trials bypass `simulate()`. Calibration (6) runs a trial with PAIR_SCORE_LIVE False and requires it still False after. Calibration (7) requires the pass to be off inside a trial |
| replace 1 Ne 19:1 (protected by the switch gate) | **3 Ne 12:22** "whosoever shall say, Thou fool, / shall be in danger of hell fire". It is unprotected; the engine's bar fires there; and SUBJ's own shape holds, so only the candidate check keeps the guard off it. It can fail |
| assert in calibrate: Hel 9:36 (V4b's S-a exemption), the V1-V6 fixtures, ANCHORS_SPLIT unchanged | all in `calibrate_input_guard`. Hel 9:36 must pass with its span inside V4b's size window (26 words, 35 syllables), so only the exemption keeps it. Every ANCHORS_SPLIT verse is laid out guard-on and guard-off and must be equal in both bands |
| V3 calibrated only on a false veto (Alma 20:23, SEAM_G4) | **choice (a): G4 is dropped from V3.** G4 is uncleared, its own calibration never runs in a trial, and its one corpus fire was the false veto. Alma 20:23's forced trial now passes, and no tag would join that site (a speech frame). V3 is calibrated by planting on Ether 2:12: a break at the barred "whatsoever nation / shall possess it", and one at a no-candidate point inside the subject. Both must give VETO V3 |
| V4 and V5 need fixtures | V4: 2 Ne 6:4 "unto you. / And I speak" (REVIEW V4). V5, planted: Hel 9:36's join judged as a join-default must give VETO V5, and Ether 2:9's pure join must still pass |
| snapshot OUTER_REVIEW and the report logs around every trial | every module container (§1). Calibration (6) runs 2 Ne 6:4's trial, which does write the review list, so the restore is tested. It requires the verse to be off the list afterwards, and every container equal to before |
| §3: input lines or published lines; name the queue file | the guard judges INPUT lines (§1); the input-guard-review output. Both are now in the design note's §3 |
| V0 = pins, holds (incl. `ud-fold-held.txt` and `switch-gate-held.txt`), overrides, review lists frozen pre-guard | §1 |
| Skousen beside every changed line; the three SUBJ breaks of his are m105 counter-evidence for the gold pilot | §5 (counts) and the private table |

## 3. Calibration (`calibrate_input_guard`, under the switch)

Every fixture is asserted on its frozen tree, `calibration-fixtures.json`, frozen 2026-12-06 on the live parse. Verdicts are for the read-aloud band on the shipped flags. When a shipped switch or a parse fix changes a verdict, the assert message says to re-derive the fixture.

| check | sites | result |
|---|---|---|
| planted detector assert | Ether 2:12, a candidate offset | raises |
| must-finds: detected, and the veto passes them | the nine unprotected sites: Ether 2:9, Ether 2:12, 2 Ne 24:18, 3 Ne 1:7, Alma 42:27, 3 Ne 18:25, 3 Ne 23:3 (pure joins); Alma 5:40, Hel 9:36 (join + re-split) | all pass. Each live verse is also judged; a change, or a protection, is printed as a calibration note. None printed |
| no-candidate must-nots: the detector runs there and must not fire | Mosiah 26:32, 3 Ne 11:33 (S-f resumptions); 1 Ne 4:19; Alma 7:18; 3 Ne 24:1; Alma 16:2; Hel 4:7 (RANGE, replacing Hel 8:16); Ether 2:13 and 2:7 (held for w147) | each is asserted to be no candidate (so it can fail), then not detected |
| bar must-nots | Mosiah 27:31; 3 Ne 12:22 (replaces 1 Ne 19:1) | candidate, barred by `score`, never judged |
| veto fixtures (forced trials) | V1 Alma 10:17, Alma 47:11; V2 1 Ne 10:13, 1 Ne 11:27; V4 2 Ne 6:4 "unto you. / And I speak"; V4b 2 Ne 6:4 "are to come; / wherefore", Mosiah 2:8; V6 1 Ne 4:35 at both of its breaks | each gives its verdict |
| V3, V5 planted | Ether 2:12 (V3, two plants); Hel 9:36 and Ether 2:9 (V5) | VETO V3 twice; VETO V5; pass |
| trial restore, re-entrancy | 2 Ne 6:4; Ether 2:9 | no trace; the pass is off in a trial |
| Stan's lines | all 10 ANCHORS_SPLIT verses, both bands | unchanged |
| engine-made breaks | 1 Ne 7:12, 1 Ne 6:6 | no guard site |

The full engine calibration passes with `SEAM_INPUT_GUARD=SUBJ`. The tail of that run:

```
calibration: SEAM_INPUT_GUARD passed - planted detector assert; 9 must-finds; 9 no-candidate and 2 bar must-nots; 9 veto fixtures + V3 and V5 planted; trial restore and re-entrancy; 10 ANCHORS_SPLIT verses unchanged in both bands
...
SEAM_INPUT_GUARD (SUBJ): 13 verses with a detector site; by band and verdict {('oral', 'V0 protected'): 4, ('oral', 'pass'): 9, ('silent', 'V0 protected'): 4, ('silent', 'pass'): 9} (the input-guard output; the v3/v4 queue: the input-guard-review output, 0 rows)
...
must-join mosiah 18:32 oral: joined [Stan's Mosiah 18:32 line (R7INF's must-join is gated)]
must-join mosiah 18:32 silent: joined [Stan's Mosiah 18:32 line (R7INF's must-join is gated)]
class check INV_COP (live v5 cuts, fronted predicate / inverted copula): 1 - alma 26:5 'he field was ripe, and blessed / are ye, for ye did thrust in t'
exit 0
```

A second run on the final code reproduced the first SUBJ run exactly (`diff -r` over every output file).

## 4. The default build is byte-identical

The default build was run with `edition-flags.json` as shipped and the switch unset. Every output file was diffed against the same build of 6c99cd9 (`diff -r` over both band folders and every log and list): **identical**. The guard's code runs only when the switch is on. Splitting `_simulate_inner` into `_input_passes` and `_layout_tail` changes no step and no order.

## 5. Reach: default build vs SUBJ, both bands

**Detector sites.** 13 verses, in both bands.

**9 pass.** These are the design's nine unprotected sites, with no others. In each, the default build's lines equal published v5 in the read-aloud band:

| verse | published (v5) | with SUBJ |
|---|---|---|
| Ether 2:9 | and whatsoever nation shall possess it / shall serve God, | and whatsoever nation shall possess it shall serve God, |
| Ether 2:12 | and whatsoever nation shall possess it / shall be free from bondage, and from captivity, and from all other nations under heaven, | one line (21 words, 34 syllables) |
| 2 Ne 24:18 | All the kings of the nations, / yea, all of them, lie in glory, / every one of them in his own house. | All the kings of the nations, yea, all of them, lie in glory, / every one of them in his own house. |
| 3 Ne 1:7 | and the people who believed / began to be very sorrowful, | and the people who believed began to be very sorrowful, |
| Alma 5:40 | For I say unto you that whatsoever is good / cometh from God, and whatsoever is evil cometh from the devil. | For I say unto you that whatsoever is good cometh from God, / and whatsoever is evil cometh from the devil. |
| Alma 42:27 | Therefore, O my son, whosoever will come / may come and partake of the waters of life freely; | one line (17 words, 24 syllables) |
| Hel 9:36 | … know nothing concerning the matter save it / were given unto me by the power of God. | … know nothing concerning the matter / save it were given unto me by the power of God. (an S-a re-split) |
| 3 Ne 18:25 | and whosoever breaketh this commandment / suffereth himself to be led into temptation. | one line (12 words, 24 syllables) |
| 3 Ne 23:3 | And all things that he spake / have been / and shall be, … | And all things that he spake have been / and shall be, … |

**The silent band** gives the same lines, with one exception. In 2 Ne 24:18 the silent default build has "yea, all of them, lie in glory, every one of them in his own house." as one line. The join re-splits it to the read-aloud layout above.

**4 are V0** (protected, untouched):
- 2 Ne 31:19 (UD fold);
- 3 Ne 19:4 (an override, and the switch gate);
- Alma 32:13 (an override);
- Ether 1:3 (the switch gate).

**3 Ne 4:30.** The design's fifth protected site is no guard site on this base. The input passes that run before the guard already join "and the God of Jacob, / protect this people" on the live parse. The verse stays at its published lines through `ud-fold-held.txt`.

**Review queue.** Empty: no detector site was vetoed.

| | read-aloud | silent |
|---|---:|---:|
| verses changed | 9 | 9 |
| breaks removed | 9 | 9 |
| breaks added (re-splits) | 2 | 3 |
| removed breaks where Skousen joins | 6 | 6 |
| removed breaks where Skousen breaks | 3 (1 of them "forced") | 3 (1 forced) |
| added breaks where Skousen breaks | 2 (1 forced) | 3 (2 forced) |

A Skousen break counts as **forced** when his two lines there, joined, would pass 88 characters (w147's caveat: his sense lines never do).

**Skousen at the removed breaks.** He breaks at 3 of the 9: the three sites the re-audit names under S5. Each site's mark is private-side.
- **These three are counter-evidence on m105, for the gold pilot (w29).** They are not divergences under a source-grounded bar (atu-method S5).
- One of the three is forced by his line length.
- The reach script's own calibration requires the changed verses to be exactly the logged passes, band by band, and it held.

## 6. Open

1. **Shipping SUBJ** needs atu-method's two lenses on §5. Then `switch_gate_hold.py` with SUBJ's own release list, built on the gated release build.
2. **The four V0 sites** are rerun when their protection lifts: 2 Ne 31:19 (UD fold), 3 Ne 19:4 and Alma 32:13 (overrides), Ether 1:3 (switch gate).
3. **Several joins in one verse.** The path is built, but no corpus verse has two SUBJ sites, and there is no fixture for it.
4. **V6 is not recounted.** The design measured 240 V6 vetoes over its 1,160 forced trials with the old stand-in; the new head-chain V6 has not been recounted over them. SUBJ's nine sites do not reach V6.
5. **G4 and V3.** With G4 dropped from V3, a future bar tag that relies on G4 must bring G4's own calibration (the re-audit's option (b)).
6. **TRAIL_BARE** waits on N1 (a2's reach over a focusing *even*) and N3 (the slot test's calibration), w149 with Stan. TRAIL_DEP's sites wait on w148 and w147.
