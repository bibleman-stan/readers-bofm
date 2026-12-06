# Design note: the input-break guard (§7.3 gate before code)

**Status: design only. Nothing is built.** This answers atu-method's ledger entries ETHER2_ENGINE_BATCH and UNLICENSED_INPUT_BREAK (`atu-method/2-evidence/bofm-cleared-switches.json`). It also answers the gate FAIL of the earlier design, SEAM_REWEIGH_JD (2026-12-05: "no displacement veto"; revision 2 is `2-evidence/reweigh-input-breaks-design-2026-12-05.md`).

**What was measured.** Every number below comes from a calibrated scan of the live data at 862c310 (v5-published, v4-assembled, the live parse, shipped switches; read-aloud band). The scan also ran a prototype of the guard outside the engine. Its scripts and full tables are private-side, because the tables reproduce line layouts in bulk:
- scripts: `~/Dropbox/bom-reader-private/05-scripts/input-break-guard-2026-12-05/`
- tables: `~/Dropbox/bom-reader-private/reviews/input-break-guard-2026-12-05/`

To rerun it from readers-bofm: `PYTHONPATH=../atu-method .venv/Scripts/python.exe <scripts>/input_break_guard_scan.py <out>`. The calibration is in the script, and a failure stops the run. It passed.

## 1. The problem, measured

`seam_sim.py` lays each verse out from the generator's input lines (`data/text-files/v4-assembled/`) and only splits them: `_simulate_inner` (l.5803) hands each input line to `split_line` (l.5060). Five passes run before that, and each one re-examines input breaks for a single bar only:
- `g1_join`: a lone address, l.76;
- `inv_cop_join`: "Blessed / art thou";
- `line_end_join`: FW-BAR-LINEEND and FW-BAR-AUX;
- `lone_end_join`: a lone relative word or *yea*;
- `w99_join`: w99 and w104.

Every other bar (`score` → `grammar_bar`, l.4206) judges only the engine's own candidate seams inside a line. So an input break that some other bar forbids, or that has no seam at all, goes through to the published text untouched.

**Where the published breaks come from:**

| | breaks |
|---|---:|
| v5 read-aloud breaks | 18,871 |
| input (v4-assembled) breaks | 12,768 |
| input breaks still in v5 ("kept") | 11,396 |
| v5 breaks the engine made, or a pin or hold set | 7,475 |

**Correction to the brief.** Two of the four examples are not input breaks:
- **1 Ne 7:12.** The input has "…according to his will, for the children of men, if it so be…" on one line. **1 Ne 6:6** was one input line too (it is now pinned whole, 5ee61ab). In both, the engine forced the split (probe: `+ for (1, 'forced', ['S-h rank 0'])` and `+ with (1, 'forced', ['S-h rank 0'])`). The 25-word proxy forced it, but the lines are 27 words / 33 syllables and 27 words / 35 syllables. That is **within** FW-SIZE-OUTER's 35-syllable bound. SEAM_OUTER_ATU gives the same layout, because a line within 35 syllables keeps the proxy's forced split (the W102 (B) interim departure, `split_line` l.5090–5097). The route is OUTER_BOUND_WORD_PROXY, not this guard (Q4).
- **Ether 2:11** ("unto you, / O ye Gentiles") and **Ether 2:17** ("the door thereof, / when it was shut,") are engine-made breaks too.
- Of the ETHER2_ENGINE_BATCH items, only Ether 2:7, 2:9, 2:12 and 2:13 are input breaks.

### The scan

The scan takes each kept input break and looks at its own two published lines: the window the guard would join (Q2 of the gate). It classifies the break with the engine's own code: `Verse.cands`, `score`, and `split_line` on the window.

