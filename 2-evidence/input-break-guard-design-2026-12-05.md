# Design note, revision 2: the input-break guard (§7.3 gate before code)

**Status (2026-12-06): SUBJ is built, default off** (`SEAM_INPUT_GUARD=SUBJ`), after atu-method's re-audit of this revision cleared it (PASS-WITH-CHANGES). The build, its calibration and its reach are in `2-evidence/input-guard-subj-2026-12-06.md`, with how each of the re-audit's should-fix items was applied. TRAIL_BARE stayed blocked (N1, N3) until w149 (c) was ruled. atu-method's build order 6 then had it built, with a RANGE tag for w147 (a)'s verb-hung ranges, both default off: `2-evidence/w147-w149-build-order-6-2026-12-06.md`. Nothing ships until the gate and `switch_gate_hold.py` run on each tag's release list.

Revision 1 (f349c7f) went to atu-method's §7.3 audit. The record is `atu-method/4-process/records/audit-input-break-guard-2026-12-06.md` (atu-method 2a101d3; ledger INPUT_BREAK_GUARD, INPUT_BREAK_BARS_UNCALIBRATED). The verdict:
- **SUBJ: pass with changes.**
- **TRAIL_BARE: blocked** until w53's slot test runs first.
- **TRAIL_DEP: fail.** It is removed from this note.

This revision makes every blocking change (B1 to B4) and every should-fix change. §7 maps each audit item to where it is answered.

This note answers atu-method's ledger entries ETHER2_ENGINE_BATCH and UNLICENSED_INPUT_BREAK (`atu-method/2-evidence/bofm-cleared-switches.json`). It also answers the gate FAIL of the earlier design, SEAM_REWEIGH_JD ("no displacement veto"; `2-evidence/reweigh-input-breaks-design-2026-12-05.md`).