| class | test | outside protected verses | in protected verses (§3) |
|---|---|---:|---:|
| OK | licensed, unbarred, and `split_line` on the window takes it | 6,884 | 1,677 |
| WEAK-M88 | licensed and unbarred, but `split_line` would not take it now | 728 | 216 |
| WEAK-JD | the same, at a join-default seam | 94 | 31 |
| BAR | a candidate exists and `score` bars it (shipped switches) | 1,076 | 325 |
| BAR-OFF | barred only by the default-off SEAM_G4 | 2 | 1 |
| NS-SUBJ | no seam candidate; the break cuts a subject from its predicate | 10 | 4 |
| NS-EVEN | no seam candidate; the next line opens on *even* / *yea, even* | 125 | 24 |
| NS-SPEECH | no seam candidate; the line before ends on a speech verb | 8 | 4 |
| NS-OTHER | no seam candidate; residue | 122 | 65 |
| **total** | | **9,049** | **2,347** |

The scan's calibration:
- **must-finds.** Ether 2:9 and 2:12 ("possess it / shall …") come out NS-SUBJ. Ether 2:7 ("come forth / even unto") and 2:13 ("forth / even to") come out NS-EVEN.
- **must-nots.** Ether 2:13 "my record; / for behold" and Ether 2:9 "land of promise; / and whatsoever" come out OK. 1 Ne 7:12's two breaks are not input breaks.

### What each class is

**WEAK-M88 (728) and WEAK-JD (94) are not forbidden.**
- Each is at a licensed, guarded seam. FW-ACT / m88 keeps a break the text took before the rewrite unless a ratified join-default joins it ("They never join a seam step 3 takes today").
- All 94 WEAK-JD sites carry JD_PURPOSE (93 reason / purpose, 1 R7). That opener is out under FW-KEEP-GOLD (revision 2, item 5).
- The W121 / W115A re-weigh is SEAM_REWEIGH_JD's, not this guard's.

**BAR (1,076): the engine's bar verdict cannot trigger a join at an input break.**

I read 42 rows, sampled across the bars that fire most: speech frame 8, naming verb 8, bare verb 8, complement 7, adjective complement 3, verb complement 2, shared object 1, comparison 1, floor 4. This was my read only, not the a70 protocol.
- **None** was barred by the bar cited.
- Two were w121 (b) indirect-speech join-default sites (1 Ne 3:5 "murmur, saying / it is a hard thing", 1 Ne 8:36), which is the re-weigh's scope.

The bars were built to choose among the engine's own seams inside a line. At input breaks they misfire:

| bar firing at kept input breaks | count | what it actually is |
|---|---:|---|
| speech-frame bar ("a speech frame is cut from what it says") | 694 | mostly direct quotations, which m33 / FW-ADDRESS start on a new line ("he spake unto us, saying: / Behold, I have dreamed a dream", 1 Ne 8:2). Also clauses the parse hangs on a frame verb ("the Lord commanded me, / wherefore I did make plates of ore", 1 Ne 19:1). This is the a51 defect, revision 2 item 3 |
| `[undecided]` review verdicts run as bars | 84 | REVIEW_VERDICT_RUNS_AS_BAR: m41 keeps those lines |
| the 3-word floor | 43 | "saying: / Look!", the whole-turn line of m33 |
| l.76 | 31 | |
| other bars | 224 | e.g. "every knee shall bow, / and every tongue confess" (Mosiah 27:31). That is a gapped conjoin with two remnants, which FW-TEST-FWD closes, yet it is barred as "a bare verb cut from its auxiliary" |

243 of the 1,076 cross a parser-sentence boundary. FW-GUARD-SENT never joins those.

What it would cost: had "`score` returns a bar" been the trigger, the prototype would have joined **829** of these breaks outright. That would be an over-merge of mostly licensed clause breaks.

**So the guard is built class by class.** Each class gets its own structural detector, calibrated at input breaks. Two classes are ready.

**Class SUBJ: no seam, and a subject cut from its verb (FW-RBAR-SUBJ, m105).**
- **Count:** 10 outside protected verses (4 more in protected verses, untouched).
- **Examples:**
  - Ether 2:9 "and whatsoever nation shall possess it / shall serve God";
  - Ether 2:12 the same, before "shall be free from bondage";
  - 3 Ne 1:7 "and the people who believed / began to be very sorrowful";
  - 2 Ne 24:18 "All the kings of the nations, / yea, all of them, lie in glory". m105 bars "the break right after the subject's head before its aside".
- **Read:** I read all 10 as true m105 cuts. The other six are Alma 5:40, Alma 42:27, Hel 9:36 ("save it / were", also FW-BAR-CORREL's S-g bar), 3 Ne 18:25, 3 Ne 23:3 and Ether 1:3.
- **Prototype:** 8 pure joins; 2 joins followed by a re-split.

**Class TRAIL: no seam, and a trailing *even*-phrase on the predicate before.**
- **Count:** 78 of the 125 NS-EVEN breaks, by a tree pass over them (the even_detail output). The other 47 are routed below.
- **The shape:** the next line opens on focusing *even* (not *yea, even*). Then comes a preposition-led phrase (or *down / more* carrying one) that attaches back to the predicate of the line before.
- **Examples:**
  - Ether 2:13 "did bring Jared and his brethren forth / even to that great sea which divideth the lands";
  - Ether 2:7 "should come forth / even unto the land of promise, which …";
  - Mosiah 15:7 "the flesh becoming subject / even unto death";
  - Alma 43:47 "Ye shall defend your families / even unto bloodshed."
- **Sub-tags:**
  - **TRAIL-BARE (25):** the phrase has no dependent of its own, so it is not even an S-h seam (FW-SEAM-SH requires a dependent). It is unlicensed, and FW-DEFAULT applies: keep-as-is.
  - **TRAIL-DEP (53, with the 5 *down / more* ones):** an S-h-shaped phrase the candidate list misses. A licensed pre-rewrite break keeps m88's protection, so the join must enter as a join-default: w130 / FW-KEEP-SCOPE, "below the outer bound no break is taken before it on length or seam typing alone" (Q1).
- **Two shapes I would hold out until ruled (Q2):**
  - RESTATE (3): the preposition is repeated, "into the borders of the land, / even into the city of Ammonihah" (Alma 16:2; also Hel 3:31, Ether 14:23);
  - RANGE (6): the second term of a *from … to* range, "from his days / even to the days of Abraham" (Hel 8:16; also Alma 36:29, Hel 4:7, Hel 6:29, 3 Ne 5:15, Ether 1:3).
- **Prototype:** 66 pure joins, 3 re-splits, 1 V4b veto, 8 to review past the bound.

**Routed, not guarded:**
- **NS-EVEN's other 47:**
  - 27 *yea, even* lines ("mine own body; / yea, even every whit", 1 Ne 4:19): §2.2's a1 amplifier or registry marker;
  - 7 *even so* ("even so I have found …", Alma 7:18): a proportional frame or degree correlative (FW-BAR-CORREL, w101 (a));
  - 13 residue: appositions ("/ even the messenger of the covenant", 3 Ne 24:1) and a postposed subject ("there cannot be written in this book / even a hundredth part", 3 Ne 26:6), which is a forbidden cut of its own kind.
- **NS-OTHER (122):**
  - 65 open on *yea* ("with sore afflictions, / yea, with famine and with pestilence", Mosiah 12:4). That is a candidate-list gap under §2.2, so it needs a rule fix, not a join (Q5).
  - Dislocated topics: "And whoso believeth in me, and is baptized, / the same shall be saved" (3 Ne 11:33), an S-f the candidate list misses.
  - A handful are forbidden shapes, each a future tag with its own detector (Q3):
    - "how great / a number" (1 Ne 10:5);
    - "were more righteous / than they" (3 Ne 9:13);
    - "whoso eateth and drinketh / my flesh and blood" (3 Ne 18:29);
    - "whither they went / no man knoweth" (3 Ne 8:16).
- **NS-SPEECH (8):** direct quotations, licensed by m33, or an inverted speech verb cut from its subject ("Then said / I: Wo is unto me!", 2 Ne 16:5; "said / he", Jacob 5:20). The second is a future tag.
- **BAR-OFF (2):** SEAM_G4 misfires there. Hel 14:21 "is one solid mass, / shall be broken up" is m105's own resumption seam. SUBJ does not use G4, and it never reaches a break that has a candidate.

## 2. The mechanism

**Switch.** `SEAM_INPUT_GUARD=<tags>`, default empty, enabled per tag: `SUBJ`, `TRAIL_BARE`, `TRAIL_DEP`. Each tag has its own reach report and its own gate (§4).

**Where.** A new pass, `input_guard_join(lines, sents)`, in `_simulate_inner`, after `w99_join` and before `GEN_MOVE`.
- It sees the output of the existing join passes, so their own logs keep their reach.
- It is not in `_simulate_once`, which reruns every R7 / BC round and reads a stale FORBID.
- Its shape is `w99_join`'s: each input break is judged **once, on its own two input lines**.
- The two lines must lie in one parser sentence (FW-GUARD-SENT). The class's own relation must cross the break inside that sentence. A clause the parse opens on a verb of the line before never qualifies: a subject relation and a back-attached preposition phrase are the only triggers (the a51 answer).

**The detectors.** They read the tree only. They use no word lists beyond closed function classes and never key on punctuation.
- **SUBJ:** `Verse.cands` has no candidate at the break. The last word before the break lies inside a subject (`nsubj` / `csubj`) whose subtree is wholly before the break and whose predicate head is after it. Not when the subject carries an aside that ends the line: that is m105's resumption seam, which has a candidate (Hel 14:21). Not a reiterated subject with apposition (FW-CAND-REITSUBJ, a63 (a); Mosiah 2:26 Stan's "And I, / even I, whom ye call your king, / am no better").
- **TRAIL_BARE / TRAIL_DEP:** no candidate at the break. The next line opens on focusing *even* not led by *yea*. The phrase it marks is led by a preposition and attaches to a predicate before the break. It holds no predicate at its top, though a relative inside its noun is a dependent, not a predicate. The dependent test is FW-SEAM-SH's own count. RESTATE and RANGE are excluded until ruled.