**What was measured, and where.** Every count is rerun on the current release base: main at b05a2d6 (014152d's twelve switches plus the 1 Ne 16:17 release), with a UD-fold release that another session had staged in the working tree during the run (`5-machinery/scripts/ud-fold-held.txt` at 852 verses). That is the shipped switches as `5-machinery/scripts/edition-flags.json` lists them (70 flags), v5 as published, the live parse, and the read-aloud band. Revision 1 used 862c310's 58 flags. The scan also runs a prototype of the guard, built as §3 specifies.
- Scripts: `~/Dropbox/bom-reader-private/05-scripts/input-break-guard-2026-12-05/`. Revision 2's scan is the input_break_guard_scan2 script there.
- Tables, and Skousen beside each fixture: `~/Dropbox/bom-reader-private/reviews/input-break-guard-2026-12-05/`.
- In this repo: counts only.

The scan's calibration is in-script, and a failure stops the run. It passed.

## 1. The problem, measured

`seam_sim.py` lays each verse out from the generator's input lines (`data/text-files/v4-assembled/`) and only splits them: `_simulate_inner` (l.5803) hands each input line to `split_line` (l.5060). Five passes run before that, and each re-examines input breaks for one bar only:
- `g1_join`;
- `inv_cop_join`;
- `line_end_join`;
- `lone_end_join`;
- `w99_join`.

Every other bar (`score` → `grammar_bar`) judges only the engine's own candidate seams inside a line. So an input break that another bar forbids, or that has no seam at all, goes through to the published text untouched.

| published breaks, read-aloud, on that base | breaks |
|---|---:|
| v5 | 18,829 |
| input (v4-assembled) | 12,768 |
| input breaks still in v5 ("kept") | 11,392 |
| made by the engine, or set by a pin or hold | 7,437 |

**Not input breaks** (confirmed by atu-method's hand count, answer to Q4):
- **1 Ne 7:12 and 1 Ne 6:6.** The engine forced these splits at the 25-word proxy, on lines of 33 and 35 syllables. That is within FW-SIZE-OUTER's bound. The route is OUTER_BOUND_WORD_PROXY, not this guard.
- **Ether 2:11 and 2:17.** These breaks are also engine-made.
- **What the guard reaches:** of the ETHER2_ENGINE_BATCH items, only Ether 2:7, 2:9, 2:12 and 2:13 are input breaks.

### Each kept input break, classified on its own two published lines

| class | test | unprotected | protected (§4) |
|---|---|---:|---:|
| OK | licensed, unbarred, and `split_line` on the window takes it | 7,136 | 2,031 |
| WEAK-M88 | licensed and unbarred, but not taken now. m88 keeps it | 266 | 187 |
| WEAK-JD | the same, at a join-default seam (all JD_PURPOSE: out under FW-KEEP-GOLD) | 89 | 42 |
| BAR | a candidate exists and `score` bars it | 911 | 365 |
| BAR-OFF | barred only by the default-off SEAM_G4 | 2 | 1 |
| NS-SUBJ | no candidate; a subject cut from its predicate | 9 | 5 |
| NS-EVEN | no candidate; the next line opens on *even* or *yea, even* | 119 | 30 |
| NS-SPEECH | no candidate; the line before ends on a speech verb | 8 | 4 |
| NS-OTHER | no candidate; residue | 111 | 76 |

**BAR is no trigger.** The engine's bar verdict is not used anywhere in the guard:
- Revision 1 read 42 sampled rows, and none was barred by the bar cited.
- 552 of the 911 unprotected rows are the speech-frame bar, mostly on direct quotations, which m33 licenses.
- Joined as a trigger, the prototype would have stacked two independent clauses on one line 234 times (V6, §3).

atu-method files the bar-flagged input breaks as one ledger class, INPUT_BREAK_BARS_UNCALIBRATED. Any later bar tag comes one per canon bar (answer to Q3):
- FW-BAR-NP ("how great / a number", 1 Ne 10:5);
- FW-BAR-CORREL ("were more righteous / than they", 3 Ne 9:13);
- FW-BAR-COMP, a fronted object included ("whither they went / no man knoweth", 3 Ne 8:16; "eateth and drinketh / my flesh", 3 Ne 18:29);
- FW-TEST-FWD, for an inverted speech verb cut from its subject ("Then said / I", 2 Ne 16:5).

Each such tag must be calibrated at input breaks before it is ever a trigger. Never a tag per verse. The postposed subject "written in this book / even a hundredth part" (3 Ne 26:6) goes to review.

**Routed, not guarded** (with atu-method's answers to Q2 and Q5):
- **RESTATE** ("into the borders of the land, / even into the city of Ammonihah", Alma 16:2) is a licensed w53 S-c. The candidate list gets the fix; nothing joins.
- **RANGE**, a *from … / even to …* range (Hel 8:16; Hel 4:7), is with atu-nlp-wiki. Published lines are held until it rules.
- ***yea*-led lines with no candidate** (26 *yea, even*; most of NS-OTHER's *yea* lines). The candidate list gets the fix first (FW-SEAM-SE). Where a1's conditions fail, a calibrated a1 tag may later join.
- ***even so*** (6) is a proportional frame or degree correlative.
- **TRAIL_DEP's sites** (E-PP-DEP, 51 unprotected, including Ether 2:7 and 2:13) are out of this note, pending two wiki questions:
  - does a phrase that carries a relative clause "predicate nothing" under w130? `_w130_phrase` refuses such phrases today;
  - does a direction particle fill w53's slot?

## 2. The tags

### SUBJ: no seam, and a subject cut from its verb (FW-RBAR-SUBJ, m105)

- **Count:** 9 unprotected sites. 5 more are in protected verses and untouched: 2 Ne 31:19 and 3 Ne 4:30 (UD fold), Alma 32:13 (override), 3 Ne 19:4 (override and switch gate), Ether 1:3 (switch gate).
- **The 9:**
  - Ether 2:9 "and whatsoever nation shall possess it / shall serve God";
  - Ether 2:12 (the same, before "shall be free from bondage");
  - 2 Ne 24:18 "All the kings of the nations, / yea, all of them, lie in glory". m105 bars "the break right after the subject's head before its aside";
  - 3 Ne 1:7 "and the people who believed / began to be very sorrowful";
  - Alma 5:40;
  - Alma 42:27;
  - Hel 9:36 "save it / were", which is also FW-BAR-CORREL's S-g bar;
  - 3 Ne 18:25;
  - 3 Ne 23:3.
- **Prototype (§3):** all 9 pass. 7 are pure joins and 2 re-split (Alma 5:40; Hel 9:36, an S-a re-split).
- **Skousen** (sense lines): counts for both tags together are in §7; the per-site list is private-side. His breaks at SUBJ sites are recorded as divergences under a ruled bar, not as misses (atu-method).
- **Changed from revision 1:** the a63 exclusion is deleted. m123 narrowed a63, and the exclusion contradicted the 2 Ne 24:18 must-find.

### TRAIL_BARE: no seam, a bare trailing *even*-phrase, after w53's slot test (B3, B4)

**Shape.** No candidate at the break. The next line opens on focusing *even* (not *yea, even*). The phrase that *even* marks:
- is led by a preposition;
- attaches back to a predicate before the break;
- has no dependent of its own (FW-SEAM-SH's count), so it is no S-h seam;
- holds no predicate.

**w53's slot test runs first (FW-SEAM-SC; B3)**, on the engine's own closed slot lists (`slot_of`: time, place, manner, extent). A goal phrase on a place noun has its slot filled by a direction particle (*forth*, *out*, *in* …) or by an earlier directional phrase (the audit's reading, pending the wiki):
- **slot filled:** S-c. The break stays.
- **slot unplaceable:** review, with published lines kept (m41).
- **placed and empty:** TRAIL_BARE may consider it.

**Counts.** Of 24 unprotected bare phrases (23 when the audit counted; Alma 37:31 has since left the UD-fold hold):
- 1 is RANGE (Hel 4:7), which waits on the wiki;
- 19 are unplaceable and go to review ("even unto destruction", "even to the dust", "even unto bloodshed", "even in a dream" …);
- 0 have a filled slot;
- 4 are placed and empty:
  - Mosiah 15:7 "the flesh becoming subject / even unto death";
  - Alma 27:27 "firm in the faith of Christ, / even unto the end";
  - Alma 44:12 "smote it / even to the earth";
  - Moroni 9:10 "torturing their bodies / even unto death".

**Acting on them (B4).** TRAIL_BARE's join is labelled a join-default (w65), not a bar. It acts only when the line the join creates is within 35 syllables (FW-SIZE-OUTER), and V5's subset rule holds (§3).
- **Prototype:** all 4 are pure joins of 11 to 17 syllables.

**Ether 2:13 and 2:7** ("forth / even to that great sea", "come forth / even unto the land of promise") were revision 1's must-finds. They become no-join fixtures. They are E-PP-DEP, and *forth* fills the direction slot (S-c), so the break stays. If the wiki rules otherwise, they go to review.

## 3. The mechanism

**Switch.** `SEAM_INPUT_GUARD=<tags>`, default empty. The tags are SUBJ and TRAIL_BARE, and each has its own reach, gate and release list (§5).

**Where.** A new pass, `input_guard_join(lines, sents)`, sits in `_simulate_inner` after `w99_join` and before `GEN_MOVE`.
- The prototype is measured in exactly that place: a hook on `w99_join` joins the target break after it returns.
- The guard judges each input break once, on its own two input lines.
- **It judges INPUT lines, never published ones** (a low item of the re-audit): the generator's `v4-assembled` lines as they stand after the input passes (`g1_join` … `w99_join`). The design scan classified kept breaks on their published lines. That gives the same verdicts, because a candidate does not depend on the lines and the detector reads only the words on each side of the break.
- A vetoed or review site goes to the v3/v4 queue file the input-guard-review output, which the run writes beside the review-held output. Every detector site and its verdict goes to the input-guard output (a low item of the re-audit).
- Each detector carries an in-code assert that the break is no candidate (`Verse.cands`), and the scan carries it too.
- Revision 1's GUARD_FORBID is **deleted** (B2): it was dead code. A re-split lands only on candidates (l.5103), a join leaves the candidate list unchanged, and both detectors require "no candidate", so it could never fire.

**What the guard does.** It joins the two input lines. The normal splitter then lays out the joined line (`_simulate_all` → `split_line`), with no new splitting logic.

### The displacement veto

`out0` is the verse laid out with no guard join; `out_j` is the verse with join *j* alone. Both are the engine's own `simulate()` output.
- Around every trial, `OUTER_REVIEW`, `W102_REVIEW`, `OUTER_SHUT` and `W102_REVIEW_BROAD` are snapshotted and restored. `split_line` l.5154 would otherwise leak trial rows into the run's review-held list.
- V0 reads a **frozen pre-guard review list**: the verse's own guard-off layout.

Join *j* is kept only if every condition holds. Counts are over every no-candidate and bar-flagged kept input break in unprotected verses (1,160 trials). The fixtures, frozen as in §5, reproduce on the current flags.

| | condition | count | fixture |
|---|---|---:|---|
| **V0** | **Scope.** The verse is unprotected (§4). | - | - |
| **V1** | **Locality.** Every `out0` break outside the joined span is unchanged. | 5 | Alma 10:17, Alma 47:11 (the after-`w99_join` placement; 2 Ne 16:11 came only from revision 1's raw join and is dropped) |
| **V2** | **The span (B1).** Every `out0` break inside the joined span, other than *k*, survives in `out_j`. The span holds only *k* among the input breaks, so revision 1's "no other input break" could never fire. | 35 | 1 Ne 10:13, 1 Ne 11:27 |
| **V3** | **The in-window bar test (B2).** Every break `out_j` adds inside the span passes `score` on its own two lines of `out_j`. **BAR-OFF counts:** SEAM_G4's verdict is applied here. A veto only keeps published lines, so a G4 misreading costs a missed join, never a wrong line. | 1 | Alma 20:23. The re-split lands on "the king, fearing he should lose his life, / said", which G4 bars. This is the accepted cost: it is m105's resumption seam, so the veto is a false one. 2 Ne 19:2 no longer reproduces and is dropped |
| **V4** | **The bound.** The trial puts the verse on `OUTER_REVIEW` or `W102_REVIEW` (OUTER_ATU now ships), or leaves a line in the span past 35 syllables. Then: review, published lines kept. | 96 | (Ether 2:7 was this case; it is now a TRAIL_DEP site) |
| **V4b** | **No proxy-forced split inside the bound.** A veto when the join adds a break without an S-a type while the joined span is over 25 counted words and within 35 syllables. The S-a exemption is coded: FW-ACT takes an S-a break by default. | 11 | 2 Ne 6:4, Mosiah 2:8. Must-not: Hel 9:36 (S-a re-split, kept) |
| **V5** | **The subset rule for join-default tags** (TRAIL_BARE). The breaks with the join must be a subset of those without it. | 0 for the tags | - |
| **V6** | **No stacked independent clauses** (replaces the "one parser sentence" stand-in; FW-CALIB, FW-PUNCT). No line of `out_j` inside the span may hold two independent clauses that the input kept on different lines. An independent clause head is a root, or a `conj` / `parataxis` with its own subject whose head is one. | 240 (234 of them bar-flagged) | 1 Ne 4:35 "Now Zoram was the name of the servant; / and he promised …" |

Three further trials were no-ops: the break came back.

**Several joins in one verse.** Each join is judged and vetoed against `out0` alone. Accepted joins are applied together only if their changes are separable; otherwise the verse goes to review. A run that would merge three or more input lines goes to review, as in the re-weigh design (its (g)).

**A vetoed join** keeps the published lines, and the site goes to the v3/v4 queue (m41; atu-method's answer to Q6).

**Cost.** One extra layout per site: 9 for SUBJ and 4 for TRAIL_BARE.

## 4. Holds, pins, overrides, review lists (V0)

| protection | treatment |
|---|---|
| `data/text-files/v4-editorial/final-pins.json` (20) | not evaluated; `apply_pins` overwrites after the run in any case |
| `5-machinery/scripts/stan-overrides.json` (8) | `simulate` returns them before `_simulate_inner` (SEAM_STAN_OV); also V0 |
| `data/text-files/v4-editorial/overrides.json` (288) | m41: "Until a class is ruled, its overrides stay as they are" |
| edition-flags holds (79); `5-machinery/scripts/ud-fold-held.txt` (852 during the run); **`5-machinery/scripts/switch-gate-held.txt` (589)**; DASH_HELD; DRIFT_HELD | read from the files `publish_edition.hold_drift` reads |
| seam_sim's `*_HELD` sets | V0 for the verse and band each names |
| the review lists (W102 / OUTER_ATU review, W108B) | V0 from the frozen pre-guard list (§3); 23 kept breaks fall here |
| ANCHORS_SPLIT (Stan's lines) | in-script must-nots: no anchor break is joined or moved |
| cross-verse lines (`data/text-files/v4-editorial/cross-verse-merges.json`) | V0: a line that holds a verse marker is never joined |

Protected kept breaks by first protection:
- UD fold: 1,278
- override: 811
- switch gate: 470
- edition-flags hold: 119
- pin: 30
- frozen review list: 23
- DASH_HELD: 7
- cross-verse: 3

## 5. Calibration, fixtures, reach, shipping

**Frozen fixtures.** Each fixture's lines and tree go into `5-machinery/scripts/calibration-fixtures.json`, the engine's own frozen-tree mechanism (`calib_fixture`), along with its expected verdict.
- When a shipped switch changes a verdict, the run says so and the fixture is re-derived with the reason recorded. It is never silently dropped, as 2 Ne 19:2 had to be.
- The veto fixtures (V1 to V6) call the veto function directly. Most are bar-flagged sites, which no tag joins.

**Must-finds, with Skousen beside each in the private copy only:**
- **SUBJ:** Ether 2:9 and Ether 2:12 join; 2 Ne 24:18 joins.
- **TRAIL_BARE:** Mosiah 15:7 joins.

**Must-nots: every one is a site where a detector or the veto could misfire, so each can fail.** They replace Hel 14:21, Mosiah 18:10, Mosiah 2:26, Ether 2:9 / 2:13 "my record; / for behold", which sit at a candidate or in a protected verse and could not fail.

| site | why it must not join |
|---|---|
| Mosiah 26:32 "whosoever will not repent of his sins / the same shall not be numbered" | a dislocated topic resumed (S-f), not a subject cut |
| 3 Ne 11:33 "And whoso believeth in me, and is baptized, / the same shall be saved" | the same |
| 1 Ne 4:19 "mine own body; / yea, even every whit" | a1 / registry marker |
| Alma 7:18 "/ even so I have found" | proportional frame |
| 3 Ne 24:1 "/ even the messenger of the covenant" | apposition |
| Alma 16:2 "/ even into the city of Ammonihah" | RESTATE |
| Hel 8:16 "from his days / even to the days of Abraham" | RANGE |
| Ether 2:13 and Ether 2:7 | no-join fixtures (slot filled by *forth*) |
| Mosiah 27:31 "every knee shall bow, / and every tongue confess" | bar must-not: the engine's bar fires, no tag joins |
| 1 Ne 19:1 "commanded me, / wherefore I did make plates of ore" | the same |
| Hel 9:36 | V4b's S-a exemption |
| every ANCHORS_SPLIT break; 1 Ne 7:12 and 1 Ne 6:6 | absent from the guard log (not input breaks) |

**Reach report, per tag, both bands.** The design scan is read-aloud only; the silent band is reported at build. Each report holds:
- every detector site, protected ones flagged and untouched;
- every slot-test verdict (TRAIL_BARE);
- the prototype verdict per site;
- the joined line with its word and syllable counts;
- the review list;
- Skousen counts, private-side.

The report goes to atu-method's two lenses.

**Shipping.** Each tag goes through `5-machinery/scripts/switch_gate_hold.py` with its own release list, built on the gated release build. A verse the tag changes that the gate did not release is held at its published lines by `switch-gate-held.txt`.
- **Order:** SUBJ (9 sites) first; then TRAIL_BARE (4 sites), once the wiki answers whether a direction particle fills w53's slot.
- The UD-fold verses (V0 today) are rerun when the fold releases them.

## 6. The SEAM_REWEIGH_JD gate FAIL, item by item

| gate item | how this design answers it |
|---|---|
| 1. no displacement veto | V1 to V6 (§3), measured with the after-`w99_join` placement, each with a frozen fixture |
| 2. hold test re-derived, not `split_line`'s | nothing is re-derived: the trigger is a structural detector at a break with no candidate, and every layout compared is `simulate()`'s own |
| 3. a51 unenforced | V6: no two independent clauses the input kept apart end up on one line. The detectors use only a subject relation or a back-attached preposition phrase |
| 4. W121 direct-speech defect | out of scope: no tag acts at a speech frame |
| 5. JD_PURPOSE out | no purpose tag; the 89 WEAK-JD sites are left alone |
| 6. exact tags, S-a only | the tags are the guard's own detectors. TRAIL_BARE is a labelled join-default within w130 / w53 scope, below 35 syllables only |
| 7. per-ruling enable | `SEAM_INPUT_GUARD=<tags>`; one reach, gate and release list per tag |
| 8. holds widened | §4, now with `switch-gate-held.txt` and the frozen review list |
| 9. to review, not ship | every veto, every unplaceable slot, RANGE, and every Stan line go to review or V0 |
| 10. calibration in-script | §5 |
| 11. order (after the parse fold) | the UD-fold verses stay V0 and are rerun on release |
| Q2. own two lines; 3+-line runs to review | judged once, vetoed against `out0` alone, combined only if separable |

## 7. atu-method's audit of revision 1 (2026-12-06), item by item

| audit item | where answered |
|---|---|
| **B1** V2 could never fire | V2 reworded to what the prototype measured (out0's breaks inside the span survive); fixture 1 Ne 10:13 |
| **B2** GUARD_FORBID and V3's fixpoint were dead | GUARD_FORBID deleted. V3 is the in-window bar test, with BAR-OFF counted (decision and cost in §3). Fixtures frozen; 2 Ne 19:2 dropped as no longer reproducing; Alma 20:23 in its place |
| **B3** w53's slot test | runs before TRAIL_BARE (§2): filled stays, unplaceable goes to review, placed-and-empty is actionable. Ether 2:13 and 2:7 are no-join fixtures |
| **B4** TRAIL forbid as join-default | TRAIL_BARE is labelled a join-default, below 35 syllables only, under V5 |
| TRAIL_DEP fail | removed; its sites wait on the wiki (§1) |
| rerun on the release base | every count is from b05a2d6 (70 flags) and the UD-fold release staged during the run. Two runs on that moving base gave the same tag sites (SUBJ 9, TRAIL_BARE 4) |
| `switch-gate-held.txt`; `switch_gate_hold.py` per tag | §4, §5 |
| OUTER_REVIEW snapshot; frozen review list | §3 |
| pass after `w99_join`; rerun V1 to V5 | §3 (measured through a hook at that place) |
| must-nots that could not fail | replaced (§5) |
| a63 exclusion | deleted (§2) |
| in-code no-candidate assert; bar must-nots | §3; Mosiah 27:31 and 1 Ne 19:1 in §5 |
| structural clause check for the sentence stand-in | V6 |
| one tag per canon bar | §1 |
| counts after exclusions; V4b's S-a exemption | TRAIL_BARE: 24 bare sites (23 at audit time), 4 actionable after the slot test; V4b coded with Hel 9:36 as must-not |
| Skousen beside each must-find | private copy. Counts here, both tags together: of the 12 sites where his lines can be matched, Skousen joins 9 and breaks 3 |

## 8. Still open (for atu-nlp-wiki, via atu-method)

1. **A phrase carrying a relative clause.** Does it "predicate nothing" under w130? This decides whether TRAIL_DEP (51 sites) can come back.
2. **A direction particle and w53's slot.** Does a particle (*forth*, *out*, *in*) fill w53's slot? This decides Ether 2:13 and 2:7. It also bounds TRAIL_BARE's reading of a goal phrase's slot.
3. **RANGE.** Is a *from … to* range one constituent? Published lines are held meanwhile.