**What the guard does at a forbidden input break:**
1. It joins the two input lines.
2. The normal splitter lays out the joined line (`_simulate_all` → `split_line`, with no new splitting logic).
3. While the guard is on, the class's own bar is live in the splitter for the joined span. A `GUARD_FORBID` set, read beside FORBID in `split_line`'s candidate loop (l.5104), skips every offset in the span where the class's detector fires. Without it, the re-split can take the same cut again: the prototype's two "break came back" cases (Alma 60:8, Hel 14:21) show this.

### The displacement veto

The guard expects re-splits: a joined line can pass its band and split elsewhere. So "worse" is defined structurally, not as "any new break".

The veto runs in `simulate()`, beside PAIR_SCORE's m106 veto (l.5775–5800), on whole-verse layouts the engine itself produces:
- `out0` is the verse laid out with no guard join;
- `out_j` is the verse laid out with join *j* alone.

Join *j* is kept only if all of these hold:

| | condition | what the prototype measured (all forbidden-flagged classes, outside protected verses) |
|---|---|---|
| **V0** | **Scope.** The verse is not protected (§3). The guard is not even evaluated there, so its reach report is honest. | - |
| **V1** | **Locality.** Every break outside the joined span is unchanged. The R7 / BC rounds, `pair_join`, `w84_alike`, `m107_split` and `remnant_floor` can ripple a join elsewhere. | 8, e.g. 2 Ne 16:11 "Then said I: / Lord, how long?" becomes "Then said I: Lord, / how long?", and 1 Ne 20:15 |
| **V2** | **No other input break is lost.** A join that would merge three or more input lines goes to review (revision 2, (g)). | 20 |
| **V3** | **No new forbidden break.** Every break the re-split adds must be licensed and unbarred under the shipped bars plus every guard tag that is on. The guard's own detectors are rerun on `out_j`, a fixpoint check. | 4, e.g. 2 Ne 19:2: the re-split lands on "The people that walked in darkness / have seen a great light", a subject cut |
| **V4** | **The bound.** If the joined line passes 35 syllables (FW-SIZE-OUTER; frame words not counted), the re-split must land on a complete-ATU seam (`outer_open`). Otherwise the verse goes to review with its published lines kept. | 107, e.g. Ether 2:7: the joined line "but he would that they should come forth even unto the land of promise, … for a righteous people." is 31 words / 39 syllables, and no seam in it opens |
| **V4b** | **No proxy-forced split inside the bound.** An added break below the clause, taken only by the 25-word proxy's forced split while the joined line is within 35 syllables, is a veto: the guard must not import 1 Ne 7:12's mechanism. An S-a re-split stays, since FW-ACT takes it by default. | 18 as measured, which includes S-a cases. For the two tags: Alma 48:13 "his people, his rights, / and his country", vetoed; Hel 9:36 "/ save it were given unto me" (S-a under FW-BAR-CORREL's text), kept |
| **V5** | **The join-default subset rule.** For a tag whose join rests on a join-default (TRAIL_DEP, through w130), revision 2's (c) applies in full: the breaks with the join must be a subset of those without it. The gate's own ruling is kept for every join-default join. | TRAIL_DEP: its 3 re-splits go to review |

**Several joins in one verse.** Each join is judged and vetoed against `out0` alone. The accepted joins are then applied together, and the combined layout must equal the union of their separate changes. If it does not, the verse goes to review. This removes the order dependence the gate found (Helaman 13:39).

**When a join is vetoed**, nothing changes: `out0` is the engine's present output, which for an unprotected verse is the published text. The site goes to the input-guard-review output (the v3/v4 queue; m41, FW-REVIEW) and enters the run's `changed-*.json` only if it shipped. Joins enter `changed-*.json` and `verses_changed` (revision 2's reporting fix).

**Cost.** One extra `_simulate_inner` per candidate join: 10 for SUBJ and 78 for TRAIL on the corpus.

## 3. Holds, pins, overrides, review lists

| protection | how the guard treats it |
|---|---|
| `data/text-files/v4-editorial/final-pins.json` (20) | V0: not evaluated. `apply_pins` overwrites after the run in any case |
| `stan-`data/text-files/v4-editorial/overrides.json` (8) | `simulate` returns them before `_simulate_inner` (SEAM_STAN_OV); also listed in V0 |
| `data/text-files/v4-editorial/overrides.json` (288) | V0. m41: "Until a class is ruled, its overrides stay as they are." An override's lines are the input lines, so the guard would otherwise act on them |
| edition-flags holds (79); `ud-fold-held.txt` (905, the UD-fold hold); DASH_HELD; DRIFT_HELD | V0, read from the same files `publish_edition.hold_drift` reads (one list, no copy) |
| seam_sim's `*_HELD` sets (M119_HELD, PAIR_HELD, L39_HELD, BP_HELD …) | V0 for the verse and band each names |
| review lists (the review-held output, the outer-review output, W108B review) | V0: a reviewed verse keeps its layout |
| ANCHORS_SPLIT (Stan's lines) | in-script must-nots: no anchor break is joined or moved |
| cross-verse merges (`data/text-files/v4-editorial/cross-verse-merges.json`) | V0: a line holding a verse marker (Alma 37:3 "…from the beginning-- ⁴Behold") is never joined |

15 sites of the two classes fall in protected verses (11 TRAIL-shaped, 4 SUBJ). They are listed in the reach report and not touched. They release with their hold, through that hold's own gate.

## 4. Calibration, switches, reach, shipping

**In-script calibration**, run with every tag on. A failure refuses the run, as `calibrate_new` does.

Must-finds:
- **SUBJ:**
  - Ether 2:9 becomes one line, "and whatsoever nation shall possess it shall serve God,";
  - Ether 2:12 becomes "… shall possess it shall be free from bondage, … under heaven," (21 words / 34 syllables);
  - 2 Ne 24:18 becomes "All the kings of the nations, yea, all of them, lie in glory,".
- **TRAIL_BARE:** Mosiah 15:7 "the flesh becoming subject even unto death," joins.
- **TRAIL_DEP:** Ether 2:13 "…did bring Jared and his brethren forth even to that great sea which divideth the lands." joins (25 counted words, 31 syllables).
- **The veto:**
  - Ether 2:7: TRAIL_DEP fires, V4 holds it, and the verse keeps its published lines and is listed for review;
  - Alma 48:13: V4b;
  - for V1 and V3 (no SUBJ / TRAIL site trips them), the veto function is called directly on 2 Ne 16:11 (V1) and 2 Ne 19:2 (V3).

Must-nots:
- Ether 2:13 "my record; / for behold" and Ether 2:9 "land of promise; / and whatsoever" (licensed S-a and S-b) stay.
- Hel 14:21 "one solid mass, / shall be broken up" (m105's resumption) stays.
- Mosiah 2:26, as a fixture of Stan's a63 lines: SUBJ does not fire on "And I, / even I, whom ye call your king,".
- Mosiah 18:10 "a covenant with him, / that ye will serve him" (Stan; held; `[undecided]`) is untouched.
- Mosiah 18:9 "/ even until death" (Stan, ANCHORS_SPLIT) is an engine-made break, and the guard never touches a non-input break. The same holds for every ANCHORS_SPLIT break.
- 1 Ne 4:19 "/ yea, even every whit" (a1), Alma 7:18 "/ even so I have found" and 3 Ne 24:1 "/ even the messenger of the covenant" (apposition): TRAIL does not fire.
- 1 Ne 7:12 and 1 Ne 6:6 are absent from the guard log (not input breaks).
- The guard log is empty for every V0 verse.

**Reach report**, one per tag, both bands. The design scan measured the read-aloud band only; the silent band is not yet measured. Each report holds:
- every site the detector fires on, protected ones included (flagged, not acted on);
- per site, the verdict: pure join, re-split, V1–V5 veto, or review;
- the joined line with its word and syllable count;
- the review list;
- the per-site Skousen agreement count, private-side.

The report goes to atu-method's two lenses: over-merge reads every join, and atomicity reads every re-split.

**Shipping, each tag separately, in this order:**
1. **SUBJ.** 10 read-aloud sites; on the prototype all 10 pass, 8 as pure joins. A ruled bar (m105) needs no new ruling.
2. **TRAIL_BARE.** 25 sites. No seam exists, so FW-DEFAULT's keep-as-is needs no new ruling.
3. **TRAIL_DEP**, after Q1. Pure joins only, under V5.

RESTATE, RANGE and every routed class wait for their own rulings or detectors.

**Order with the parse-audit fold (revision 2, item 11).** The 905 UD-fold verses are V0 today. The guard can be built and calibrated now, behind the switch. Its reach is rerun on the folded parse before each tag goes to the gate, and the counts here are rerun with it.

## 5. The SEAM_REWEIGH_JD gate FAIL, item by item

| gate item (ledger / revision 2) | how this design answers it |
|---|---|
| **1. No displacement veto** (breaks moved: 16 shipped / 43 with W121 + W115A) | V1–V5 in §2, measured on the corpus. V1 locality and V2 no lost input break are stricter than "subset" where a re-split is expected. V3 and V4b define "worse" structurally. V5 is the subset rule itself for join-default joins |
| **2. Hold test re-derived, not `split_line`'s** (46 divergences) | Nothing is re-derived: the trigger is a structural bar detector, not a weighing, and every layout compared is the engine's own (`simulate`) |
| **3. a51 unenforced** (Helaman 7:13) | One parser sentence (FW-GUARD-SENT). The detectors use only a subject relation or a back-attached preposition phrase, never a clause on a verb of the line before. The 243 cross-sentence bars and the 694 speech-frame bars are excluded by design |
| **4. W121 direct-speech defect** | Out of scope: the guard never acts at a speech frame (NS-SPEECH and the speech-frame bar are routed). d963e2a fixed it for the re-weigh |
| **5. JD_PURPOSE out (FW-KEEP-GOLD)** | The guard has no purpose class. The 94 WEAK-JD sites (all JD_PURPOSE) are left alone |
| **6. Exact tags, S-a only** | The guard's tags are its own detectors, not `score`'s reason strings. It acts only where no seam exists, so it weighs nothing. The one join-default door, TRAIL_DEP through w130, is w130's own scope: trailing phrases below the bound |
| **7. Per-ruling enable** | `SEAM_INPUT_GUARD=<tags>`, one reach and one gate per tag |
| **8. Holds widened** (overrides, stan-overrides, `*_HELD`, ANCHORS_SPLIT) | §3: all of them, plus pins, the UD-fold hold, DASH_HELD, DRIFT_HELD, review lists and cross-verse merges, read from the files `publish_edition` reads |
| **9. To review, not ship** (near-threshold; against a Stan line) | There is no threshold, because nothing is scored. Every veto, every past-bound line with no open seam, and every Stan line (pins, stan-overrides, ANCHORS_SPLIT, Stan-held verses) goes to review or V0 |
| **10. Calibration in-script** | §4 |
| **11. Order** (after the parse fold) | §4, last paragraph |
| **Q2. Each break on its own two lines; 3+ line runs to review** (Helaman 13:39) | Judged once, on its own two input lines. Vetoed separately against `out0`. Combined only if the changes are separable. V2 sends 3+-line runs to review |
| **The displacement veto (ETHER2_ENGINE_BATCH's condition)** | §2's table, with its counts |

## 6. Open questions for atu-method (each with a recommendation)

1. **TRAIL_DEP and m88.** m88 keeps every break taken before the rewrite at a licensed seam unless a ratified join-default joins it. Is w130 (FW-KEEP-SCOPE: "below the outer bound no break is taken before it on length or seam typing alone") that join-default at an input break before an S-h-shaped *even*-phrase (Ether 2:13)?
   *Recommended:* yes, with V5's subset rule. TRAIL_BARE needs no ruling, because no seam exists there.
2. **RESTATE and RANGE.** Is a repeated preposition phrase ("into the borders of the land, / even into the city of Ammonihah") an S-c restatement, and so licensed? Is a *from … to* range ("from his days / even to the days of Abraham") one constituent, with no seam inside it?
   *Recommended:* hold both (9 sites) out of TRAIL until the wiki rules.
3. **Bars at input breaks.** Confirm that `score`'s bar verdict is never a guard trigger, and that each further forbidden shape comes as its own tag with its own detector: an inverted speech verb ("Then said / I"), a comparison ("more righteous / than they"), a cut inside a noun phrase ("how great / a number"), a verb and its object ("eateth and drinketh / my flesh"), a postposed subject ("written in this book / even a hundredth part").
   Separately, the speech-frame bar fires at 694 kept input breaks, mostly direct quotations m33 licenses. That is a scope defect of the bar itself, and the engine also uses it for its own seams.
   *Recommended:* file it as a ledger class.
4. **V4b, and 1 Ne 7:12 / 1 Ne 6:6.** Confirm that the guard may not rely on the 25-word proxy's forced split inside 35 syllables, and that these two verses (33 and 35 syllables) route to OUTER_BOUND_WORD_PROXY, the W102 (B) departure's retirement, not to this guard.
   *Recommended:* yes. Retiring (B) fixes their class at the engine's own breaks.
5. ***yea*-led lines with no seam candidate** (65 in NS-OTHER, 27 *yea, even*). §2.2 licenses a *yea* amplifier or registry marker. Is this a candidate-list fix (add the seam, with its own reach), never a join?
   *Recommended:* yes.
6. **The outcome of a veto.** Should a vetoed join leave the published lines kept and list the site for review, or ship as a pure join with the re-split suppressed?
   *Recommended:* published lines kept plus review (m41). A suppressed re-split can leave a line past the band that `split_line` would never have made.
