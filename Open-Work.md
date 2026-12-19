# Open Work — readers-bofm

Work Claude owes that is **not** a decision for Stan. Decisions waiting on Stan are in
[`bofm-pending-decisions.md`](bofm-pending-decisions.md); decisions made are in
[`bofm-decision-log.md`](bofm-decision-log.md). "Nothing pending" there never means nothing is
left to do here (Stan, 2026-12-02: *"i thought you said there was nothing pending, but
you still haven't built m90 yet...?"*). An item leaves this file when its commit lands;
say which commit.

Last full check against the repo: 2026-12-02. Items opened since are added as they open; a full re-check of the older items is owed (meta-llm-wiki 2026-12-14).

## Audio highlighting is out of step (found 2026-12-19; build with the 1830 text, not before)

The page matches timed lines to page lines by line number (narration.js findLineElement). The timing files date from
spring 2026: about 2,400 of 26,000 timed lines sit at their recorded position (quick script, spot-checked on 1 Ne 1).
Sound is unaffected. Likely fix: match by the words, which the timing files store; no re-recording. It must handle
changed wording too, so build it once, with the 1830 build (atu-method, 2026-12-19).

## Choice of views in place of the Lines pill (after the 1830 text is live; nothing to build before)

Stan, to the wiki session, 2026-12-19 (relayed by the wiki): the Lines pill box becomes the toggle between views, "1)
1830 paragraphs, 2) modern verses, 3) EDUs, 4) clauses, etc." Spec and limits: atu-nlp-wiki@3cbd538,
admin/layers-plan.md, "The layers on the site" (the list of views is Stan's; the rest is the wiki's recommendation).
The wiki supplies the clause and EDU layers; the paragraph list comes from the 1830 build.

## Now, on the 1830 edition (2026-12-19)

- Three buttons (Modern, Reading, Analysis): waiting on Stan's two choices.
- Move the 1830 edition into the front page's interface (menu, search, settings), preview first.
- Three difference notes change with the next text version (Alma 3:7, 26:27, 38:1); no page patches.

**Everything below this section is the retired engine's queue, kept as history.** It is not current work; an item
comes back only if Stan asks for it on the 1830 edition.

## How this lane works since m190 (2026-12-13; relayed through atu-method, d95c49b)

Stan, typed in atu-method's session: *"i want to see IT largely/mostly doing things moving the website forward toward
cleaner/better breaks"*; atu-method and the wiki do *"more heavy-lifting on also getting the theory/scholarship/mechanisms
lined up"*. Procedure: atu-method 3-implementation/measurement-lane.md, section "The ship list".

- **Order of work:** by what moves the published breaks. First the shipped switches whose flags m147 (4) still owes
  retirement (SEAM_COP_OUTSIDE, SEAM_FJ_VETO_FRAME_ONLY, SEAM_W172, SEAM_W176_TWO_FRAMES); then the ruled switches still
  off, in atu-method's ranked order.
- **atu-method prepares each ship:** its reach (oral and silent, from an export of a commit named here), the line from
  ruling to framework to source, and the gauge. Do not re-measure what its list carries. This lane runs the identity
  chain, takes the ship to the gate with Stan's typed OK, and deploys.
- **No separate tasks for changes that move nothing on the site** (audit grades, labels, dead branches): they ride in
  the next ship commit.
- Confirmations and counts atu-method can make from an export go to atu-method, not here.
- **a85 rebuild on a95 (owed; Stan 2026-12-15, a95 "line only")**: SEAM_W121's "long" becomes the whole joined line past
  about 20 words (a weighed default, never a forced cut); the over-14-word clause test goes. Rebuild, re-run its reach,
  atu-method's lenses, then a85 back to Stan with its new verse list. After the W319 length test (a98).
  In the rebuild, align W121_SAYING (seam_sim ~l.7617) with framework {FW-BAR-COMP}'s verbs of saying: add show, teach
  and exhort. Before dropping promise, threaten and inquire, ask atu-method; if the framework list looks wrong, tell
  atu-method before building (atu-method's switch audit, 2026-12-16).
- **After a93 ships: teach the frame checkers w319 (b) / w332 (a)** (atu-method 2026-12-16, on a93's baseline set-diff).
  frame_predication_merges(_ud), severed_complement(_ud) and rule_06_ud count a frame on its own line, with its main
  clause next and the joined line past SEAM_W319_LEN, as a cut. They still encode a73 / w101 / w106 (f)'s withdrawn join.
  Make it a small validator change with a must-find (one real cut complement) and a must-not (3 Ne 15:11's frame break),
  so that every frame ship does not re-raise a re-baseline.
- **Switch cleanup (atu-method's switch audit, 2026-12-16; behind a93, a94, a92 and w338; none of it moves a line).**
  1. m147 (4) flag retirement, in this order:
     (a) one batch: BAR_CPREP, BAR_SHNAME, LEAD_ON, EXCEPT_BUT, EVEN_SLOT, G1_NP, W115C, M119_BECAUSE, DENIED_LIST.
     (b) calibrations that compare on with off: make the off arm a fixed expectation first. M122_WHOLE (~l.20936),
         W157 (~l.19792, and gold_study_score.py's env_check fixture ~l.966), W315 (~l.21690), W252_OATH (~l.23604).
     (c) SPEECHFRAME_TREE: two calibrations force it off (~l.18966, ~l.26516). Retire SEAM_SPEECHFRAME_OUTSIDE in the
         same step.
     (d) W322: calibrate_w322's W322B arm needs the off layout (~l.24249).
     (e) W320 + W324 together. simulate() switches W320 off for the base layout (~l.14113); give it a private mode.
         Silent-break risk: publish_edition.py ~l.431 checks shipped.get("SEAM_W320") == "1", and `shipped` is flags
         only. Once the flag is retired, the W320 must-find stops running without any error, so re-wire it first.
         env_guard.py ~l.127 lists SEAM_W320 too. Retire m105's Mosiah 18:1 must-not when W324 becomes the default.
     (f) A1_DESC last. A1_REL = SEAM_A1_REL or A1_DESC (~l.9719), so a constant A1_DESC leaves the held SEAM_A1_REL
         code unreachable. Restructure first.
  2. W144: the m190 ship list's round 2 said "No line moves now. Flip.", but it was left out of c4eaf0d. Re-check at
     HEAD that it moves nothing, then let it ride the next ship commit.
  3. w288 (c): the wiki replaced w225 with a one-edge layout and retired the w225 step, but SEAM_W225_ADVERBIAL is still
     shipped and no w288 build exists. Build w288 (c) default-off, with its reach, for the lenses.
  4. SEAM_W256 (reaches only Alma 12:9) and SEAM_W173 (expected to move no line) await their reach. If either moves
     nothing, it rides a ship.
- **From atu-method's 16-class probe on 6acbcab (2026-12-16; its ledger 88823b4):**
  - **Alma 32:13, a regression from a93, held:** the frame span is misread and the w319 break lands at "humble blessed are
    / ye; for a man". Trace and fix it before that verse's hold ever lifts.
  - **Releases with no line change (no lens):** pins Alma 18:5, Alma 19:33 and 1 Ne 9:5, and the switch-gate hold on
    Alma 38:2 (the engine's output equals the held lines in both bands). Each comes off its list by the usual step.
  - **Queue, no action now:**
    - 1 Ne 13:37's lost "peace, / yea, tidings" break (frame-input-join removed it; w319 restores only two of three);
    - Alma 14:27 and Alma 37:43 (FJ_WRONG_MAIN_CLAUSE);
    - 3 Ne 9:15, a clause conjunct with its own subject typed S-b, not S-a;
    - 28 verb-to-object seams typed S-a (16 "bring to pass", 6 "made known unto").
  - The calibration break it names (calibrate_fj_kind_were_it_not on Jacob 2:22) is fixed in dbca96f: _v5_verse
    reads v5 with the w319 step undone, from the committed record.
- **Trailing PP whose noun holds a relative clause: the sweep is done and folds into W130** (detector in private
  reviews/horde-2026-12-16/trailing-pp-sweep/; atu-method 2026-12-16). 3 Ne 5:10 is on a switch-gate hold (the note
  here said "no hold"; it was wrong). The class is the 55 breaks before the trailing phrase only. The 43 breaks inside
  it belong to the pair / series seam (FW-WT-PAIR, w48, w223) or to w53. Trailing "according to" phrases are w212b's
  (w296 (a), which replaced w287's terms). SEAM_W130 (seam_sim ~l.4818) already carries the w148 (a) test, so no second switch: when W130
  is built (build-order item 2), its fresh reach covers these rows, and the 7 free ones (1 Ne 19:8, 2 Ne 10:1,
  Jacob 2:23, Omni 1:22, Alma 56:10, Mormon 1:3, Ether 3:18) go to atu-method with W130's lens pass. Check Alma 56:10's
  parenthesis attachment first (a parse question). Add 3 Ne 28:31 to _w130_phrase as a must-find: a case-marked -ing
  heading a PP object ("before the great and coming day when ...") is a phrase head, not a predicate.
- **A closing dash that opens a line** (atu-method's m204 pilot, 2026-12-16): 1 Ne 21:5's released lines read "...to
  bring Jacob again to him / --though Israel be not gathered,"; the aside's closing dash should end the line before.
  The break already sits there in v4-assembled (bofm_generate), so it is upstream of seam_sim's sp_split (which ends
  the first line with the dash). The live site has 104 lines opening with "--". Many are right: an aside's OPENING dash
  starts its own line ("--and this remnant of whom I speak is the seed of thy father--"). The build must tell a
  closing dash from an opening one (pairing within the verse), with a must-find (1 Ne 21:5) and a must-not (an
  opening dash at a line start), plus a reach. 1 Ne 21:5 stays on ud-fold-held until this ships.
- **Shipped 2026-12-16** (details in each commit): SEAM_PAIR_UNDER_SPLIT + SEAM_W338 + SEAM_W341 (7159eb4, Alma 24:27
  only); SEAM_W339 (w339 + w340 (a)) with SEAM_W173 and SEAM_W144 riding along at reach 0, and review-released.json
  (795398d; 11 pre-gold verses, Omni 1:6 and Alma 43:46 released through it). What these ships left owed:
  - SEAM_PURPOSE_TO_JOIN shipped (d6d4cdd; Alma 4:17, Hel 1:28). Alma 43:47 is released: it comes off w254-held and
    gets a review-released.json row (the hold_drift-time lines). Its page lines change only W339's "that:"; atu-method
    passed them. The engine-layer findings stay open: the series line past the bound (W265, parked) and the input
    break before "even unto bloodshed" (UNLICENSED_INPUT_BREAK). The ruled steps repair both on the page. Probe:
    private reviews/m204-holds-2026-12-16/probe_alma_43_47.*.
  - m204 lists rebuilt on d6d4cdd: private reviews/m204-holds-2026-12-16/rebuild-d6d4cdd/ (00-summary.json; 01-08 per
    static file; 09-engine-review.json, the engine-review route; past_bound tags mark W265 candidates, atu-method's ask).
    Lensing resumes from these lists in atu-method's order.
  - W339's known latent limits (atu-method, not must-nots): Mosiah 12:11, Alma 5:23, Alma 31:29 read as quotations
    (reporter named only in an earlier verse); no "that" break, so no line moves. Any layout change that moves one goes
    to the lens. w340 (a)'s word-for-word citations with no person shift stay unbuilt (no such site breaks today).
  - 2 Ne 4:4's "that" parsed as a pronoun object: a lever-2 parse item for the UD queue.
  - SEAM_W256: its one target, Alma 12:9, is switch-gate held. It comes to atu-method in the rebuilt m204 switch-gate
    batches, with W256 on in that dry publish.
  - SEAM_W341's expected mover, 3 Ne 5:10, is switch-gate held, which is why W341 moved nothing on the published edition.
    It goes to the rebuilt m204 switch-gate batches. (The trailing-PP W130 rows list it too.)
  - review-released.json is also the route for the engine-review holds in m204 (held-lines.json's "engine review
    (w102 (2))" reason): done, as 09-engine-review.json in the rebuilt lists; lensed survivors get rows. A row stores
    "engine_prehold" (what hold_drift compares), and the lens reads "released" (the page, after the ruled steps).
- **SEAM_SUBJ_TITLE: CLEARED TO SHIP** (atu-method, both lenses, 0 rejects; checks on Alma 24:7 and Hel 14:1 clean).
  Reach 12 verses. Patch: private reviews/horde-2026-12-16/subject-title-cut/subj-title.patch (built on 3b122cf; merge
  onto HEAD). Its NP bar acts at any length, possessive titles included (FW-SEAM-SC, FW-SIZE-OUTER). 1 Ne 21:26's
  "thy Savior and thy Redeemer, / the Mighty One of Jacob" is a modified designation, so it belongs to SEAM_W143's
  w143 (b), not this switch.
- **SEAM_PURPOSE_TO_JOIN: rulings in, being rebuilt** (atu-method 2026-12-16). Flip SEAM_W135's Omni 1:2 must-find
  (pending Stan's confirmation, which atu-method asked for) and the Mosiah 18:32 / Mosiah 2:9 weight rows to w259's
  join. Run the whole calibrate_new with the switch on. Exclude a never/not + to result infinitive after a participle
  clause (Alma 11:45). An inverted subject does not come between (join). A predicate adjective does (break). A
  coordinated purpose phrase joins whole and never breaks inside (4 Ne 1:12, FW-WT-PAIR). Then re-run the reach and
  send it to atu-method.
- **Rejected: SEAM_OVERRIDE_WHOLE** (atu-method 2026-12-16, {FW-HANDSET}). overrides.json's lines are older lever-3
  judgments, not Stan's rulings, so today's rules rightly re-split them. Alma 11:45 keeps the engine's line. Not
  shipped; patch and class table in private reviews/horde-2026-12-16/override-whole/. Low priority: list the
  overrides.json entries whose every line the engine now changes (the class table has 163 verses it re-splits) and
  retire them, so v4's input stops carrying stale judgments. The published lines don't change.
- **m204 (b), the held-verse release campaign** (Stan in atu-method's session: "m204 - spend the tokens, release the
  verses"; atu-method 49bf7f6). Build one release list per hold file (UD-fold file first, then the switch gate): a dry
  publish with that file's holds released, against v5-published. Per verse: ref, hold file, reason, current lines,
  released lines; changed lines only. Exclude gold-chapter verses, pinned verses and verses awaiting Stan's retest. Also
  list the verses that release with no line change. JSON to private reviews/m204-holds-2026-12-16/ for atu-method's
  lenses (batches of about 40; the first batch is the pilot).
  - Lists built (one --release-holds dry publish; a per-file run trips anchor C6). Pilot (ud-fold batch 1): 18 cleared
    by both lenses, 22 stay held. Released first: the 15 held by ud-fold alone. Waiting: 2 Ne 4:9 (also on
    switch-gate-held) and 2 Ne 1:7 (also on w254-held) until those files' batches are lensed; 1 Ne 21:5 until the
    closing-dash build ships. 1 Ne 22:17 can never release while its ruled break is not shown. Mosiah 21:26's ruled
    case is now w320 (b)'s break, "pending" until the verse releases.
  - Released so far: 68. Release 1 (9195f7b) is the 15 above. Release 2 (bd0b4b8, sw v553, live-checked) is 53:
    ud-fold batches 2-5 plus 2 Ne 4:9 and 2 Ne 1:7, taken off ud-fold, switch-gate and w254. Both had exact diffs.
    Lensing is paused until the wave 2 fixes ship (PAIR_UNDER_SPLIT, W338, W341 and W339 shipped; SUBJ_TITLE and PURPOSE_TO_JOIN to come).
    Then rebuild the lists on the fixed engine and lens what is left.
  - The pilot's rejects, for the build queue, most frequent first: (1) a subject cut at an appositive or title inside
    it ("the Lord thy God / shall", 1 Ne 17:55; 2 Ne 1:17; "I the Lord / am", 2 Ne 6:18; m105 / FW-SEAM-SG-RETIRED);
    (2) a verb pair split under a95's 20-word line ("And I, Nephi, heard / and bear record", 1 Ne 14:27; 1 Ne 12:7;
    FW-WT-PAIR / w313 (2)(b)); (3) lists on one line past about 10 words or past the bound (2 Ne 9:26, 5:15; w223 /
    w265); (4) a W319 miss, 2 Ne 10:20 ("seeing that" frame joined at 18 words); (5) singles: 2 Ne 2:19, 1:19, 5:1,
    11:3, 3:22, 2:5; 1 Ne 22:4, 18:20. Classes (1) and (2) go in wave 2, since each raises later batches' pass rate.
- **w342, w343, w345: CLEARED, after wave 2** (wiki audit atu-nlp-wiki 9baa0df; canon atu-method 8331600). Each one is
  default-off, with a reach, then atu-method's lens.
  1. w345, W212B guard B: a placeholder "it" is marked positively, on five arms: (i) the parse labels it expl;
     (ii) it has a content or infinitival clause as postponed subject or object ("it came to pass that" is here);
     (iii) a weather / time / extent / place / distance predicate; (iv) a cleft; (v) it is the subject or object of an
     evaluative predicate with a final if / when clause. The list is open, and a miss defaults to referring;
     "happen, chance" are dropped. Alma 29:5 and 62:28 have the same referring "it", so the 62:28 hold and the 29:5
     must-find are reconsidered together and take the same line unless another reason separates them. Enos 1:18 is
     referential.
  2. w342, stacked relatives: a second relative on one noun is classed like any relative. At a clause end, a
     describing relative leans to a break and an identifying one to a join. Inside its clause, the bar holds for
     identifying and unclassed relatives. An open who / which leans to stay with its noun (w256). A that / zero
     relative leans to join at a clause end. w84's "unclassed -> review" route goes for who / which only: when / where
     relatives and relatives on a personal pronoun keep w47's review route. w84's anchor break before the second
     relative is not reached by these rules alone.
  3. w343 (w91): the participle series, one line per member, as w91 specified (FW-SEAM-SA-SERIES). Its join direction
     stays calibrated and held open.
  W108 / W108B: w308 ruled (a) 2026-12-18 (every bar a very strong join, never absolute; it yields only to a named,
  grounded exception, never to length). They are built as very strong join weights, with ship_hold_check on their movers.
- **The engine's whole-verse lines** (2026-12-16): 19 unheld verses are one line past 25 words (Alma 3:11 at 63). Canon
  {FW-SIZE-OUTER} rules the case: no least-bad cut; the line stays long and goes to review. Review has had no consumer
  since b578936. Reviewed by atu-method under FW-REVIEW; its file is reviews/whole-verse-review-2026-12-15/.
  Only 2 Ne 14:3 (38 syllables) and Alma 3:11 (82) are past the canon's 35-syllable bound; the other 17 were picked by
  OUTER's 25-word proxy (one more reason for SEAM_SYLLABLE_BOUND). frame_words does not strip "it shall come to pass,"
  when a comma rides on "pass" (2 Ne 14:3 counts 44, not 38). Fix it on the words, not the comma.
  Missed seams, each one a class:
  1. UD repair: a finite main clause after a fronted when / after frame is parsed as a relative (acl:relcl) on the
     frame's last noun. Mosiah 29:37 ("convinced" on "people"; W319 then finds no main clause; the split goes "...among
     the people / they were convinced") and Hel 4:10 ("succeeded" on "judges"; no line change).
  2. UD repair: an appositive is parsed as a second subject. 2 Ne 14:3 ("every one that is written" as a second
     nsubj:pass of "called"); the split goes before "every one" (w219 / w233).
  3. W121_SAYING lacks "persuade": 1 Ne 3:21 "...did I persuade my brethren, / that they might be faithful" (Stan's
     gold). Goes in the a85 rebuild with show / teach / exhort.
  4. A describing relative's default break is not taken: Alma 21:18 "...to the land of Ishmael, / which was the land
     of their inheritance." (a unique named place; w178 (a) does not reach it). Check the describing cue's weight.
  5. w242 (a) / w306 (a) is unbuilt: a trailing "because of" phrase takes its own line at about 20 syllables
     (FW-KEEP-SCOPE); 4 Ne 1:15 is joined at 27. seam_sim has no such term; a small build.
  Doubts, held: 2 Ne 33:12 and 3 Ne 1:5 (cases for the a85 rebuild); Alma 3:11 (describe or identify decides w324 (b));
  Alma 43:34 and Ether 14:7 (describe or identify; Stan's gold settles them); 2 Ne 17:23 (an anacoluthon; stays long).
  The other 8 are rightly long and logged as reviewed.
- **atu-method's ranked build order after the current waves** (private reviews/build-order-2026-12-16/, 67 classes by
  published breaks changed / size; estimates predate a93, so measure fresh at each gate): 1. SEAM_SYLLABLE_BOUND
  (OUTER_BOUND_WORD_PROXY, ~57 verses; mostly joins, so the over-merge lens matters most; first, since W130 runs on
  top of it); 2. W130 (~45; needs the five engine classes from m190 round 2's over-merge failures fixed first);
  3. OUTER_OPEN_FRAME_THAT_TOP (~25; unblocks MOSIAH_5_12 and ENGINE_REVIEW_HOLDS_NEW_IN_UNDO). Then the classes of 6
  breaks or fewer, in the file's order.
- **Built and approved but never shipped (atu-method's ledger reconciliation, 2026-12-16)**, queued after a94, the gloss
  (done 616a890), a92 and w338, in this order:
  1. SEAM_W173 (w173 (2) (b), built 56815b1; expected 0 moves) and SEAM_W144: each one's reach of record. A reach of 0
     rides the next ship commit with no lens. If anything moves, send the verses to atu-method.
  2. SEAM_W256 (w256 (a), built c3c708f; reaches Alma 12:9 only): reach, then atu-method's lens.
  3. SEAM_W87B (approved in 27a8ef1), SEAM_W143 and SEAM_A34_TAG: none is in either edition-flags list. The pins for
     1 Ne 10:11, 10:17 and the nine noun-appositive verses still stand in final-pins.json. For each switch: confirm the
     approval row, run the reach, and list which pins its ship would make redundant. Pins come off only by the usual
     pin-release step. A34_TAG alone leaves 1 Ne 8:35 open; 1 Ne 8 is now gold, so judge the engine side.
  4. TF 1.2's two owed items, now that the first provenance record is committed: "curated" follows hold_drift; and
     LF-normalised hashing in provenance.py and gold_sha() together, on gold wall 4p's cat-file --filters precedent.
  SEAM_W130 stays held (the m190 round-2 hold, never re-measured). A re-measure goes to atu-method as a normal reach.
- **SEAM_W121 ship condition** (atu-method 2026-12-13): rebuilt under w313 in 3f5271b (a saying verb's content clause
  releases only at its own that / whether; thought verbs keep their content). `calibrate_speechframe_purpose`,
  `calibrate_slot_reopen` and `calibrate_w187_this_much` hold W121 off inside themselves, since their cases sit on say /
  tell / declare / command frames. Before W121 flips on, re-run all three with W121 on. Each must-find and must-not must still hold, or be re-grounded the way Mosiah
  23:36 was in BAR_COMP_FIX. Otherwise those two calibrations test a configuration the edition does not run.
- **`w238.py` GATED keeps 2 Ne 24:29** (superseded 2026-12-13). SEAM_DENIED_LIST is now a lister only: it joins
  nothing, because the corpus has no marked just-because / not-because-X-but-because-Y case to calibrate a join on (FW-DENIED;
  every unmarked site is a judgment, framework l.496). So the engine never owns that verse, and the earlier "drop it when
  the switch ships" note is moot. The lister's sites are a review list for Stan's gold readings (m191 / w314), kept
  private; never engine joins. Pre-existing drift to watch in a82's dry run: the engine base breaks 2 Ne 24:29 where
  live v5 joins it (not the switch's doing). Alma 60:13 and Mormon 9:31 stay in the step until a class rule reaches them.
- **Step provenance v5.1** (`4-process/design-step-provenance-v5.1-2026-12-14.md`): v5 (29b95c4) approved with conditions by
  both lenses; v5.1 writes the ten conditions in. Build order: the `_guard_protections()` suffix fix (own commit, test
  publish), the `_step()` refactor (identical output), then the record.
  - Done: the guard suffix fix (47b9361; test publish 0 verses changed) and the `_step()` refactor (f870c4c; 0 verses
    changed, 15/15 pregold files byte-identical).
  - Done: step 3's first part, the in-build step chain (148bdd3): `provenance.py`, with C1's chain over every oral writer,
    C3's al() offset-collision stop, and C10's close after the gold layer. Identity test publish 0 verses changed; the
    planted uncovered write (`--plant-uncovered-write`, dry only) is red.
  - Done: the record's header and C2's dirty guard (0fe5caa): build commit, v4-assembled tree hash, dry flag, the
    chain's read hashes; a real publish from a tree with v4-assembled modified or untracked is refused. Identity test
    publish 0 verses changed. Also 839b87f: a real publish refuses BOFM_R_* parse switches.
  - Done: the record file (bb6b664): `data/provenance/step-provenance-{oral,silent}.json`, each writer's moved verses with
    break sets before and after, replay-checked; written on a dry run with `--keep`, staged and checked (L1) in a real
    publish. Then 96dfe34: the record is checked as a public file (no reason text; shape only), and pending retest draws
    are withheld (count kept). Identity dry runs 0 verses changed. The first real publish commits `data/provenance/` too.
  - Done: the A7 read-back (760d0e8) and the seam_sim carrier (b00e07b): every seam's verdict (A2 / A10 / C7, A1
    oc-min, A8 split drops) and every pass's step, from the input to the band files, checked in every build
    (`provenance.check_carrier`: replay, ownership, the run's must-finds; D1 / D2 as atu-method cleared). Identity 0
    verses changed. The carrier stays in the build's temporary folder for now (about 4 MB per band).
  - Done: the tag table and the record's seam_sim section (46d241d): `provenance_tags.json` maps every barred /
    undecided tag in the engine's source to a public ID (checked at commit time when seam_sim, w71_anchors or the table
    is staged); the record now holds every seam's verdict per verse, pending draws withheld. Identity 0 verses changed;
    record 4.3 MB oral, 3.8 MB silent (under atu-method's 10 MB line).
  - Done: the env guard (6ee18ce, atu-method's request): a real publish refuses every environment switch the publish
    chain reads, found in its source on every build, whatever its prefix (the BOFM_* parse and decision switches were
    the open gap).
  - Done: the settle's select rows (fba3d77, A6 / C6 / C9): each length-cap stamp's source (kept > evaluator >
    discarded) and each select's offset, cap and test, in the record. C9's unit at fba3d77 is 18 verses, 31 selects,
    31 rows. 16 of the 31 act on a stamp made only in a discarded branch; measured directly, every kept line fails its
    test, so the vetoes are correct and the gate is set on that unit (63b6dc6; a real publish stops if it moves).
  - Done: the protections scan (A5 / C4). Part one (c8028db): every verse-keyed list in the publish chain's modules,
    read at run time and classed by use in `protections.json` (asserted by hash). Part two (7488c69): every read of a
    pins / overrides / hold file, by function. A new list, a new read, or a read whose path the scan cannot resolve
    stops every build. Identity 0 verses changed.
  - In progress: the protection writers, one group per commit. Done: seam_sim's 13 lists (25ebf2a): each test goes
    through one writer and lands in the record as `exempt:` on the seam or `skip:protected:` on the verse; a test that
    bypasses it stops the build. Identity 0 verses changed. SPEECH_ADJ_HELD retired (3d5d3f9; the parse ledger now
    protects Mosiah 15:6, and a calibration fails if it loses the record). Group 2: hold_drift / apply_pins / gold_layer
    in the record (gold verse keys only). Group 3 (a2d0f2e): the 14 publish steps' skips, by source, through
    `publish_steps.skip_protected` and a `--protected-out` file each step is given. A protection test on a step's apply
    path outside it stops the build. Identity 0 verses changed. The verdict lists' `literal:` entries closed C4 (8951333;
    identity 0 / 0; _LISTED marked inert today, 04626f3). The record-size rise after the pair: the two corrected verses'
    seam verdicts only (private lever2-pair-2026-12-15/results.md).
  - Order agreed with atu-method (2026-12-15): lever 2's per-verse pair (Alma 46:28, Mosiah 13:25; done, 3cd3237);
    then the `literal:` entries; rule 4p; TF 1.1's rebuild; lever 2's C5/C6/C7 trial. Queued after the pair: the dry count for the
    wiki's mc9 (a trailing phrase after a broken D4 pair that attaches to the members' shared head, Ether 1:33's shape).
  - Required step (atu-method, 2026-12-15): any commit that changes `protections_scan.py` or its read vocabulary runs
    the real-path e2e - a planted new read of each kind, gold.json included, must stop a dry publish. The script is
    private (`bom-reader-private/reviews/step-provenance-record-2026-12-14/protections-c4-writers-g2/prot_e2e_reads2.py`):
    the gold wall keeps the gold file's name out of the scan itself.
  - The commit-time rule 4p is built (a95d21e, Stan's a96). The closed owner list is in provenance.py and held equal to
    the code. On a dry run's real record only the dry flag is red. It checks nothing until the first real publish commits
    a record (the a93 ship).
  - The committed record (data/provenance, about 8.4 MB, both bands): atu-method cleared its size and public placement
    (2026-12-15) on one condition. After the first two full publishes that carry it, report the repo's packed growth per
    publish (`git count-objects -vH` before and after). Over about 1 MB packed per publish: write it only when it changes,
    or gzipped.
  - atu-method answered (2026-12-15): w304 does not cover the committed v5-pregold file; the record's withhold stays.
  - TF 1.1 waits on the record.
- **SEAM_W321** narrowed (a88 + w331 (a)) is built (9871e73, default off). Its test publish moves Alma 36:30 and Ether
  12:35 only. **a92** asks Stan to ship it.
- **SEAM_W319** (w319 (b), w329, and w332 (a) folded in; default off). Rebuilt as a step after the layout (c120bf9); w332
  (a) folded, with the fronted "where" and atomicity fixes A-E (bb09ca0); B and E narrowed (64c6edd). SEAM_W319_AICTP is
  gone. atu-method's three lenses on c120bf9 are in (no new class). The delta reach of record (c120bf9 W319+AICTP to
  64c6edd W319: 23 site verses, 0 review holds lifted) went to atu-method 2026-12-15 for its delta review
  (`bom-reader-private/reviews/w319-w173-2026-12-14/reach-w332-fold/`). atu-method: ship, no holds.
  - **a93 shipped at a98's 15: published 3498150 (2026-12-16).** The live check found 329 moved verses, all 329 identical,
    sw.js v548. The baseline was re-set under a99, and v6 refreshed 329 verses. The first committed step-provenance
    record is in this commit. Its packed size is about 0.94 MB for the two record files, as full objects with no delta
    yet; the whole commit packs to about 2.49 MB. That is under atu-method's 1 MB-per-publish line for the record; the
    second publish's figure is still owed. tf_labels: 18686 line starts, engine 2848, other 15838.
  - **a94 shipped: 3b122cf (2026-12-16).** BOFM-R-FTHAT is folded into the parse cache (5 verses, 18 fields) and its
    switch retired. Only Mosiah 1:9 moved, cleared by both lenses; it is live-checked on v551. The baseline showed no
    regressions, and v6 refreshed 1 verse. The record's packed growth at this second publish is 1,890 bytes (git
    pack-objects), and atu-method closed that watch.
  - **Alma 7:16 stays held** (atu-method's read of the ship test). Lifted, the base engine joins "doeth this, / and
    keepeth" against w329 (c2)'s anchor (framework l.327). Owed after a93: its held lines plus the break before "the
    same", as a hold-line update or a pin with Stan's OK. Say in it whether the "yea, he will remember" split is wanted;
    if so it needs a lens.
- **Formula-"that" parse class: BOFM-R-FTHAT built** (lever 2; default off, BOFM_R_FTHAT=1; uncommitted, `wt-fthat`).
  The formula's "that" goes to the main clause M, M becomes ccomp of "pass", and the frame becomes advcl of M. It
  reaches 5 of the 12 counted sites: Jacob 5:75 and Alma 24:17 (M a parataxis of "came"); Mosiah 1:9, Mosiah 1:15 and
  Alma 18:40 (M a second ccomp with a resumptive "that"). The corpus-wide reach is asserted, a61 undoes none, and
  calibrate_fthat passes 10 checks with the switch off and on. The first line reach on top of W319 moved Mosiah 1:9
  (w332 (a), right) and joined Alma 24:17's frame onto one line. That join is an over-merge: w176 (a) leaves a second
  clause with its own subject but no subordinator unscoped. That question is now w334 (atu-nlp-wiki a3bb892; the parse
  count is 29 sites in 26 verses, in `reach-fthat/`). w334 was ruled (a) on 2026-12-15, and live Alma 24:17 already
  breaks as ruled (atu-method rulings-execution, 2026-12-18). Still owed: the w176 detector change, and releasing the
  Alma 24:17 hold, whose reason still says "pending w334". The release rides the next bundle as a line-neutral part, once
  the engine is shown to give the published lines without the hold.
  - Not this misparse (atu-method agrees): 1 Ne 14:1, W of M 1:15 and Alma 30:1 (main clause in a later verse); Ether
    6:4 (the formula restarts); 4 Ne 1:47 (sentence split; it was under atu-method's PARSE_SENTENCE_FUSION, f3cbf20,
    which atu-method dropped on 2026-12-15 (option c): its structural signature reached 1535 sites, 7 of them real
    fusions, and reading the printed sentence end is barred by FW-PUNCT. The split direction is a separate shape, not
    queued. Evidence: private `reviews/parse-fusion-2026-12-15/`).
  - Done, lever 2's per-verse path (3cd3237): Alma 46:28 and Mosiah 13:25, the main clause read as a relative on the
    frame's object, corrected in the parse ledger to BOFM-R-FTHAT's target shape (trees confirmed by atu-method). No
    line moves: both frames sit on a short line.
- **w47 cue coverage** (Ether 1:3's class): 461 W320/W324 relative sites keep the subject's words on "neither cue" (398
  verses, 205 on no list). atu-method takes the count to the wiki; the remedy named is the existing v3 describes /
  identifies pass over those sites, not a new cue.
- **SEAM_W320 and SEAM_W324: shipped** (a89, 48b1831, 2026-12-14; holds Alma 2:30, Alma 43:23, Alma 19:31).
  - Class fixes owed before any pin or hold on a W320/W324 verse lifts: (iii) a verb line under the floor before an S-a
    seam (3 Ne 4:14), widen the w79 join; (iv) a merged-aside line past the outer bound keeps the licensed seam between
    its asides (Alma 4:15). (i) lone pronoun and (ii) three asides on a line wait on the wiki. Retire m105's Mosiah 18:1
    must-not (seam_sim l.15506) when W324 becomes the default.
  - Mosiah 20:3 and Mosiah 7:21: atu-method's lever-2 item 5 (a topic taken up by a pronoun should be dislocated).
  - The bare-topic give-way cites w128 (i) + m105. Closed in 092d847 (atu-nlp-wiki e0dec68).
- **SEAM_W322: shipped** (a91, a0a9f2e, 2026-12-14; w322 (b) + w328 (a), with W322B and W322_BOTH folded in; no holds).
  Audit D's comment fixes are in 78790a6. Lever 2's queue keeps the attachment questions on 3 Ne 19:25, Alma 31:32 and
  Alma 18:35, and Alma 50:31 (an infinitive acl; class question with the wiki).
- **SEAM_W320_FJ** (edeb9f7, sub-flag of W320, default off): no frame join-default inside a W320 offset; w86 (a)'s S-a
  seams between asides stand. It was expected to ride with W320, but a89 asked about SEAM_W320 and SEAM_W324 only, so it
  did not ship. Owed: its publish-diff reach on the live edition (a0a9f2e) -> atu-method's read -> its own question to
  Stan. Alma 52:33 waits for SEAM_PART_CONJ's own ship.
- **SEAM_SPEECHFRAME_TREE** (db1aeb0, default off): the speech-frame bar's LINE trigger read from the tree. Reach on the
  **Shipped** (a90, fd1c00c, 2026-12-14; holds Alma 22:35, 3 Ne 10:17, Alma 7:16 - the last comes off when SEAM_W319
  ships). Owed:
  - class fix: w288 (c)'s short subordinate-clause join enforced on ordinary layout seams (today consulted only on W320's
    path); lifts Alma 22:35's hold;
  - class fix: frame_join_site reads "according as" (according = mark, as = fixed); lifts 3 Ne 11:28's hold;
  - narrow reading (4)'s arm (the frame hangs on t's head; 66 sites, about half not speech frames): only a parataxis frame
    or an advcl with no subordinator or with "as", and t the subject or expletive of the shared head;
  - the slot test counts an addressee object ("commanded you") as filling the slot; branch (2)'s xcomp arm holds Hel 8:10
    ("began again to speak unto them, / seeing that"), not a frame;
  - write SPEECHFRAME_TREE_LOG to a file like the other logs;
  - retire SEAM_SPEECHFRAME_OUTSIDE once TREE ships;
  - 3 Ne 10:17: the wiki allows the break (w128 (i), atu-nlp-wiki a5cf08d); release its hold when the wiki's w58 audit
    reports (atu-method will say).
- **BOFM-R-CMP fold** (atu-method's spec, 2026-12-14; after W322's scan). The runtime repair (parse_repair.py l.160-179)
  becomes correction-ledger records in build_cache, on the route of the where-relative fold (696d575):
  - enumerate every firing over v0-cache (Alma 36:30 is the one W321 needs) and report the count;
  - one ledger record per firing: the repair's ID, before / after head and deprel per changed token;
  - identity: build_cache base + ledger equal in all 15 books; v4 before vs after the fold, 0 verses differ; the engine
    edition vs v5-pregold, 0 verses differ;
  - retire the runtime repair only if it then fires on 0 verses; else keep it and log why;
  - keep its must-find (Alma 36:30's "that" marks "prosper" under "know") as a check on the folded cache;
  - list the verses TF 1.0 goes stale on until TF 1.1's first build, here.
- **Gold-study back end: two files owed, formats to come** (atu-method 82a41d6,
  `2-evidence/gold-study-build-plan-2026-12-13.md`, "Back end"). Both go in the private gold-study folder's `backend/`.
  (1) `engine-<commit>.json`: the raw engine lines for each verse. One file per commit, never overwritten, written to a
  temp file and then renamed. It fills practice (dev) chapters only. It waits on the trace redesign and the single
  pin-and-hold off-switch. (2) `scores/<chapter>.json`: written by the scorer when a test chapter is scored; the commit
  and aggregates only, never per-verse rows. Its existence is the w304 seal. atu-method sends the exact formats after
  the scorer (c) re-audit.
- **Publication (b) is live and runs itself** (5c3dd20 first publish, 1 Ne 1-3; the Windows task "readers-bofm gold
  publish" every 5 minutes, 154dc2b). Owed:
  - **m194 (a), ruled by Stan 2026-12-14** (atu-method method-decision-log.md l.208): on a verse his frozen gold
    covers, gold wins and he edits it on the gold page. When sync_v6's sync is built, it refuses a v6 change to a gold
    verse and tells him to reopen that verse on the gold page. The same sync treats a verse equal to one of its previous
    bases (`_base.json` "previous") as a stale save: it asks Stan and never applies it (atu-method, 2026-12-14).
  - F3 follow-up: a refusal inside gold_import's first look that names a chapter posts that chapter's publish note.
  - Within the week (atu-method's verdict on 97efe93): F5 (the shrink guard cannot be reached: make it reachable or
    drop it), F8 (the on-disk TF base is still labelled "published"), F9 (list covered pins privately), L1-L4.
  - m195 (a): a public commentary tier on each hand-lined verse, published by readers-bofm, comes later; nothing asked yet.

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
   feed into criteria/weights"*). **All five met** (2026-12-03): 18:7 joined (w54 + frame repair);
   18:9 "/ even until death" (a61 attachment + w53) with the series whole (w48 all-or-none counts a
   member with no phrase of its own, `SEAM_W48_PHRASE`, -77 lines book-wide); 18:10 "/ as a witness"
   (S-h) and the pair joined (m101). D3(b) no longer scores a trailing time phrase (w54).
   - Alma 56:51 moved to WATCH (atu-method on eb4dec1).
   - **Parse class, not yet repaired:** a purpose "that + might / should" clause parsed as a
     complement (Mosiah 18:3, 18:25, 18:31) - barred as a complement instead of joined as a21
     purpose; same line either way today. For a61 round 2 or a class repair.
   - **Long lines the wiki asked about** (18:5, 18:24, 18:28, 18:34): each has only an S-h or a
     sub-9-word subject seam, which cannot reach 5 at pressure 3 without a motivation; 18:5's
     "where" relative goes to the a70 readers.

**Preview online (2026-12-03, Stan: *"Put the new ones online; it's easier to read them there"*):**
bomreader.com/preview/ shows the simulation's read-aloud lines (engine with a73, m104, m105, w62, R7 purpose infinitives; m106 off, 25,433 lines,
words checked identical to `v5-published`). The published edition at bomreader.com is unchanged.
Rebuild after any engine change: `seam_sim.py <dir>` → copy `<dir>/oral/*.txt` to `preview/text/`
→ `build_book.py --all <booklist pointing at preview/text/> --out preview/books`. `preview/index.html`
is `index.html` with shared assets pointed one level up and a banner; regenerate it if `index.html`
changes. Remove `preview/` when the simulation ships or is dropped.

**m106 pair rule: passed the audit gate, held OFF** (2026-12-03). Built in four rounds on atu-method's
two-lens audits (`2-evidence/m106-pair-rebuilt-2026-12-03.md`); round 4 (e3b95fa) verified by atu-method:
52 verses at N=6. Default stays `SEAM_PAIR_N=0` because Stan wants the literature behind paired-verb rules
first: atu-nlp-wiki's pass on verbal hendiadys, pseudo-coordination, serial verbs and the macro-event
property may reshape it. Held with it: the under-join count (Mosiah 18:14 "and they arose / and came
forth", 1 Ne 11:27) and m108 (Stan's).

**m109 / lever-2 pilot: held on Stan's m111** (call budget, atu-method 2026-12-03). Built and measured:
PPCHE gold, Stanza measured (`2-evidence/m109-ppche-stanza-measurement-2026-12-03.md`), design approved
for a held-out pilot (`4-process/proposal-lever2-ppche-examples-2026-12-03.md`), C1 / C2 detectors counted,
C1 narrowing dropped (no easy subset). Waiting: m111 - atu-method recommends (b) a 50-run batching check,
then the held-out C1 + C2 trial at 20 per call (~200 runs); the BoFM run (~736) gated separately. No calls
until he rules. SEAM_VCONJ dropped (kept at 0 as the record).

**m115 C2: audited, never applied (stalled since 2026-12-03; atu-method's ledger, 2026-12-04).** The reduced overlay
(603 entries) re-simulated at cd21f29: 38 verses, no residue. Owed: (a) re-run it on the current base (increment 12 +
the shipped switches) - verse count, and every move / removal checked against the auditors' graded-fine list (a new
move is residue, to atu-method); (b) a short committed line-diff doc for Stan, both bands, before / after; (c) on his OK,
apply to v0-cache as its own commit, then ship the live-text change as an increment. Runs alongside the SA batch.

**Correction, 2026-12-13 (atu-method, from its 2-evidence/c5c6a-bom-run-results-and-slice-protocol-2026-12-12.md; checked
against this repo's private run folder reviews/c5c6a-bom-design-2026-12-12):** the two entries below were stale. C5 and C6a
both RAN on the Book of Mormon on 2026-12-12 (m168), with the audit pair on every both-differ item; Stan judged the C6a
blind slice (m169 / m170): reader side 92 of 100, Wilson lower 85.0%, control not void; the m173 round-2 survivors (A 65,
B 18) are in the private silver correction log (silver-correction-log-complement-wh-2026-12-12.json, label only, not
applied). What is still open in lever 2: **C7** is not open as a build: it ran (see below) and failed; whether it is
redesigned is Stan's m202 (atu-method recommends dropping it under m115). Also open: the relative-that class brief
(atu-method writes it); C5's optional judging sitting (not taken, not scheduled). Ledger: C6_C7_TRIAL_NOT_STARTED is
closed (atu-method 9b7d640, 2026-12-15); C5_NOT_BUILT is closed (run 2026-12-12; nothing from it is applied to the live
parse).

**m128 / m129: lever-2 C6 (relative clauses) + C7 (participle clauses) trial on PPCEME - ruled yes; C6a ran on the Book
of Mormon 2026-12-12 (above). C7 ran: harness c56-bom bffc63e (2026-12-11); run 1 FAILED m115's gate on NT, 16 fixed :
22 broken (private reviews/lever2-c5c6c7-2026-12-11/run1/C7/score.md; the failure is the post-noun circumstance shape,
8 : 20). An earlier line here said "C7 never started"; that was wrong (corrected 2026-12-15). Redesign or drop: Stan's
m202. Defects atu-method found, owed only if m202 picks redesign: (a) c56-bom's C7 detector tests only the clause's head
word, so it misses being / having clauses (m129's anchor Alma 18:16 among them); (b) clause_info drops 3 of 76
IP-PPL / RRC nodes in authnew-1611-e2-h, cause not traced; (c) pceec_to_conllu.py l.153 maps every IP-PPL to advcl
whatever its parent, so 731 IP-PPL under NP come out advcl in gold/*.jsonl - anything reading those files as UD gold
inherits it.**
C6 (m128, Stan: *"Let's do the relative clause trial"*): what kind a *which / who / that* clause is and which node it
hangs on, scored on PPCEME release 4 (CP-REL, CP-REL-SPE, CP-FRL, CP-CLF, CP-THT). C7 (m129): whether an *-ing* clause
describes a noun or adds a circumstance (IP-PPL, RRC). About 100 runs each, trial only; a Book of Mormon run needs its
own approval after a pass. Owed first: the trial design to atu-method - m115's question format ("none of these" and
Stanza's own call always offered), the label-to-option map, the held-out split, calibration items, run count, gate
numbers. **No runs until atu-method has read the design.**

**m112: lever-2 C5 "purpose or complement?" - ruled (a); RAN on the Book of Mormon 2026-12-12 (correction above;
ledger LEVER2_C5_NOT_BUILT is closed). Nothing from it is applied; the optional judging sitting is not taken.** Trailing
to-infinitives and *that … may / might* clauses, tested on the AV + Tyndale held-out set; `lever2_trial.py` has C1 and C2
only, and `purpose_eval.py` (d643946) measures Stanza's own call, not C5. It is the clearance SEAM_W57D waits on (w77).
Folded into the C6 + C7 trial design (same m115 format, its own gate numbers).

**w89 "a group met before" - audited (atu-nlp-wiki 2982be1), not built (ledger W89_MET_BEFORE_NOT_BUILT).** Queued
after the SA set, CONJ_CLAUSE's rebuild and the G4 / G6 fixes. Route: (1) re-cut the inventory on the sign's definition
first - no earlier inventory figure is cited as the sign's; (2) a §7.3 design note to atu-method before code: the
met-before weight toward one line on whole-series nominal sets, pairs and trios only (4+ waits until measured), three
fixed nearness steps (same chapter / within five chapters / farther), association minimum 2, fit inside the frozen
by-book split; (3) membership: a group closed by a shared postmodifier (Mosiah 18:2); other w84 (2) firings to review;
"the FIRST member has a determiner" (the any-member reading misfires at Alma 43:44 - a must-not); Mosiah 22:12 one
series, to review; (4) build behind a flag, fit against Skousen, the two-lens audit, then the framework step 3 text at
ship. (w88's four this / these anchors - Mosiah 8:4, Alma 13:16, Alma 26:30, Moroni 9:11 - become class checks "sent to
review" when w88 passes, never MUST_NOT entries: v4 already breaks three.)

**w90 a member with a dependent of its own - audited (atu-nlp-wiki f1c5c2f), not built (ledger W90_NOT_BUILT, replacing
OWNDEP_WEIGHT_RULED_ZERO).** Queued after increment 15, the w93 witness and the bar traces / V2 reach. Route (wiki/seam.md):
(1) seam typing and membership by function first - the live +1 for any member with its own dependent narrows to this
weight; (2) re-cut the inventory by both members at the seam on framework §2's count, series by function, and report the
overlap with w89's met-before sign; (3) the weight behind a flag: nominal series only; both members at the seam conjoins
of one series by function, each with a dependent of its own (no determiner, possessive or - for now - attributive
adjective); 0 below 9 words of coordination; "and"-built cardinals excluded; sized against Skousen under w85; (4) the
must-nots Mosiah 18:28 "and to those priests that stood in need" and Ether 6:11 "and forty and four days" (added
2026-12-04); (5) anchor_report must-passes: Mosiah 18:2 "/ and the redemption of the people", 3 Ne 30:2, the m107 four;
then the two-lens audit. Review: Hel 8:24 with w89; Alma 52:31 on the watch list.

**Validator update owed: validate_frame_predication_merges** still encodes pre-w37 a73 (a frame line ending on a comma is a
violation); framework l.103 licenses the S-d seam after a time / place frame. Update it to check the current canon; the diff
to atu-method before it lands (the +5 of increment 15 were this).

**w88 four kinds of relative clause - audited (atu-nlp-wiki d300168; framework l.79), not built (ledger W88_NOT_BUILT).**
Folded into the w85 / w87 §7.3 design note: (1) pronoun heads (*those* + relative, *that which*) barred wherever the
relative does not end its clause (anchors Alma 14:14; Hel 2:8 "all those which belonged to his band / to murder" must not
split); clause-final takes w87's defining lean; the not-final bar covers every defining or unclassed relative; (2)
sentential relatives: only *which thing* / *for which cause* give S-a (2 Ne 26:21 must not match; Mosiah 7:27 must not
break); other *which* + noun to review; (3) free relatives: no seam after the wh-word, m104 / m105 hold; (4) *this* /
*these* + relative to review - Mosiah 8:4, Alma 13:16, Alma 26:30, Moroni 9:11 as class checks "sent to review"; (5) 1 Ne
1:20 moved from MUST_NOT to WATCH (done 2026-12-04); (6) Jacob 2:24 measured, outcome reported. C6's part-1 calls are the
parse-side evidence if the trial runs first.

**m116 / w72 (a): the forced split - ruled, never built (ledger W72_FORCED_SPLIT_NOT_BUILT).** A line past the outer
bound with no named keep-reason splits at the licensed, guarded seam with the highest boundary strength (a node count
with function words attached); balance breaks only a near-tie; the count ranks seams and never licenses one. Owed: the
§7.3 design to atu-method first, then a build behind a flag, simulated on the anchors and the whole book with the
Skousen column (Ether 1:43 must reach "/ upon"), then the two-lens audit. Queued after the SA batch.

## After Stan judges the simulation, before anything ships

7. **a61 aimed parse check** — **run** (Stan, via atu-method: *"then what are you waiting for"*):
   two line-blind UD readers on 16 queued verses; 34 corrections both agreed on, all passing the
   tree-validity gate, in `data/text-files/v3-adjudication/a61-parse-overlay.json`
   (`5-machinery/scripts/a61_merge.py`). The SIMULATION reads it; writing it into `v0-cache-conllu`
   waits for the shipping gates. **Round 2 queue:** Mosiah 18:30 ("eyes" made the predicate of
   "are they"), Alma 56:51 (two subjects on "began"; "and" hung on it), 2 Ne 24:4 / 24:2 / 24:19 /
   3 Ne 23:6 tokens the readers split on, and the extras the readers flagged outside their questions
   (Mosiah 18:13 "as a testimony that", Mosiah 2:11 "kept", 2 Ne 24:12 "O Lucifer", 3 Ne 23:6
   "he said"). Added 2026-12-02 from the D4 parallel-member read: 2 Ne 3:14 "of the fruit of my
   loins" hung on "obtained", not "promise" (the one wrong D4 break: "…of the Lord, / of the fruit
   of my loins, shall be fulfilled"); 1 Ne 16:10 "to his great astonishment" and 2 Ne 3:15 "by the
   power of the Lord" hung on the earlier verb (right line, wrong reason). Alma 5:16 "hear the
   voice of the Lord, saying" hangs "saying" on "imagine" (the guard now bars it regardless, 0910c29).
   Added 2026-12-03 (`2-evidence/m104-m106-sim-deltas-2026-12-03.md`): **Mosiah 18:25**, Stan's
   approved layout, an anchor not yet met - "worship" and "assemble" both hang on "gather" (teach /
   worship is the pair; "assemble" restates "gather"), and "that they should gather" is read as a
   complement of "set apart" (purpose-as-ccomp); Mosiah 18:3 "as many as" is the fronted object of
   "teach", not an advmod; 2 Ne 27:27 two sentences run together ("he made me not? Or shall …" now
   share a line); Alma 23:6 root "sure" (the forced break falls in "Ammon / and his brethren"). Added 2026-12-04 (atu-method, SEAM_LINE_END): **3 Ne 12:37** "for" is the mark of "cometh" (parsed ADP), and "yea / nay" hang under "be"; the verse is pinned in final-pins.json until this lands, then the pin comes off. Added 2026-12-04 (SEAM_D3B_FRONT's reach): **Alma 12:13** "insomuch" (of "insomuch that it has not been found in us") hangs on "awful" instead of the protasis, so "/ then will our state be awful" takes a result join-default. Added 2026-12-04 (atu-method, D3 frame-edge read): **Alma 9:26** "hence" ("not many days hence") hangs on "come", not on "days" (pinned joined until this lands; sweep: 2-evidence/postposed-time-adverb-sweep-2026-12-04.md); **2 Ne 9:33** "for" is the subordinator of "for a knowledge … shall smite them" (parsed ADP, so the clause has no subject; the 3 Ne 12:37 class).
7b. **Rebuilt on w60 without the comma, done** (8839848 and the commit after it; framework:
   *"A binding boundary that flips on a comma is a punctuation-driven decision and is
   forbidden"*). D4 register weight on pairs only (m102). Test (2)'s cases settled by two rounds
   of a70-style readers (`participle_queue.py` / `participle_merge.py`,
   `data/text-files/v3-adjudication/participle-supplement.json`; calibration 5/5 from both, 97%
   agreement), so framework S-a now runs as written with Stan's 18:21 intact. **Left:** the review
   list each run writes (`part-review.txt`: test (1) complement cases, test (3) motion cases, and
   the test-(2) cases the readers left undecided), and two test-(1) misses the readers flagged
   (perception verb + object + -ing: "hear the voice of the Lord, saying"; "beheld Lehi … coming").
   Original spec, for the record:
   - **D4 parallel member:** the twin directly before, with no coordinator between (the wiki's test),
     and the matrix's register weight (atu-method: build it, +1 narration / +2 heightened, by
     speech span).
   - **Free participle clause:** release a non-finite participial advcl with its own dependents (no
     "to"); keep the bar for to-infinitives and perception verbs. The participle's form is the test
     (Quirk §15.61). Calibrate it on the must-find cases Mosiah 19:1, 2 Ne 2:11, Mosiah 18:13 and the
     must-not cases 1 Ne 11:24, Alma 43:13, 3 Ne 11:32; report the line change against +79.
   - Report what holds Ether 13:23 "insomuch that" (atu-method).
8. **a68: the 166 held verses** get the restored parse, then are measured. **Measured 2026-12-03** (f81db3c, `2-evidence/a68-held-verses-on-the-w37-engine-2026-12-03.md`): in scratch, through the shipped engine, 110 change their lines. The live parse is written only after atu-method's over-merge audit passes.
   - ~~**a46: the 8 Isaiah verses** go to a61's aimed parse check~~ **Done in a61 round 1** (the 8 from the 2102 scan: 2 Ne 17:23, 23:17, 24:2, 24:4, 24:12, 24:19, 24:26, 3 Ne 23:6). Both readers: 23:17 and 24:26 correct; the other six wrong, 16 corrections in `a61-parse-overlay.json`. Added here in error on 2026-12-03 and closed the same day.
9. **Shipping gates:** `violation_diff.py` (a7's per-violation set-diff; built) on the
   candidate; `quality_meter.py`; a7's re-baseline from a known-good state (never done; the
   baseline has not controlled since 2026-05-29); bump `sw.js`; verify the live site.

## Older loose ends

10. **a47 follow-ups** ([`2-evidence/a47-audit-2026-12-01.md`](2-evidence/a47-audit-2026-12-01.md)):
    `data/parses/llm-direct/2nephi.conllu` has 8 sentence blocks with restarted token IDs;
    `validate_severed_complement_ud.py:118` and `validate_frame_predication_merges_ud.py:143`
    still match only `acl:relcl`; Rule 17 precedence is unimplemented in
    `validate_rule_19_ud.py`.

## From meta-llm-wiki's read of this repo (2026-12-14; the four defects it found are fixed in 735d66d)

- **`a_id_check.py` has no caller.** It found a78 missing only because meta-llm-wiki ran it by hand. Wire it into the
  pre-commit hook for any commit touching the two decision files. The hook is guarded against in-place edits
  (P4-LIVE-GUARD): make the change the guarded way, not around it.
- **The w58 `unaudited` mark.** Rows "Decided by Claude under Stan's delegation" carry no `unaudited` token. Read
  w58's wording first, then mark the rows it covers or record why it does not apply here.
- **Full re-check of this file's older items** (its header says the last full check was 2026-12-02).

## Stan's own (not Claude's to do)

- a25 (b): restrict or rotate the old Google API key in the Google console.
- a28: audio stays hidden until you decide whether the edition has audio.

## Added 2026-12-03 (atu-nlp-wiki w73, Stan)

- **Ether 1:43 is Stan's counter-example to the defining-relative bar** (w66 (6)): he adopted Skousen-2009's *none greater than the nation / which I will raise up unto me of thy seed / upon all the face of the earth*. **Not built** while the bar stands until the gold pilot. Its *upon* break waits on w72. Sentence 1's series (*of thy seed, / and of the seed of thy brother, / and they who shall go with thee, / a great nation*) is a test case for a same-function D4.
- **Skousen beside every simulation report** (Stan: "a validation of skousen as an external check and a failure to have done so"). Each changed line is to be listed with Skousen's lineation, marked toward or away. It is evidence only: never a pass criterion, and Stan's marks govern (m92). The comparison runs locally: Skousen's break positions stay out of git (third-party arrangement); only counts may be committed.

## From the SEAM_DASH_SPLIT two-lens verdict (atu-method, 2026-12-03)

- **Three published breaks that are live defects in v5, whatever the flag does** (queue as fixes):
  - Alma 22:27 *the Lamanites / and the Nephites divided* (m40, a subject cut);
  - 3 Ne 6:17 (a headless free relative);
  - Alma 11:25 (a fronted object, m104).
- **a61 parse-check class: the parse at a dash site is conditioned on the dash, so seam types come out wrong.** Must-finds: Alma 32:26, Alma 42:1, Enos 1:23, 2 Ne 29:1, Jacob 3:5. Jacob 6:1 dropped: its break is right under the wiki's reading (1082a79), and its parse checks out ('that the things … would come to pass'). Jacob 3:5 stays for an independent error: in 'that they should have, save it were one wife' the parse makes 'save' a VERB and 'have' its AUX, when 'save it were' is 'except' and 'have' is the clause's verb.
- **SEAM_DASH_SPLIT** holds 9 verses (5 released as wiki-ruled reviewed cases, 1082a79) (`seam_sim.DASH_HELD`, each cited), released class by class. **Stan's review sheet for the other 41** is in his private folder (`~/Dropbox/bom-reader-private/reviews/dash-split-review-2026-12-03.md`; it carries Skousen's lines, so it stays out of git). The flag stays off until he has seen it.

## From the w65 basis list and SEAM_QUOTE v3 (atu-method, 2026-12-03)

- **`W57D_PURPOSE_CEIL` must default to its calibrated value before `SEAM_W57D` is turned on.**
  - Today it falls back to `W57D_CEIL` = 25 (seam_sim l.~2053). The calibrated value is 17 (`2-evidence/m119-purpose-ceiling-2026-12-03.md`).
  - It is inert while `SEAM_W57D=0`.
  - When W57D next turns on, either set the default to the calibrated value, or make the flag refuse to run without it.
- **1 Ne 21:25 "But thus saith / the Lord, even the captives …": the verb is cut from its postposed subject.** This is a detector gap under m105 (existing ruling, not w75).
  - The cut is a **generator break that seam_sim keeps without testing**. The engine alone lays it out this way; the shipped override has "But thus saith the Lord,".
  - Probe (`barprobe`, scratch): tested, the break would be refused, but by the **speech-frame bar** (frame cut from quote), not by a subject bar. The parse hangs "the Lord" as `nsubj:pass` of *taken*, so no subject relation links it to *saith*.
  - Two fixes are needed:
    - m105's bar must cover inverted order (verb before its subject);
    - this a61 parse class must be fixed: the postposed subject of a frame verb is attached to the quote.
  - Both need the two-lens audit before they ship.
- **SEAM_QUOTE should ship with or after SEAM_DASH_SPLIT.** Alone it drops Alma 20:5's "Go / and deliver" break: the lift falls inside the glued "me--Go", which A1 drops silently. With both on, the verse reads "unto me-- / Go and deliver thy brethren,".
- **`SEAM_M40_FINITE`** (0ed6507, default off) changes 0 verses (its one site, Alma 12:17, is overridden). It goes to the two-lens audit with the next batch.
- **Held for the wiki's w75 grades (unaudited; build nothing):**
  - the stale-comment and inventory fixes listed at the end of `2-evidence/w65-basis-2026-12-03/00-basis-list.md`;
  - every a13 drop;
  - the no-seam work order (atu-nlp-wiki ed0feff: 28 licensed seams never offered, 3 off-by-one generator breaks, 3 placement questions; then test every generator break);
  - *insomuch* out of a21's join set, behind a flag, after SEAM_QUOTE v3. This one is not w75: it conflicts with F l.127.
- **m105 gap at an S-c disjunct seam (exposed by SEAM_INSOMUCH_SPLIT, 57c940a).** Alma 30:53 "insomuch that I / verily believed": the bare-pronoun bar does not stop a break before seam_probe's *verily* disjunct. It is a detector fix under m105 and needs the two-lens audit.
- **The a73 frame test matches only "it came to pass".** It does not catch "it shall come to pass" (seen at 2 Ne 9:15, "And it shall come to pass / that when …"). The fix: test the frame by lemma, not by surface words. Under m105 / a73 as ruled.
- **Text integrity: fixed and gated (c137a00).** The generator's line-final-CCONJ travel duplicated a leading coordinator ("But, But,", "And, And,").
  - It was live in Alma 54:10 and Hel 1:24. Without its override, it also garbles Jacob 3:3.
  - The fix is in `bofm_generate.py`.
  - `5-machinery/validators/colometry/validate_text_integrity.py` checks every verse's words against the source (calibrated on an injected duplicate): v5-published 0, v4-assembled 0.
  - **Still owed:**
    - ~~wire the check into the pre-commit gate set~~ done: it runs in `run_all.py --baseline-check` (baseline 0, so any differing verse blocks; its calibration runs every time);
    - rerun the engine-alone classification now that Jacob 3:3 comes out clean, and give the wiki its m105-yields-to-an-inserted-clause test there.
- **SEAM_QUOTE recall misses (parse classes, later):** Mormon 8:31, 2 Ne 12:3, 2 Ne 32:3 ("feast" tagged NOUN), Alma 8:29 (a conj root). From the v3 atomicity lens (atu-method, 2026-12-03).
- **SEAM_INSOMUCH_SPLIT held case:** 1 Ne 16:39 (silent) would lose "food, / that we did not perish" (over-merge lens). It is held inside the flag (`INSOMUCH_HELD`, silent band); release it at the THRESHOLD refit (w75 step 4). With the hold, the silent band is 6 verses, +6, no removals.
- **Mormon 7:1 "if it so be / that God may give":** the input and v5 cut *be* from its clausal subject (l.61). Skousen keeps the clause on one line. It needs a generator or seam_sim fix, not SEAM_PURPOSE_EXEMPT.
- **THRESHOLD refit named cases** (w75 step 4): 1 Ne 16:39 (silent; INSOMUCH_HELD) and 2 Ne 25:3 ("my people, / unto all those" scores 4 against 5 under SEAM_PURPOSE_EXEMPT).
- **a61 parse class:** Hel 12:2 "of every kind and art": *art* (craft) is tagged AUX, so the "sparing their lives" seam is vetoed.
- **Stan-flagged class fixes (2026-12-03), behind flags, to audit:**
  - 1 Ne 1:1: the coordinator-and-aside bar treats a fronted concessive ("and having seen many afflictions …, / nevertheless, having been highly favored") as an aside;
  - 1 Ne 1:6: "and he saw / and heard much", a shared object after two verbs, read by the parse as the second verb's alone.
- **Defects in the published edition, by class** (`5-machinery/scripts/v5_defect_scan.py`, calibrated; atu-method's audits, 2026-12-03). Each needs a class fix behind a flag:
  - **NUM:** a number cut inside itself. 3 verses: Ether 9:24 "an hundred / and two years old", Ether 15:23, Mormon 6:11 "twenty / and four of us".
  - **PAIR:** a pair of bare nouns cut. 15 verses, e.g. Jacob 2:5 "Creator of heaven / and earth", Alma 3:20 "the Lamanites / and the Amlicites". Some hits sit inside longer lists (1 Ne 18:6), so review per verse.
  - **A73:** the future frame "it shall come to pass" alone on a line. 13 verses; the a73 test matches only "came".
  - **ZREL:** a noun cut from a relative with no relative word (Ether 1:33 "at the time / the Lord confounded"). Not scannable: the parse reads it as parataxis, so it is an a61 parse class.
- **Standing-report class: a fronted predicate cut from its inverted copula** (atu-method 2026-12-04, from 1 Ne 2:1 "Blessed / art thou Lehi"; l.60). 14 live lines by a word scan, 8 of them inherited from the generator's input. SEAM_INV_COP fixes the true inversions (7 verses, input joins included); the "so great / were" kind is G6 (e)'s. Goes into the standing report as a detector.
- **Why we miss what Stan sees (Stan 2026-12-03, on 1 Ne 1:6: "what is preventing you from seeing that … make sure the other projects are also auditing why you are missing what you do").**
  - The cause, for 1 Ne 1:6 (corrected by atu-nlp-wiki w83, f7af5a4; checked against the parse): the parse sets "he did quake" (token 46) beside *saw* (29) as a conjunct of the root *came*. These are coordinated clauses, each with its own subject, not a third member of *saw* / *heard*, as first written here. Seam typing called every conjunct a list seam (only the pair rule checked for an own subject), and m84 (phrases only) and w48's hold ([ours], calibrated on a phrase series) held a series of clauses; D4's +1 pointed toward the break. The fix is SEAM_CONJ_CLAUSE, extended per w83 to every coordination-reading rule.
  - The deeper cause: the audits read only lines a change touches, so a wrong line the default already produces is seen by Stan alone.
  - Asked of atu-method: a miss audit over every line Stan has flagged, a calibrated standing-output detector (two subject-bearing clauses on one line with an unused seam, and the other miss classes it finds), and lens passes that sample unchanged lines.
  - Asked of atu-wiki: whether any list weight can ground a clause-level member, and a reading-side "two ATUs on one line" test.
- **Bar misfires found by the S-a default's calibration (2026-12-03):**
  - w50's save / except bar holds Alma 43:2 "no more … / except that they preached" [undecided], though the clause is finite (w50 was narrowed to phrases, 58368cb).
  - The speech-frame bar reads Hel 14:26's reason clause "; for he said unto me" as what "spoken" says (it is an advcl, not a complement).
  - A bar that reads the first side's words depends on where the line starts: Jacob 4:13's comparison bar fires inside the full line and not inside the sub-line the layout splits.
- **Inventory (w79 (3), list, don't fix):** the published Jacob 6:9 "with shame / and awful guilt" cuts a bare first object from its partner under one preposition.
- **A class with no rule yet: an *as*-clause postmodifying a noun** (Jacob 4:13 "of things / as they really will be"). No degree head governs its *as*, so it is not the comparison bar's (atu-method on 3f07e51). It needs its own class.
- **a61 parse case: Alma 26:24** "as stiffnecked a people / as they are": *stiffnecked* is tagged VERB, so the comparison bar's degree test (the next word's class) misses this real correlative. Do not widen the test to verbs.
- **a73 frame under positive signs, parked (atu-method's review of 197edd3, (c)):** how many "it came to pass" frames would two positive signs split if the frame were a join-default rather than never split? A separate measurement, not part of SEAM_SA_DEFAULT.
- **Optional measurements, parked (w80; not to build now):**
  - (a) Quirk §13.98 p.978's closed class of pseudo-coordination first verbs (go / come / try / sit / stand / stop / run / lie and …) as a sign of one unit (Jacob 5:49 "go to / and hew");
  - (b) a repeated determiner or preposition as a sign against unity ("with thunder / and with earthquake").
- **a61 parse case: Mormon 3:14.** "when they had sworn … / that they would go up" - the parse makes *go* the root, so the break cuts *sworn* from its content clause (l.61). Found by the SEAM_REL_END lenses (atu-method, 2026-12-03); not a REL_END repair.
- **Silent Mosiah 2:20 under SEAM_REL_END is held:** its join "who has created you, and has kept and preserved you," comes from *kept* parsed as conj of *has* (against w48's series). An a61 parse case.
- **a61 parse class: a word misread as an appositive to a subject** (Moroni 5:1 "manner / Behold"; Alma 41:15 "word / restoration"). The a63 weight was firing on them. From the w75 group F probe (atu-method, 2026-12-03).
- **a61 parse class: an inverted subject read as an object** ("then cometh speedy destruction": 2 Ne 26:11, Mosiah 29:27, 3 Ne 20:27). From the FRONT_NOT_ASIDE lenses.
- **Engine gap: a licensed, guarded S-a break is taken on size, not by default** (framework l.80 says by default). Mosiah 12:8 "except they repent, / I will utterly destroy"; Alma 43:2 before "except that"; Hel 14:26 before "for he said". From the FRAME_FUTURE and PAIR lenses.
- **Ether 15:23** ends a line on *save* ("by the sword save / it were …"), against the step 2(a) bar.
- **To v3/v4 (m41), not a rule:** Alma 43:3 "between the Nephites / and the Lamanites" and Alma 3:20 "by the Lamanites / and the Amlicites". Only the meaning of *between* / *by* ties the pair, and a word list would be a registry (l.279).
- **Ship condition (w77, atu-method): SEAM_W57D cannot ship until R7 (or C5) passes w74 (b)'s 0.90 per opener, or Stan's Mosiah 18:32 splits.** Proposing it before then is a Stan decision; it goes to atu-method first. The run lists 18:32 and Alma 22:4 as ANCHOR AT RISK.

## UD maturation - a standing program (Stan 2026-12-04: "the more mature the UD, the better a tool it becomes"; atu-method ledger 1f0e039)

Correct the trees to standard UD, one class at a time, ranked by the published breaks each class affects. Per class: a
sweep with an in-script must-find / must-not; route by mode (one rule decides -> a deterministic repair at load; judgment
per case -> two line-blind lever-2 readers into v0-cache, validate.py gate); precision on a held-out sample before the
engine relies on it; then the line rule over the corrected trees (theory to the wiki); the diff to atu-method. A tag layer
(MISC) only where a ruled line rule needs a pairing the tree cannot give - the likely first: the comparative correlative.
A better tree makes the rules see more; it does not make the lines right by itself.

1. **Correlatives (CORRELATIVE_FAMILY_MISPARSE)** - lever 2: protasis = advcl of the apodosis verb, multiword
   subordinator mark + fixed, correlate advmod; two readers per case. Recall today: inasmuch as 0/31, as much as 1/8,
   according as 2/20 (`2-evidence/correlative-inventory-2026-12-04.md`). Candidate list owed.
2. **Where-relatives (WHERE_RELATIVE_MISPARSE)** - a deterministic repair like WO_CLAUSE: a where-relative right after a
   common noun is acl:relcl on it. Must-find 1 Ne 5:8, 1 Ne 17:3, 3 Ne 27:3, Alma 61:21; must-not 2 Ne 31:6 (after a
   vocative), 3 Ne 12:13 (interrogative). Then w47's cues; open cases to the a70 readers (`2-evidence/where-relative-sweep-2026-12-04.md`).
3. **That-appositive misattached (w96's eight + one)** - a61 round: the reviewed-nonrestrictive that-clause hangs as ccomp
   of a verb (3 Ne 12:19, Alma 56:6, Ether 2:9, Hel 14:18, Jacob 2:21, Jacob 4:4, Mormon 3:20, Mosiah 5:8 - Alma 56:6 and
   Mosiah 5:8, past the outer bound, first) -> acl on its head noun where both readers agree; and 3 Ne 21:6, where the
   parse puts "for this cause" INSIDE the clause it heads ("cause" obl of "repent", "the Gentiles" dislocated), so no seam
   falls at "that the Gentiles". w96 then reaches them on its own (`2-evidence/w96-reach-2026-12-04.md`).
4. **"for" read as ADP** - 3 Ne 12:37 (pinned until it lands), 2 Ne 9:33 (a61 queue above).
5. **Conj-hung participles** - handled engine-side (SEAM_CONJ_PART, increment 19).
6. **PP on a noun that belongs to the verb** - Alma 57:6: "from the land of Zarahemla, and from the land round about" and
   "besides sixty of the sons …" are obl of "received" (now inside the object noun phrase), so the 40-word line has no seam.
7. **Unlicensed input breaks (UNLICENSED_INPUT_BREAK)** - triage of the 442 (`2-evidence/unlicensed-break-sweep-2026-12-04.md`)
   into speech / quote frames, "even unto X" (S-h), parse faults hiding a clause seam, the correlative family, residue.
8. **A to-infinitive after the verb's object, read as advcl (one lever-2 batch; atu-method c6f16c0, gates sec. 103,
   2026-12-16)** - the purpose-to hand-check found three misattachments among the 65 sites in this position (about 95% of
   the parse's advcl readings here hold): Alma 31:10 "continue" advcl -> acl on "performances"; 2 Ne 5:21 "come" advcl ->
   xcomp of "cause"; Mosiah 1:4 "taught" advcl -> xcomp of "remembered". Two line-blind readers per case into v0-cache.
   All three are rows of `5-machinery/scripts/purpose-to-review.txt` until the repairs land; the calibration then
   refuses each stale row, and deleting it is the exit.
   Added the same day (atu-method, from the m204 class 1 / 10 build): Mosiah 16:10, an attachment judgment (judged ->
   "brought" vs "stand"); Jacob 5:46 ("laid" -> "hoped" vs "preserve"; the perfect "to have laid up" reads as a
   complement of "hoped"); Hel 7:13, PARSE_QUOTE_SENTENCE_SPLIT ("why have ye gathered yourselves together? / That I
   may tell you" parsed as one sentence, so the w285 input pass would join a question to its answer). All three are
   held meanwhile. Also Alma 46:27 (atu-method, same build): "perish" (token 17) hangs on "seed"; its right head is
   "remnant" (token 8) - a correctness repair in the same batch. And Alma 42:16 (atu-method, W130 gate): "should be" is
   either the comparative's verb with a gap ("as the life of the soul should be [eternal]") or the auxiliary of "should be
   affixed"; the attachment decides whether "affixed ..." opens a seam. The verse stays held (W130 hold) until it is settled.
   And 3 Ne 28:35 (atu-method, NAMED_IN_PP gate): "that thereby salvation might come" hangs on "trampled" (inside the
   relative) in v0-cache, but it reads equally with "get rid of"; FW-UNSURE keeps the published lines (static hold) until two
   line-blind readers settle the advcl head of "come".
   And Alma 42:2 (atu-method gates sec. 109, from the wiki's per-verse class 10 readings, atu-nlp-wiki 847497a): "to keep"
   hangs on "placed" or on "turned" ("he placed at the east end of the garden of Eden, cherubim, and a flaming sword which turned every way, to keep the
   tree of life"); an
   attachment question, not a relative one. The verse stays held until two line-blind readers settle the head.
   And three attachment doubts from the m204 round-2 lens (atu-method gates sec. 110, 44850f2), each held at its published
   lines meanwhile: 1 Ne 18:6, "according to that which the Lord had commanded" on "provisions" or on the verb; 2 Ne
   31:18, "unto the fulfilling" on "witnesses" or on "received"; 3 Ne 9:7, "to hide", on which verb.
9. **Known limit, SEAM_W285_FINITE (atu-method 2026-12-16: leave it, log it)** - `_opens_purpose` skips a leading "and" but
   not "and also", so at an "and also that ... may" pair member FW-KEEP-CEIL's 17 never releases the join. Today's sites
   (Alma 43:8, Hel 14:11) sit past the outer bound anyway, so no line changes.
10. **Restore the feats column in v0-cache (atu-method 2026-12-16; PARSE_CACHE_DROPS_FEATURES)** - cache records are
   [id, head, deprel, upos, lemma, form, start, end], with no Person / Number / PronType / Mood. SEAM_DIRECT_SPEECH falls back
   on the closed _FIRST / _SECOND sets meanwhile, and its "Mood=Imp" test can never fire. A structural lever-2 item, not an
   arc fix: size it the next time the lever-2 queue is touched.

## From atu-method's 2026-12-04 lens verdicts (queue order is atu-method's)

- **Next batch: SEAM_M119 (R1-R5 + holds) with SEAM_LEMMA_FIX**, then the interaction check, both bands, and the diff to atu-method for its own read. The LEMMA_FIX narrowing is a class question, not yet built to ship. SEAM_MOTION_DIR (a motion verb's required phrase is directional only) is off by default: on its own it moves 10 verses, Skousen 5 toward / 7 away. It goes to atu-method / the wiki with "fled before X" and "dwelt in captivity".
- **SEAM_HEAVY_PAIR (m127): cleared after the Mosiah 15:22 guard (2f1437a).** It ships with or after the M119 batch. Log a74 as superseded in the Decision-Log at the same time.
- **SEAM_DO_AS rebuild** per the audited wiki rule (see the m-queue in atu-method's message).
- **SEAM_TITLE_NAME, not cleared:** bar the far edge too. Reuse seam_probe.py's restrictive-by-form branch (the W79 appos part), calibrate the far edge, reset CURRENT_VERSE in the probe, and list 1 Ne 17:6 and Hel 3:37 as out of class.
- **SEAM_INV_COP, not cleared:** `inv_cop_join` should join only when the fronted predicate is the whole previous line; otherwise move the predicate down. Fix its 1 Ne 2:1 calibration so it asserts that the frame break is taken.
- **The speech-frame bar misfires (a class):**
  - 1 Ne 2:1 "said unto him: / Blessed art thou" (direct discourse, l.61 carve-out);
  - 1 Ne 9:1 "speak, / as he dwelt" (a time clause).
- **Inherited m105 cuts:** the subject|verb breaks the generator made and the engine never removes. Examples: Mosiah 10:9 "…bear arms, / should gather", Alma 11:1 "…to be judges, / should receive". Measure them, then build an input pass that moves the member down rather than pulling lines up.
- **A speech verb cut from its postposed subject** ("Thus saith / the Lord"): Alma 45:16, a 12:2 site in another book, and Alma 45:19 (l.60 / l.61). Also check 45:16's frame/quote fusion.
- **Engine gaps:**
  - (a) S-d after a fronted frame inside "it came to pass that …" is never generated: seam_probe.py compares against the root *came*. Ether 13:18 and Alma 47:13 are cases. High priority after M119.
  - (b) The coordinator-aside bar (l.59) fires on fronted frames and participle clauses: 1 Ne 19:13, Alma 9:22, Mormon 1:3.
  - (c) There is no seam at a fronted because-clause's far edge: Alma 32:13.
- **a61 parse cases:**
  - Alma 17:29 "this his heart" read as an object;
  - Mormon 6:15, whose "and" is hung on "fallen", so no seam opens before "a few who had deserted";
  - Mosiah 15:22, two nsubj on "come".
  - **CONJ_CLAUSE anchors, pending a61** (atu-method 2026-12-04: parse faults go to a61, not the engine; they stay CONJ_CLAUSE must-pass anchors marked "pending a61", and the lens batch does not count them as CONJ_CLAUSE failures). Token ids are the live parse's, a61 applied:
    - Mosiah 2:9 "and your minds / that the mysteries of God may be unfolded": *unfolded* (82) is acl:relcl on *minds* (74); it is a purpose clause, advcl on 74 (the gapped conjunct's remnant), with *that* (75) its mark. The same fault one conjunct earlier: *understand* (70) acl:relcl on *hearts* (66) with *that* (67) tagged PRON obj - should be advcl on 66, 67 SCONJ mark.
    - Alma 19:33 "and also did all the servants of Lamoni": *servants* (21) is obj of the pro-verb *did* (18); it is its inverted subject - nsubj on 18.
    - Mosiah 25:21 "and every priest preaching the word": *priest* (26) is conj on *priests* (19), a third member of "their priests and their teachers"; it is the second absolute - conj on *church* (16), beside "every church having".
- **Standing report, from Mormon 3:16 (atu-method, DO_AS read):** "the things which I saw / and heard" (a short pair split inside a relative; V2 / PAIR_SCORE territory); "and I did stand / as an idle witness" (*stand* + a predicative *as*-phrase: check whether it is l.61's open complement; not DO_AS's class). Also the short-line list: Alma 44:11 "except ye depart" (a 3-word clause line, PREP_LIST) for Stan's gold.
- **w48 measurement (evidence only; after increment 7, bar_gate and the input pass; atu-method 2026-12-04; wiki w84):** variants (L) like-category series membership (conjuncts of one head sharing its category; "already broken" counts only breaks between those members), (E) even layout (a 3+ series all broken or none), (L+E), and the N = 2 / 3 / 4 member floors; both bands, Skousen toward / away, lines of 3 words or fewer, and the same-series consistency check (1 Ne 2:4, 2:11, 3:22, 3:24). Calibration: must join 1 Ne 2:10's triad "firm and steadfast, and immovable in keeping the commandments of the Lord!" (Stan 2026-12-04, keeping "valley, /"); must keep Mosiah 18:9 "…ye may be in, / even until death," and Mosiah 18:2's anchors. 1 Ne 2:10 is on w84's anchor list; no pin.
- **w85 design note (after W84 and PART_CONJ + G4):** keep a "Stan-instinct" anchor list apart from the must-hold anchors (m92). First entry: 1 Ne 3:6 "and thou shalt be favored of the Lord, / because thou hast not murmured." (Stan 2026-12-04: "feels like it should be one line"; not a ruling). Report what the fitted reason-clause curve does to it at its 12-word joined length on both halves, and the m119 because / for construction x length band (Skousen rate vs engine rate). Fact for the note (atu-method): Stan's own gold pilot split all 8 finite trailing reason / purpose clauses at 12-21 words joined; Ford-1993 p.90: because-clauses after ending intonation 53%. A reason-clause floor, if Stan rules one, goes to atu-method as an m-entry first.
- **HELD_BY_MISFIRE (atu-method 2026-12-04, from the G7 rebuild):** lines held only by the complement bar misreading the a73 frame's "pass" as governor; nothing correct holds them, and narrow G7 + 5(a) leaves them as they are. Each needs its own bar: Mosiah 26:25 "then / shall they" - **held by G7's guard** since fafe9b1 (an adverbial ending in a bare adverb hung from the right gives no edge: `seam_probe.right_bare_adverb`; atu-method's read, 2026-12-04); Hel 13:2 "there was one / Samuel" (restrictive apposition by form - the TITLE_NAME family); Ether 15:29 "/ save it were Coriantumr and Shiz" and Alma 59:1 "/ after Moroni had received" (is a break licensed there at all?); Mosiah 4:1 and 1 Ne 18:25 (knock-ons).

## Engine classes the C2 + a61 parse fold exposed (atu-method two lenses, 2026-12-04; increment 29)

A corrected tree shows rules the engine applies wrongly. Each needs a calibrated fix with must-finds from these verses (held at publish until then), before the next switch work. Parse-first routing (atu-method 2026-12-04): a parse-caused class goes to the parse, not to a new switch.

- [ ] (a) m107 does not fire on a verb pair under a shared auxiliary - two verbs each with an object or oblique still split (FW-WT-PAIR). Must-finds: 1 Ne 13:34 "visited them in judgment, / and smitten them by the hand of the Gentiles", Mosiah 12:11 "by the beasts / and trodden under foot".
- [ ] (b) FW-SEAM-SA's coordinated participle clause with its own dependent takes the S-a seam whatever its conj label - missed. Must-find: Alma 2:23 "being greatly astonished, / and struck with much fear".
- [ ] (c) The w98 frame join after "And it came to pass" is lost once the frame's coordination is parsed right. Must-finds: Mosiah 6:3 (before "he dismissed the multitude"), Alma 57:28.
- [ ] (d) A coordinated-object parse strands a remnant on its own line ("and also the seed of thy brethren."; FW-TEST-FWD, m37 (b), anchor 1 Ne 4:21). Must-finds: 1 Ne 12:1 (pinned meanwhile: "seed" head 18 in the a61 overlay), Alma 57:28 "and also the dead of the Lamanites, who were many,".
- [ ] (e) S-h opens before "in the stead of" below the bound with no motivation - if it is a complex preposition the phrase is bare and FW-SEAM-SH does not open (cf. "according to"). Must-find: Alma 50:39 "judgment-seat, / in the stead of his father".
- [ ] Alma 56:7 - FW-KEEP-JD review case, published lines kept.
- [ ] w93 build gap (atu-method 2026-12-13): with every switch off the engine cuts Mosiah 18:10 "as a witness before him / that ye have entered into a covenant with him" in both bands (base 241c830). A that-clause on an abstract noun is w93's class (fw l.137): while in doubt the words stay together and the seam goes to review (FW-UNSURE, w244). The engine takes the cut on its own. The site is pinned, so v5 keeps the line. It is not a W130 result; the wiki is confirming that *witness* is in l.137's abstract-noun class.
- [ ] The loader's load-time repairs (parse_repair) undo five C2 fixes on the folded tree (2 Ne 16:9, 2 Ne 27:25, 3 Ne 27:20 x2, Mormon 3:2) and re-hang 1 Ne 12:1 "seed"; they stay in the a61 overlay until the repair and the readers' tree are reconciled.
- [ ] The validators still read llm-direct, not the live parse (a26 repoint owed): validate_rule_19_ud, validate_rule_29_ud, validate_m4_bofm_1_subject_orphan, run_all, and parsing/ derived_feats, line_mapping, aggregate_overlay, build_all_skeletons. The repoint changes what the gate counts, so it needs violation_diff's set-diff first. (The other half of this line is closed: data/parses/v0-cache-conllu matches the live parse. regen_conllu_export on 2026-12-13 found 0 of 302,628 tokens changed, last regenerated with c0f3222.)

## Waiting on w112 (atu-nlp-wiki, Stan's; 1 Ne 5:14, 2026-12-05)

- [ ] **Nothing is built until Stan rules w112** (a from-phrase after a verb's object: (a) split by verb, (b) no bar, (c) status quo, or a join). SEAM_FROM_OBJ (d4e16f5) stays off. atu-method refused a tail-join weight: D7 is semantic, FW-CALIB gates the tail-join behind audits, and FW-ACT lets no weight join at a clause seam.
- [ ] **On any ruling, the reach report goes to atu-method before anything ships.** For 1 Ne 5:14 it must show the verse's WHOLE layout under both joins that bear on it, the from-phrase join (15 words) and the a21 purpose join, not each join alone (atu-method 2026-12-05).
- Logged, not acted on: boundary_matrix grades 1 Ne 5:14's "that he might preserve" site 5a, join (D3=1), where v5 breaks. The joined line would be 36 words, against m122's 17, and the matrix is not the engine's decider. Stan's "Optimally, the matrix is doing that right" is agreement, not a ruling.

## The 21 gold-pilot places where Stan and NTN agree against v5 (w113 weights; atu-method's triage 2026-12-05)

Read-only triage. The verse list and Skousen's sides stay local, never committed. The full table is in Stan's private folder (`~/Dropbox/bom-reader-private/reviews/pilot-vs-edition-2026-12-05.md`), and its script and probes are in that folder's `05-scripts/` (`pilot_vs_edition.py`, which reads the wiki's local pilot files by path). Counts and classes only:
- **Canon bars what all three witnesses do (to the wiki; build nothing): 5.**
  - 3 under FW-PERFORMATIVE ([ours], [^11]): a first-person frame before a direct question, and before a leave-taking formula. Traced: direct_quote returns at rule (7).
  - 1 under FW-BAR-COMP's speech frame + content clause.
  - 1 under FW-ADDRESS / m65 (a lone address line).
- **v3/v4 review, m41 keeps the joins: 3** describing-or-defining relatives that the w47 cues leave open. All three witnesses break; the input already joins. Put them on the W93 review lister's queue when it exists.
- **Parse classes, not engine rules: 3.**
  - A catenative "continue … to pray" read as purpose advcl. With xcomp, the l.2107 bar holds (probe). This is m112's C5 (LEVER2_C5_NOT_BUILT).
  - "likened / unto their being nourished": the gerund complement is read as advcl with "unto" as mark. "liken" also needs the wiki's grade for PREP_VERBS (FW l.55).
  - An extraposed noun-content clause read as ccomp of "came". Re-headed to acl>word, it scores "[undecided] … (v4)" (measured), so the repair changes no line. Whether a break may fall before it goes to the wiki.
- **Already on their own tracks: 6.** UNLICENSED_INPUT_BREAK 2, W98 1, SERIES_LAYOUT 1, PASSIVE_AGENT_CUT 1, plus one w54 frame join lost as the knock-on of the ccomp misread.
- **No rule yet (to the wiki as theory): 4.** w108 kin (an extraposed if-clause), phrasal for + NP purpose, S-h before "according to" at 18 words, and apposition on a pronoun. The second and third bear on w114.
- **a61 round items:** an address read as nsubj ("my beloved brethren"); "Farewell" tagged PROPN; an until-clause hung on the frame verb.

## Held-verse residuals: publish when the hold lifts (atu-method 2026-12-06)

- **Alma 46:21**: a lone "or, in other words," line in v5. The engine already joins it ("or, in other words, if they should transgress …"), but the verse is held (switch-gate, ud-fold, engine review). It publishes when its holds lift and the verse is gated. No override, no pin (not Stan's line), no gated-lines route (atu-method: one verse does not justify a §7.3-audited new route; revisit if such residuals pile up).
- **Mosiah 2:26** (HOLD_LIFT_QUEUE): joined live before "for"; under Stan's m121 it splits there. It is ud-fold held; when that hold lifts, re-gate it with `hold_lift.py`. Its sibling Mosiah 26:17 is pinned (m121) and its engine carve-out (M119_SITE_HELD) was dropped 2026-12-06.

## Read-ahead from atu-method gate notes (2026-12-07)

- **3 Ne 9:13 "and repent of your sins, and be converted,"** (pre-existing break; flagged by the over-merge lens at gates sec. 42, not part of SEAM_THAN_END_FIX): possibly an m37 (c) shared-auxiliary series (*will ye not now return … and repent … and be converted*). Nothing to do until atu-method queues it.
- **3 Ne 7:18** stays switch-gate held for W156_BREAK_BELOW_BOUND: its read-aloud cut "…Lord Jesus Christ / that angels did minister" is W156's own length release, not COMPARATIVE_THAN_END (than-end-side builder probe, 33eff30).
- **SPEECHFRAME_COORD_CONTENT** (atu-method 2026-12-07; no ruling needed, detection owed): a coordinate clause that is a speech or cognition verb's content stays with it; an independent one is a clause seam. SEAM_BAR_BOUNDARY (be248a7) withholds the release at coordinate clauses conservatively until the tree can tell them apart. Must-finds for the later build: 3 Ne 17:17, Moroni 9:19 ('tongue cannot tell, / neither can it be written'). Must-nots: 3 Ne 20:24, Alma 32:22. Published lines kept meanwhile (m41).
- **A lone sentence-final 'Amen.'** (1 Ne 14:30 'And thus it is. / Amen.', Moroni 4:3): FW-RBAR-LONE against §2.1 / m37 (e); filed at atu-nlp-wiki as w174 ('A closing Amen.: its own line, or on the sentence before it?'), open with Stan, both verses added. Published lines kept (m41); no build until Stan rules w174. Index row bofm-1-103 (corrected 76f0317): Stan's ruling covers Amen only as a short answer after a speech attribution ('got it', transcript 5e934fd5 23:44:31); no BoFM Amen is an answer, so it does not reach these.
- **Moroni 8:22 under the parse fold** (atu-method 2026-12-07, Lane B, owed): with ud-fold lifted the engine splits the two-member disjoined subject 'wherefore, he that is not condemned, / or he that is under no condemnation, cannot repent;' before its verb - FW-RBAR-SUBJ bars it (none of m93/m96's weight sites applies), so it is an engine misfire under the fold. Owed: probe which rule takes that seam (score() at the seam, fold on); name why the subject bar misses it (e.g. the folded parse no longer reads 'he ... or he' as nsubj of 'repent'); file under SUBJECT_BAR_ASIDE_MISS / INNER_SEAM_SUBJECT_BAR if it fits, else a new class. Its gated SEAM_BAR_BOUNDARY break ('cannot repent; / and unto such baptism', gates sec. 44) ships once the fold no longer splits the subject, with no new gate if the whole verse equals the packet candidate.
- ~~**Input-guard calibration stops at Mosiah 4:30**~~ CLOSED 60f9536: four fixtures re-derived (Mosiah 26:35, Mormon 9:25, Mosiah 9:9, 2 Ne 3:15 - FRAME_JOIN had moved Mosiah 26:32 / 4:30; BAR_NAMING_SCOPE had blinded Jacob 1:11 / 1 Ne 4:35); all 44 guard fixtures pass and the calibration runs to its end. Open, sent to atu-method: frame_join_site reads a frame's extent from its span, not its subtree (a stray period inside a frame stops a ruled join; 3 Ne 11:33 escapes that way).
- **Queued after W115A (atu-method 2026-12-07):**
  - **FJ_SPAN_EXTENT** (atu-method 1009bfd): frame_join_site reads a frame's extent from its span (first to last token), so a period the parser hangs inside a frame stops a ruled join (FW-PUNCT). Read the extent from the frame's subtree, punctuation excluded. Must-find 3 Ne 11:33, 3 Ne 23:5; must-not a frame whose own subtree ends before the main clause. Re-derive 3 Ne 11:33's guard fixture in the same build. Adds joins: reach, then the two-lens gate on every changed verse.
  - **SPEECHFRAME_PURPOSE_EXEMPT** (atu-method 7b5679b): apply the advcl branch's purpose exemption at the speech-frame line trigger. Must-find Hel 9:16 'might declare it unto us, / that he might convert us' licensed; must-not a content that-clause after a frame stays barred (Mosiah 4:30 'this much I can tell you, / that'). Reach, then gate. Not part of SEAM_SLOT_FILLED.
- **SEAM_SLOT_FILLED follow-ups** (atu-method gates sec. 45, b27ba9d; Lane B, after the release): (1) the slot test must not free a seam whose clause is the verb's CONTENT or PURPOSE - must-nots 1 Ne 7:15, Jacob 2:12, 3 Ne 18:33; probe why 'a that-clause after the verb reopens the slot' did not fire there. (2) The re-lay fragments are engine misfires, each under its existing class: Mosiah 2:9 (two verbs sharing the fronted 'which', cut), Alma 7:20 (from ... to range cut), Alma 40:5 ('or a second time,' alone), Alma 56:44 (vocative moved off 'what say ye'; FW-ADDRESS), 1 Ne 15:11 (43-syllable line with open seams), 2 Ne 29:11 ('the words / which I speak'), 3 Ne 28:18. Split verdicts held: Mosiah 13:10, Alma 7:8 (cataphoric 'this much ... (that)'), Moroni 2:1.
- **Alma 13:14 outer split** (atu-method 2026-12-07, Lane B, note only): held at v5 under the engine's review list (not m140 - v5 has no barred break). The candidate takes the open seam before the second describing relative ('who also took upon him ...') but leaves line 1 at ~37 syllables with an open seam of the same kind before 'who was also a high priest after this same order ...' (FW-SIZE-OUTER: 'a line with an open seam still splits at it'). Owed: why the outer split takes one describing-relative seam on Melchizedek but not the other - probe score() at both.
- **Validator false positives - rule_17 (not a release matter; atu-method 2026-12-07, after e77577f):** the S-b fix (FW-BAR-COMP) covers COGNITION verbs only. Same shape, non-cognition verb, still flagged: Mormon 9:7 'say' (complement_integrity); 1 Ne 10:9 'said', Alma 21:3 'cause', Alma 50:1 'caused' (rule_17_ud - in the two causatives the first member is a 'that ... should' clause, which needs its own reading). Probable false positives left: Alma 19:17 'known' (words stand between the verb and its clause), Alma 7:8 'know' in rule_17_ud (the that-clause attached to the wrong 'know'). The rule_12 compound-verb validator's remaining 12 include similar false positives (e.g. 'Shake off the chains ... / and come forth', 'Ammon did as he was commanded, / and went in').
- **SEAM_W115A follow-ups** (atu-method gates sec. 46, 9f55753): Mosiah 26:29 precedence vs the 3-word floor ('Go;' cannot stand alone, so 'Go; / and whosoever' is lost) - to atu-nlp-wiki as a canon question, published lines kept. Note only, owed: for Alma 24:13, Alma 26:36, 3 Ne 14:1 (and Alma 37:45, 3 Ne 13:25, already held), say why the switch-on build re-lays lines OUTSIDE W115A's new seam (a purpose clause split off; a fronted clause joined with 'wanderers in a strange land.' stranded; an AICTP-frame break dropped; joins past the bound; 'ye are they / whom I have chosen') - default-build drift from v5 that the off-build also shows, or a knock-on of the new break? Mosiah 4:24 '/ I mean all you' - no longer W115A's; filed under SPEECHFRAME_PARATAXIS_REACH. Watch the SLOT_FILLED (b) x W121 calibration conflict at Hel 9:16 in the W121 build.
- **CLAUSE_SEAM_TYPED_AS_MEMBER - fronted object before the subject** (atu-method 843e808; Lane B, after the current queue): atu-method's 2026-12-04 F1 narrowing makes seam_probe.clause_conjunct (seam_probe.py:169) refuse a fronted OBJECT before the subject, so Mosiah 26:29 'and whosoever transgresseth against me, him shall ye judge' is typed S-b though it is a clause conjunct with its own subject 'ye' (FW-SEAM-SA). Fix: let a fronted object or a dislocated topic resumed in the clause stand before the subject. Must-find Mosiah 26:29 typed S-a; must-not Alma 11:39 (the narrowing's target, a second nsubj) still no clause opening. Reach, then gate. Nothing on Mosiah 26:29 / 26:32 ships until w186 is ruled.
- **FJ_SPAN_EXTENT follow-ups** (atu-method gates sec. 48, 54deaa7; each needs a calibration in the script; a follow-up branch after the 14 ship): (1) the frame join stands aside where a quotation with its own speaker sits inside the frame (m33 / FW-ADDRESS) - must-find Hel 12:14 keeps its quotation line, must-not 3 Ne 11:33 still joins (held: Hel 10:9, 12:14, 12:16, 12:20, 12:21); (2) a non-clausal piece between frame and clause does not remove a w101 join - must-find 3 Ne 3:8 'if ye will do this, with an oath, ye shall not be destroyed' on one line; (3) the re-lay must not strand Mosiah 21:23's subject head ('And the king' alone, m105). Mormon 9:25 (topic resumed by a fronted 'unto him') filed with CLAUSE_SEAM_TYPED_AS_MEMBER (Mosiah 26:29).
- **FJ_RESUMPTIVE_OBJ** (atu-method 0657204; Lane B, after the FJ follow-ups): frame_join_site lets a resumptive OBL through (seam_sim ~l.6318, Mormon 9:25 'unto him') but stops a resumptive OBJ as 'an interrupting piece' (~l.6323, Mosiah 26:35 'them', 3 Ne 15:1 'him'). w137 (b) joins every free-choice frame (w136 confirms whosoever); a resumptive pronoun fronted in the main clause is that clause's own word; FW-KEEP-JD's interrupting piece is an interposed for-clause (2 Ne 9:16). Fix: a resumptive obj/iobj/obl coreferent with the frame's topic does not stop the walk. Must-find Mosiah 26:35, 3 Ne 15:1 sites found; must-not 2 Ne 9:16 still stopped. Before ship re-key FJ_SPAN_EXTENT's Mosiah 26:35 must-not and the guard row 3 Ne 15:1. Reach vs v5, then the two-lens gate; Mormon 9:25 back into that gate; Mosiah 26:29 stays w186-held.
- **Mosiah 21:23 re-lay** (atu-method gates sec. 49, 7545434; held DOUBT/ACCEPT): with SEAM_SUBJ_INTERPOSED the w101 join of the final conditional is right, but the candidate also drops v5's '... with his guard, / discovered' - an S-a seam at the participle clause's far edge that m87 takes by default; the switch does not bar it and no ratified join-default reaches it. Owed: a layout with the w101 join alone and the S-a break kept - find why the scoring drops that default break on the 20-word line, fix at its class.
- **W135_BELOW_BOUND - Mormon 8:14** (atu-method gates sec. 50, 356c02a): held (both REJECT). Its FJ_RESUMPTIVE_OBJ frame join is right, but the build (with that switch off too) splits 'that no one shall have them / to get gain' (14 syllables) - a same-subject purpose infinitive below the bound; w135 (a) gives it a keep weight and w135 (c) opens the seam only past the bound. Owed: confirm the split comes from W135's seam; add Mormon 8:14 to W135_BELOW_BOUND as a must-find that keeps v5's line.
- **Owed FJ/SA classes, in order** (atu-method gates sec. 51, 661f49e; from the SA_DEFAULT_KEEP census, 443acfe; each gets a reach against v5 and a gate on any published change):
  1. **FJ_WALK_SPAN** - frame_join_site's walk reads dependents on their own words, not punctuation-stretched spans. Must-find Mosiah 14:10 (';' hung on 'prolong' misses a w106 temporal join); must-nots 2 Ne 9:16, Alma 6:3.
  2. **FJ_KIND_WERE_IT_NOT** - frame_kind misses the inverted conditional 'were it not' at Jacob 2:22, Mosiah 29:19, Alma 60:4; first find why these miss while 2 Ne 1:24 and Mormon 4:4 ('were it not for ...') were read at sec. 48.
  3. **FJ_CLOSED_VETO_RELAY** - FRAME_JOIN's closed-only veto rejoins the frame and drops a later v5 break (Hel 5:22, 3 Ne 12:1, Alma 15:18, Ether 12:37); the veto's comparison layout should hold the frame seam.
  4. **SA_FAR_EDGE_SPAN** - the general own-words far edge (every clause), built only after 1-3, then re-measured; carries 2 Ne 15:3's w130 parataxis-tag edge, Moroni 5:1's heading line, and the Alma 32:26 guard row / 3 Ne 3:8 NONCLAUSAL liveness fixture moves.
- **Stan's 2026-12-07 rulings - built AHEAD of FJ classes 3-4** (w187 (a), w186 (a), w174 (a); atu-method 1010f17, FW-BAR-COMP / FW-PERFORMATIVE / FW-RBAR-LONE). Each starts in the next free build slot (cap 3), in this order; reach vs v5, then the two-lens gate, which checks the build applies the ruling and does not re-decide it:
  1. **W187_THIS_MUCH_SPLIT** - a forward-pointing 'this much / this' object before its verb fills the slot; the content (with or without 'that') is appositive, and the break before it is a default S-a seam. Split Mosiah 4:30, 13:10, Alma 7:8, 18:3, 40:21, 45:19; Hel 9:15 stays; 3 Ne 28:18 repairs 'But this much / I know' (m104) and opens the break before 'they did go forth'. The shipped SLOT_REOPEN reopen and the speech-frame bar stand aside for this class (Alma 7:8 is barred today); the Mosiah 4:30 must-nots are reversed by w187 and re-keyed. Update the overrides for Alma 45:19 (551651c), Hel 9:15, 3 Ne 28:18 (a73b5fe). Must-nots: Alma 7:9, 3 Ne 15:16, Mosiah 27:27, Alma 34:36.
  2. **W186_FLOOR_OVER_PRECEDENCE** - Mosiah 26:29 / 26:32 keep their published lines (holds become correct-by-ruling); Mosiah 27:16 becomes 'Now I say unto thee: Go; / and remember ...' (overrides.json l.441); engine: the precedence break does not fire where the floor bars the command's own line. Must-nots: 3 Ne 14:1, 1 Ne 14:9, a command of three or more words.
  3. **W174_AMEN_JOIN** - all 42 published closing Amens join the sentence before. First probe the cause (input sentence break, or a missing lone-word bar); prefer the existing FW-RBAR-LONE bar over a new join pass, and send any new mechanism's design to atu-method before coding (audit gate). 1 Ne 14:30's break sits in overrides.json.
  4. **SHORT_QUOTE_FRAME_JOIN** (Stan 2026-12-07 in this repo's session, on 1 Ne 11:19 vs 11:8, "We'll go with your recommendation" = (a); w-number and canon owed from atu-method/wiki) - after a third-person speech frame, a one- or two-word direct quote stays on its frame's line (FW-RBAR-FLOOR over m33's own line, as w186 (a) for a first-person frame); the S-a seam after it stays. Today the split is an input break from the clause atoms ('saying' advcl closes its own atom; 'said unto me: Look!' does not), kept by seam_sim though score() bars it ('a side under 3 words'). Join: 1 Ne 11:19, 11:30, 11:31, 11:32, 13:1, 14:18; read first (may open a longer quote): 1 Ne 21:9 x2, Jacob 5:23, Alma 5:33, Alma 20:4, Ether 12:26. Evidence: bom-reader-private/reviews/short-quote-after-frame-2026-12-07/.
  - **Status 2026-12-07:** W187 shipped bda5d35 (Alma 7:8, 30:49, 45:19, Mosiah 13:10, 3 Ne 28:18; Mosiah 4:30, Alma 18:3, 40:21 stay FW-SIZE-OUTER review-held - m140 items if they are to move). W186 built (w186-floor); atu-method: Alma 7:15 not reached (a bare conjunct counts as part of the command, FW-TEST-FWD), zero-reach merge once its must-not passes; Mosiah 27:16 ships via its override when its ud-fold hold lifts. W174 built (w174-amen) but held at atu-method's audit gate (design A: attach a closing Amen after layout; needs a wiki no-count sentence first). SHORT_QUOTE_FRAME_JOIN is w188 (a) (atu-method dda51da); building (branch short-quote); must-not 1 Ne 14:9.
  5. **A70_SUPPLEMENTIVE_NOT_TAKEN** (atu-method gates sec. 54) - the engine joins a participle clause both a70 readers marked supplementive (v3-adjudication/participle-supplement.json); must-find 3 Ne 28:18 'and did minister unto all the people, / uniting …' (shipped by override in bda5d35). Find whether the verdict isn't consumed or an input join outranks it; measure over every supplementive verdict.
  6. **FRONTED_OBL_NO_SD** (atu-method, on 1 Ne 12:19) - a fronted obl in a conjoined clause gets no S-d seam before its subject ('and because of the pride … and the temptations of the devil, / I beheld'). Find why seam_probe drops it, then measure. Calibrate: must-find the S-d seam typed at 1 Ne 12:19 but NOT taken past the bound (it shipped as one m140 line, bf149fe); must-nots a fronted object before its verb (m104, Mosiah 18:3), a fronted relative or interrogative word.
  - **Queue after the 2026-12-07 rulings shipped (atu-method ef86f0c; pins are fallback only, m152):** W135_BELOW_BOUND + A21_NEG_SCOPE (building; must-find Mosiah 2:9, Stan's flag) -> INV_COP_SWITCH_RELEASE (releases 3 pins: Alma 19:10, Ether 13:10, Jacob 6:3) -> SEAM_W87B per w178 (a) (relative at most 4 words incl. the relative word, ends its clause, on a singular name outside a prepositional or of-phrase, lean -2; must-find 2 Ne 8:15, 2 Ne 28:4, Jacob 7:9, Hel 9:27, Ether 4:12, 1 Ne 10:11, 10:17; must-not 1 Ne 5:11, 3 Ne 20:13, Alma 31:6, Alma 10:19, Mosiah 16:15; releases the 1 Ne 10:11 / 10:17 pins) -> NOUN_APPOS_REVIEW_SUBCLASSES (atu-method rules or files first; 9 pins) -> W190 (building) -> SUBJECT_BAR_FREE_RELATIVE (3 Ne 12:22) -> classes 5-7 below. The five frozen class pins' non-Stan lines go to the next two-lens gate as pin-adjacent items (m148). Pin sweep: bom-reader-private/reviews/pin-sweep-2026-12-07/ (exits.md).
  - **W215_STACKED_SETTINGS (Stan, via atu-method FW-W211):** in a w214-broken opening, each further time setting and each absolute clause takes its own line, and the main clause starts a new one (Alma 1:1, 16:1, 56:1). PENDING - not applied by the w214 publish; build and reach first, publish only on Stan's word or the usual gate.
  - **Stan's w205 / w208 (atu-method 83cd14c) - reach report for each BEFORE any build; Stan's pins untouched; first after the agent limit resets:** W205_FINITE_PURPOSE_BREAKS (a finite trailing purpose clause, that + may / might / should / can / could / would, or lest, breaks by default) and W208_ASIDE_IN_SUBJECT_BREAKS (a describing relative or -ing / -ed aside between subject and verb, 3+ words, takes its own line); must-finds / must-nots in atu-method's ledger. **W196_PURPOSE_MODALS is WITHDRAWN** (so noun-w196 builds only the noun-appos half, and its W196 switch is dropped). w209 is not ruled. **w211 and w212 ruled later the same day (atu-method 90411d5), same reach-first terms:** W211_OPENING_CLAUSE_BREAKS (an opening when / after / if clause of 6+ syllables, outside "it came to pass that", breaks before its main clause; Stan's pins and joins stay, e.g. Alma 22:6) and W212_ACCORDING_TO_BREAKS (a trailing "according to" of 6+ syllables breaks where the joined line is 17+ syllables; not where it is the predicate of "be", 1 Ne 14:4). Each report: count, sample, Stan-pinned verses touched.
  - **Reach-report order (atu-method 2026-12-10, smallest and most visible first):** W212_ACCORDING_TO_BREAKS, W215_STACKED_SETTINGS, W211_OPENING_CLAUSE_BREAKS, W205_FINITE_PURPOSE_BREAKS, W208_ASIDE_IN_SUBJECT_BREAKS (all five still owed). **W218_PHRASE_BREAK_PAST_10_WORDS** (Stan: series, renaming, "to"): built, switch off (a21131a), preview with Stan; publish only on Stan's word. Then, information only for atu-wiki: P1 / P2 counts split by whether the phrase has a dependent beyond a bare article (possessives apart), with examples.
  - **Queued behind the w218 publish (atu-method, 2026-12-10 pm), all switch off / read-only:** (1) W218 series by GROUPS of two or three (Stan: "group them in twos like Helaman 1:14"): propose what the engine can see (repeated "and with X, and with Y" couplets, "neither X nor Y", repeated opener), reach, what has no clear grouping stays joined, one before / after file; re-check the 19 uneven series; (2) atu-wiki w222 count: pair sites by what the second half repeats (same preposition / article in both / possessive in both / nothing), and vs or; must-find Alma 51:13, 53:3, 53:13, Ether 9:35 in the first two, "sufficient strength / and succor" in nothing; (atu-wiki w216 cancelled: "about 7 words" is a soft aim that opens no break, FW-SIZE-AIM.)
- Then atu-wiki w227 count (read-only): published lines past about 10 words held together only by a join-by-default, by kind (opening except/unless/save, because, since, as, concessive, proportional, speech-act/oath, whether, free-choice, other): lines past 10 words, how many have a licensed break at that join with 3+ words each side, 2-3 book examples for Stan; Skousen totals only.
- Stan ruled w227 (a) (relayed by atu-method 2026-12-10): about 10 words loosens no further join; a piece under about 4 words needs a reason to stand alone (soft preference, FW-SIZE-AIM). Apply only where breaks are already weighed (series-by-groups, later reach reports); report reach before any published line moves; Stan's lines never move. The w227 join count is still wanted (now serves w229).
- Series by groups: built read-only (series_groups.py, 21e3813; replaces w218 series); sent to atu-method for the gate 2026-12-10; review file bom-reader-private/reviews/series-groups-2026-12-10/. Publish only after the gate; the w222 pair count is next.
- Lists in twos PUBLISHED 2026-12-10 (sw v495; 51 verses; SEAM_SERIES_IN_TWOS; 14 review-rejected held in series-groups-held.txt; Stan said publish and reset the check totals). No couple word list. Retire the flag later.
- w231 set expressions PUBLISHED 2026-12-10 (sw v496; 27 reviewed joins; SEAM_W231_SET_EXPRESSIONS; Stan "yes" in atu-method). Seven long verses held (set-expressions-held.txt): different breaks proposed, awaiting review.
- LAST in the queue: reach report for the weak punctuation weight (FW-PUNCT, w207 b / w226 b, Stan "Yes" 2026-12-10): report what would move; nothing published.
- Also queued, no hurry (atu-method 2026-12-10, w233 (a), framework §2.1, 16c4871): later members of a 3+ series (between groups too), renaming phrases and to + verb phrases pass the both-sides guard, read-aloud and the outer-bound both-complete test at any length; reach report of any such break the engine now vetoes on those tests, before anything moves. WIDENED by w235 (a) (ebe810e): ANY break a ruling names passes those tests at any length (so w208, w211, w212, w214, w215 too); each keeps its own conditions, grammar bars stand, unnamed breaks still face the tests - apply in those reach reports; nothing moves before the report.
- w210 (atu-method 2026-12-10): the wiki's provisional identifying / describing tags are for queries only; no line rule may read them (including the W208 reach report). Neither the trials nor the Text-Fabric rebuild waits on them.
- w240 PUBLISHED 2026-12-10 (sw v497; 11 gated verses; SEAM_W240_ONE_NOT; w240-held.txt). Open: better breaks for the six overloaded held verses (optional); 50 unclear sites unjudged (bom-reader-private/reviews/w240-not-pairs-2026-12-10/). Also owed from the same carry (8856d4f): w225 (adverbial clause between subject and verb takes its own line), w238 (no break before a denied because / purpose clause, Alma 60:13), w237 (W205 must not treat a that-clause completing command / pray / hope as purpose) - reach first.
- Queued behind the rest (not cheap: needs forced-class engine runs): count for the wiki - relatives at places where identifying / describing can change a break (w47 / w87 / w206 / w88 lean), by current class incl. unclassed; and how many published breaks would differ if every unclassed one were describing, or identifying. Aggregates only, say how counted; numbers to atu-method. Read-only.
  - **2026-12-10 queue additions (atu-method):** (1) lever-2 C5/C6/C7 trial, approved (4-process/design-lever2-c5-c6-c7-trial-2026-12-10.md); build, then run after the agent limit resets; (2) then a Text-Fabric rebuild of the BoFM from the current v0-cache plus the provisional clause tags (atu-nlp-wiki admin/clause-tagging-2026-12-10/), its reliability column kept as a feature; query use only, no rule reads it (plan: atu-method 2-evidence/clause-tagging-plan-2026-12-10.md). Also: sync_v6 beyond --init (builder stopped at the limit, branch sync-v6).
  - **2026-12-09 order (atu-method):** W190 release -> w194 pin (1 Ne 10:5, three lines) -> W135_BELOW_BOUND + A21_NEG_SCOPE (building) -> W176/W193 two-frames break (building; HOLD Alma 58:20 first break, w195 open) -> w177 (a) (send Ether 3:14 engine vs v5; no code) -> w87 (b) below-bound bar (measured; no release before atu-method sees the line lengths) -> INV_COP -> SEAM_W87B (w178 (a)) -> NOUN_APPOS_REVIEW_SUBCLASSES -> W121 -> SUBJECT_BAR_FREE_RELATIVE -> rest. After these: **W196_PURPOSE_MODALS** (Stan w196 (a), "w196 - a"): the finite purpose join-default covers "that ... should / can / could / would" as well as may / might and lest, 17-word cap (m122); complement and result that-clauses stay outside (must-nots); widen is_purpose_that; must-find Alma 58:20's last line joined; reach first. Do NOT build w175, w192, w195.
  - **NOUN_APPOS_REVIEW_SUBCLASSES ruled (atu-method gates sec. 57; full text in its ledger class):** build in the next free slot, together with W196 (the purpose group is w196's). (1) restrictive, barred, join stands: 3 Ne 15:2, 18:5, Ether 1:4; (2) complement of a verb phrase, out of the appositive review (w121 (b) weighing later): 1 Ne 10:10, 3 Ne 18:39, 2 Ne 26:30, Alma 57:24; (3) purpose join-default, <= 17 words (w196): 1 Ne 17:41, Ether 3:22. The engine must reproduce the joined lines; then release those pins. Alma 18:5, 19:33 (nonrestrictive, take the break) and Ether 3:14 are at atu-method's two-lens gate; ship on its verdict. w87 (b) lift is HELD (the pull rises with length; the S-a default taking every seam doesn't match it). **W196 spec correction (atu-method d19324b):** 17 words is NOT a cap - should / can / could / would purpose clauses are weighed by length exactly as may / might ones are, 17 only the calibration point (w114 (a), FW-KEEP-CEIL). If today's may / might join is a hard cut-off at 17, say so in the reach report. The report also needs a MEASURED complement detector ("should" after command, desire and cause verbs is a complement, outside the class).
  - **w87 (b) fit (atu-wiki ruling, via atu-method; after the current builders): run the w85 fit.** The seam is weighed by length, not taken by the S-a default; describing / defining leans act; unclassed takes neither; w178 (a) still joins. Report (private, counts only for Skousen): lines and verses changed, syllables on changed lines before / after, new lines under 8 syllables, anchors Ether 1:43, 1 Ne 2:13, 3:12, 3:20, Skousen agreement on the held-out books. Build and report; NO release until atu-wiki has shown Stan the numbers.
  - **SB_PRED_PAIR_IN_RELATIVE** (atu-method gate 58): the engine breaks "which he spake / and caused to be written, saying:" at Mosiah 2:9; both lenses REJECT it - must-not. It is the exit of the Mosiah 2:9 pin (with W135_BELOW_BOUND + A21_NEG_SCOPE).
  7. **ASSEMBLE_DRIFT_OVERRIDES** (atu-method) - bofm_generate --write no longer reproduces the committed v4-assembled (about 1,900 lines differ in Alma and 3 Ne at bda5d35), so an overrides.json edit can't be regenerated; bda5d35 spliced its two entries in verbatim. Calibrate: regenerate at HEAD must equal committed v4-assembled byte for byte.

**Order for the ruled-but-unbuilt reach reports (atu-method, 2026-12-10):** w225, w212, w215, w211, w205, w208, w238 - then the parser trial (report only; change and publish nothing): (1) reparse with Stanza default_accurate on punctuation-stripped text, and the engine's current model stripped, to separate the two effects; which published breaks move, readable sample in the private review folder, what happens to the lever-2 corrections; (2) keep XPOS and features in a side cache, no behaviour change. Audit: atu-nlp-wiki admin/research-sweep-2026-12-10/parser-audit.md (gold corpus stays private, aggregates only). The engine parses punctuated text against FW-PUNCT (_build_parses; logged by atu-method). Item 1's parse may start earlier if it costs no attention.

**Standing policy w244 (Stan; framework FW-UNSURE; relayed 2026-12-10):** where it is unsure whether a break would part a thought, make no break; the line stays long. Applies to rules, parser and builds (a parse doubt, or two parses disagreeing, leaves words together). It opens no break and removes none a ruling names. In reach reports, doubtful sites go in a held list, never the "would break" list.

**Published defects seen by atu-method's which+noun judges (2026-12-11; not part of that release):** Alma 43:25 ends a line on "lest by any means /"; 3 Ne 3:14 ends a line on the bare subject "that armies /" and then runs a very long line.

**Published defects seen by the new-referent gate's rulebook lens (2026-12-11; gates sec. 97; fix by rule or parse, not by hand):** Alma 37:12 "it may suffice / if I only say": the parse reads the extraposed if-clause as an adverbial (advcl beside expl "it"), so the engine takes a clause seam there. 3 Ne 28:15: the engine forces a clause seam after the fronted whether-clause (line past the length bound). Neither is a hold, pin or override.

## One build from the current rules: what the no-holds build still gets wrong (atu-method 2026-12-11; ledger NOT_ONE_BUILD_FROM_CURRENT_RULES)

`publish_edition.py --dry-run --no-holds` fails two ruled cases:

- Alma 50:39: the join "fill the judgment-seat, in the stead" is not shown (atu-nlp-wiki w130).
- 1 Ne 22:17: the break "for thus saith the prophet, / they shall be saved" is not shown (Stan's reading).

The held openings from the old w254 list, sorted by atu-method's rule (2026-12-11; verse detail in the private reviews folder, w264-2026-12-11):

- atu-nlp-wiki w264 failures (the published opening already runs over two or more lines and the build loses a break): Alma 1:1, 51:1, 57:28, 59:1, Mosiah 25:17.
- One-line openings whose end break is not built (W211_OPENING_CLAUSE_BREAKS, W214_AICTP_LONG_OPENINGS): 14 verses.
- Differ some other way (the build breaks more finely, a spacing difference, or a late break that is not an opening): 8 verses.

## Relative-word tagging, built into the rebuild on the 1830 text (Stan via atu-nlp-wiki, 2026-12-11; plan step 5)

Built into the UD and Text-Fabric rebuild on the 1830 text, not patched onto the current text. For every relative word (who, whom, whose, which, that, the which, whoso / whosoever / whatsoever, and "which" before a noun) record:

1. pronoun use or determiner use;
2. personal or non-personal, from the antecedent (UD Animacy; a Text-Fabric node feature);
3. the antecedent token, or "clause" for a sentential relative ("which thing");
4. its function in its clause (subject, object, or an adjunct such as "in which" / "during which");
5. the class w47, w88 and w267 give it (built in, added or open), with the reason, so a break rule can read it and a review can see why;
6. a flag for a sentence-opening continuative "which" (Ether 1:33 "Which Jared came forth").

The supporting evidence is held privately by the wiki; nothing from it is copied here. The tags and their Text-Fabric layer stay private.

## TF 1.0 is stale for four verses until TF 1.1's first build (2026-12-14) - closed by TF 1.1 (9096ce4)

- The where-relative fold (696d575) changed the live parse of 3 Ne 12:30, Alma 2:21, Hel 5:12 and Morm 7:7. TF 1.0 (input 0530a1f) still carries the old heads and relations there. No separate TF 1.0 rebuild: the rebuild is folded into TF 1.1's first build, which builds from the current cache (atu-method asked which, 2026-12-14). Until then, a TF query that reaches those four verses reads the pre-fold parse.

## TF 1.1 first build: steps (1)-(6) closed; landed in two commits (atu-method 2026-12-15)

- **Closed (private builds, accepted by atu-method 2026-12-15):** (1) the ledger gate, with the engine-moved bucket read from the step-provenance record; (2) the seam-type vocabulary admits `M88+S-c`, and a test asserts no describing relative carries `S-a` (its one allowed exception is the A1 displacement veto, read from the run's own `A1_VETO_OUT` list, which must equal the run's log line); (3) the label build.
- **Standing checks in the label build:** calibration cases never come from a frozen gold chapter (derived from gold.json at build time); the withheld set is the record's plus every pending draw in gold.json; no `engine` label in any frozen chapter; gold arithmetic asserted (the chapters' verses = laid + held, held all pending draws); the build header carries gold.json's sha256, so the labels rebuild at every gold publish. Private reasons (`gold-verse`, `withheld`, `a1-vetoed`) never reach public TF, which gets counts only.
- **Repo landing, the wall ruling (atu-method 2026-12-15):** split the builder. (a) The engine-side builder reads only the pregold edition and the engine's own run, never v5-published or gold.json, and `gold_wall.scan_file` passes on it with GOLD_SIDE unchanged. (b) The gold overlay goes inside `tf_gold_feature.py` (already on GOLD_SIDE); no new GOLD_SIDE file without atu-method. (c) Only the overlay writes `gold-verse`, `withheld` and the public `other` swap; a test runs the engine side with gold.json absent and its output must be byte-identical. (d) Public TF is written only from the overlay's output. Nothing in `data/tf` until (4)-(6) pass.
- **Untested, not passing:** four verses whose parse words lag the text (PARSE_WORDS_BEHIND_TEXT) carry `untested-offset`.
- **Steps (4) and (5) closed privately (2026-12-15):** the leak gate (a clean `git archive` run equals the working-tree run; an independent second labeller agrees on every break; planted greps; the private table refused in the repo) and the natural must-nots and row mutations. Owed: (6), the MANIFEST whitelist, then the repo landing.
- **Known under-label, in 1.1's MANIFEST as a count only:** "curated by the union though an m140 release outranks the hold: 6; labelled other; the reader shows the engine's lines there". The label build refuses if the count moves until it is re-reported to atu-method.
- **Landed (2026-12-15):** step (6) closed; base TF 1.1 is 9096ce4; the split builder, the engine table (`data/tf-build/engine-labels-pregold.json` at landing; moved to `data/engine-labels/pregold.json` by the publish wiring, below) and the label writing in `tf_gold_feature.build()` are the second commit. The current gold module (0159b20ea8e1) stays on base 1.0 with no labels: a module is never rewritten, so the first labelled module is the next gold publish's (route (A), atu-method 2026-12-15).

## Closed: the engine table is rebuilt at every engine publish (atu-method 2026-12-15, route (3); wired in this change)

- `publish_edition.py` runs seam_sim with `A1_VETO_OUT`, keeps a copy of the raw run before any post-step, and after the swap runs `tf_labels.py` on it against the new v5-pregold. Commit the table with the edition. A failure never blocks the edition: it prints `ENGINE LABEL TABLE NOT REBUILT`, the old table reads as stale, and the next gold module says `labels: none (engine table stale)`.
- Anchor C8 (atu-method, route (ii)): no gate was narrowed; the table moved out of the TF folders to `data/engine-labels/pregold.json`, which C8's pattern does not match. `.gitattributes` keeps the table LF, so a rebuild with no content change leaves `git status` clean.
- The protections scan now counts "gold" only as a whole name part of a file name (`gold.json`, `x-gold.json`), so `pregold` is no gold file; its calibration plants a must-find and a must-not. tf_labels' reads of the hold lists have read rows in `protections.json` (reach-report).
- The counts reconcile, asserted in the overlay: tf_labels' printed engine count minus the gold module's equals the engine labels inside the frozen chapters.

## TF 1.2: a gold module's name must not depend on core.autocrlf (atu-method 2026-12-15)

- `provenance.py` and `tf_gold_feature.gold_sha()` hash gold.json's working-file bytes, which are CRLF on a checkout with `core.autocrlf=true` (this machine). A clone with autocrlf false hashes the same gold.json to another name. In 1.2, hash LF-normalised bytes (or the git blob) in both places together, with a migration note mapping existing module names. Not in 1.1: it would rename modules.

## TF 1.2: "curated" follows hold_drift (follow-up, not a 1.1 change; atu-method 2026-12-15)

- TF 1.1 labels a verse curated by the plain union of the hold sources (design v5.1 section 5, as gated). hold_drift does not restore a hold that a pin or an m140 release outranks (`publish_steps.py` hold_drift, the pin / m140 check), so on 6 verses the reader shows the engine's lines while the label says `other`. In 1.2, a hold that a pin or m140 outranks does not curate. The safe direction (never a false `engine`), so it waits for 1.2.
- A second known under-claim, the same safe direction: a break that seam_sim's w320 pass adds after the layout carries no provenance row, so the label table marks it `other`, although the engine made it (Mosiah 17:4 "And he / being concealed", Alma 3:22; atu-method 2026-12-15, 7be05a7). Count it at the next TF item; no change now.

## Hygiene: score() names m105 where w320 (b) / w324 (b) amend it (low priority; atu-method 2026-12-15, 7be05a7)

- `seam_sim.score()` still gives "[ruling m105] a subject never ends a line alone …" at seams that w320 (b) (an offset between a subject and its verb takes its own line) and w324 (b) (a describing relative on the subject) amend, so a tool that reads reasons sees a bar the edition rightly breaks. 15 such published breaks: w320's pass 9, pins 4, hold restores 2. All are ruled or curated, with no line defect. The reason text should name the amendment. A wording change only: no line may move, and a reach must show 0 moved.

## Owed after the 2026-12-17 ship stack (lever 2 de330e8; then W285, FJ_FREEZE, a100/a101, a85, FJ_NONVERBAL)

Order agreed with atu-method (2026-12-17):
1. The regeneration, paired with the m204 (b) UD-fold `--release-holds` dry run: one fresh dry publish on the regenerated input. The wave 2 fixes SUBJ_TITLE and PURPOSE_TO_JOIN are live, so lensing resumes, in batches of about 40.
2. The a103 records.
3. The reach of the four pair / shared-word classes (PAIR_JOIN_WHOLE_LINE_ONLY, PAIR_PREDICATE_POS, FW_SHARED_WORD_NOT_IN_ENGINE, REL_PAIR_SENT_THROUGH_M107).
4. A scan-driven lever 2 sweep for today's misattachment shapes.
5. The Omni / frozen-gold re-hosts and W285_CONTENT_BRANCH, interleaved as builders free up.
6. TF 1.2: one build_tf.py run after the a103 ship. TF 1.1 (9096ce4) predates today's records.

The lever 2 C5/C6/C7 trial stays parked behind the ships. Before any rerun, its packets get the FW-PUNCT m95 check: the punct-gold arm is a comparison only, never the scored condition.

- **v4-assembled regeneration (LEVER2_INPUT_BREAKS_STALE; protocol I8).** In a worktree, with the `_seam` treatment for bofm_generate's leader-carry joins and its cross-verse merge (atu-method's ruling). line_cut_check.py is the refusal gate. A publish diff, with every mover sent to atu-method (2 Ne 10:3 tagged spacing only). Its own commit. Alma 8:10's static hold (lever 2) is released by it.
- **a103 reader records (atu-method ledger 85271ea).** These ship as the first lever 2 ship after the regeneration, step ids `lever2-readers-a103-…`:
  - 2 Ne 28:3: 12, 28, 40, 47 (not 62);
  - Ether 15:5: 24, 31, 20;
  - Alma 22:19: 23 conj>12, 27 orphan>23.
  Alma 24:11 becomes a recorded purpose verdict for W285_DISC. Table: bom-reader-private `a70-reader-ask/tally-a103.md`.
- **Omni 1 freeze re-hosts (atu-method ledger 130da54).** Inventory: bom-reader-private `omni-freeze/inventory.md`. Each re-host is its own small commit with off-identity, and the commit list goes to atu-method before the first lands.
  - R28/R29 (the lemma checks) stay, and so does D1 (ruled-cases w132).
  - A drop only where its calibration keeps a live must-find, a live must-not and a refusing knock-out.
  - A probe on and off for each new verse, pasted in its commit. Not Alma 43:47 for R13/R15. Mosiah 2:9 is a plant.
- **Frozen-gold calibration sweep, the other chapters (CALIBRATION_ON_FROZEN_GOLD; owed, not optional).** About 23 reads of 1 Ne 1-8, Mosiah 2-5 and Ether 1 in the same functions. Same pattern as the Omni inventory.
- **W285_CONTENT_BRANCH (atu-method ledgers 78e5954, 0bee13e).** Since lever 2, the two prayer clauses (Alma 8:10, 58:10) are acl and outside W285's jd shape by their parse.
  - The branch's real target: six-modal that-clauses the parse STILL labels advcl, whose governor follows a head noun that passes the be test. Measure those first.
  - In the same report, the mirror: purpose clauses on failing heads parsed acl (Alma 58:10 strength / that we might retain), count and sites.
  - The two name exclusions (_W285_EXCLUDED) exit with it.
- **Protocol I8 addition (atu-method, 2026-12-17).** Every lever 2 dry run runs ALL calibrations, so that a record changing a rule's input refuses loudly. (Today: W285_DISC's Alma 8:10 must-not.)
- **Old scratch worktrees.** About 45 worktrees from 2026-12-05 to 12-16 are still registered. Remove each after saving any uncommitted diff to bom-reader-private (no detritus).

### Added during the 2026-12-17 stack (shipped so far: a100/a101 52f4d4a, FJ_FREEZE 5655d3b, W285 f891045, W121 c7273f8)

- **CALIBRATION_V5_STALE_IN_DRY_RUN, the structural fix (atu-method ruled).** A ship that moves a verse a calibration compares with v5 passes its own dry run (which reads the pre-ship v5) and then blocks every later publish. FJ_FREEZE's Alma 33:21 did this; fixed at the site in 7adc1f8, and the four other whole-verse comparisons became site tests in a34fd48 (`_site_in_v5`). Owed: publish_edition re-runs every v5-reading calibration comparison against its own output before it writes. Until then, every ship and lever 2 batch intersects its reach with the verses those calibrations name (grep `_v5_verse(` in seam_sim.py) before its real publish.
- **Stale validators, one retarget commit (atu-method, same ledger class).** validate_rule_27_insomuch_that / _ud flag 1 Ne 18:12's split before "insomuch that", a w67 (a) split default (FJ_FREEZE). validate_rule_17_complement_integrity flags W121's indirect-speech splits at Hel 10:11, Hel 8:18, Mormon 8:23 (w313 (2) (b): weighed, never forced). A split a ruled default or weight takes counts as conformant; each validator is calibrated with its ship's verses as must-pass.
- **UDTOOLS_GATE_VACUOUS_IN_WORKTREE.** The fix (ud_validate_helper.py resolves the CLI through git's common dir, asserts it exists, calibrates on a planted bad head) sits in the wt-udfix worktree; its own script commit after the stack.
- **Dry-run keeps stay until the real publish lands** (atu-method, W121): the composition check needs them; the reach-match check (bom-reader-private builds/reach_match_check.py) is a second check, not a replacement.
- **Queue after FJ_NONVERBAL_PRED:** SEAM_W285_INTERROG_RESULT (its own reach; it lifts the 2 Ne 8:12 and Mosiah 11:27 holds), then Mosiah 18:13's unpin, then the parse-features pass (PARSE_CACHE_DROPS_FEATURES), then the regeneration with the UD-fold release dry run, then the a103 and a104 lever 2 batches.
- **The Omni 1 re-host stack: all 18 patches cleared** (atu-method: the three deletions of already-committed fixture text are allowed). They land after the stack, rebased, with one off-identity dry run; check_patches.py stays in the pipeline (no gold layout on added lines; the retest-pending verse on no line).
- **SEAM_W285_NOUN_PURPOSE parked** (W285_NOUN_PURPOSE_JOIN closed as covered by (iii) + SEAM_NP_PURPOSE_WEIGHT; it moves no line). Worktree and patch kept in bom-reader-private builds/parallel-2026-12-17/w285-noun-purpose/ in case a line ever depends on the noun's class.

### Added later on 2026-12-17 (shipped: FJ_NONVERBAL_PRED ba1fce9, v0-feats ce4b624, W285_INTERROG_RESULT c6bee1e, validator retarget 374eb64)

- **The regeneration (in flight).** Gate ruled by atu-method after three probes: an added input break fails only where score() bars it and no shipped pass takes it, or the engine's layout of the regenerated input un-takes it; a seam with no candidate counts as barred; failing breaks are joined back singly (8 verses). Ether 4:10 and 2 Ne 33:13 are static-held at their published lines. Owed engine classes it exposed: W115C_NEEDS_INPUT_BREAK (2 Ne 33:13, w115 (c2)), DS_MESSENGER_FORMULA (Alma 45:16, Ether 13:5), GENERATOR_INPUT_BREAK_BARRED (the generator's own barred breaks, including Ether 4:10's removed "judge ye; / for", FW-RBAR-FLOOR open).
- **SEAM_FW_SHARED_WORD cleared** (gates sec. 128, 14 movers, Alma 50:32 and Hel 13:13 stored as named review holds). Ships after the regeneration, rebased, reach exactly the 14.
- **THAN_COMPLEMENT_CUT_BELOW_BOUND** (atu-method): 1 Ne 17:20 splits "better … than" below the bound in today's published lines. Trace why SEAM_COMPARATIVE_THAN misses it; measure the class's reach first.
- **Publish v5-recheck (patch B, CALIBRATION_V5_STALE_IN_DRY_RUN structural fix).** Unit-tested; confirm on the lever 2 batch's dry run (no false refusal on main, time added), then land. Patch: bom-reader-private builds/valfix-2026-12-17/B-v5-recheck.patch.
- **The "be" relabel class is closed with no change** (atu-method): the 82 stay VERB with the feats disagree flag; 2 Ne 2:11 and Moroni 9:26 are must-nots for any future be-relabel. Low-priority trace: 3 Ne 5:26, Alma 45:16, Jacob 4:9 differ probe vs v5-pregold (likely post-hold steps).
- **Lever 2 batch after the regeneration: 15 records** (a104's 7, the 4 rule records, the 4 feats-residual records incl. Alma 27:27's rule-settled head). Then TF 1.2.
- **FRAME_LEAD_SETS_DIVERGE** (atu-method; wiki audit da704d7; low priority, after the stack and the regeneration): seam_sim's frame_words (the length count) skips and / but / now / thus; frame_words_tok (w57 (d)'s frame list) skips and / but / now / for / yea / o and a comma-followed "behold", with no "thus". "now" and "but" are cleared in canon (bce78d7); "thus" is weak; "for", "yea" and "behold" each need their own grounding before either set changes. Measure the line effect of aligning them first.
- **Per-mover feats report format** (atu-method): every feats-reading switch reports the tokens each decision read in the format of bom-reader-private builds/parallel-2026-12-17/shared-word/feats-tokens-reach.txt (book c:v, sentence, id, form, VerbForm / Tense, disagree).

### Added 2026-12-18

- **Frozen gold chapters now: 1 Ne 1-11, Ether 1, Mosiah 2-5, Omni 1** (gold publish c0b148c, Stan's cue). Movers in them are counted, never printed.
- **CALIBRATION_ON_FROZEN_GOLD: 1 Ne 11:8** (SEAM_SHORT_QUOTE_FRAME_JOIN's v5-reading calibration; atu-method f1290cb, owner readers-bofm). Re-anchor it on a non-frozen verse with a knock-out, in its own small commit, before any ship that touches SEAM_SHORT_QUOTE_FRAME_JOIN; it moves no line, so a dry run is the gate.
- **Queue after Mosiah 18:13's publish** (published 2026-12-18, b795073) (atu-method 2026-12-18): first the gold publish of 1 Ne 9, 1 Ne 10 and Omni 1 (a107), then TF 1.2 (it also clears the gold publish's "tf_gold_feature: LABELS NONE (BASE TF STALE ...)"), then the W300_RELATIVE_THAT_NOT_APPLIED lever 2 batch, then ACL_CLAUSE_MISLABEL (a calibrated detector first, folding in the reach report on published participle-class breaks: SEAM_W320/W324, FW_ACT_NAMED, PURPOSE_TO_JOIN/BETWEEN, SUBJ_TITLE), then PARSE_CACHE_PROVENANCE (restore lda-wave3 through ledger.jsonl), then the m115 C2 overlay re-simulation for Stan. Being wired now (builder): PARSE_REPAIRS_OVERWRITE_AUDIT and PARSE_WORDS_BEHIND_TEXT, each its own commit.
- **The fast path is first in the engineering queue** (Stan 2026-12-18: "why on earth would it take 80 minutes to publish a commit for a single verse?"). Pins, holds and gold apply after the engine, so a change that touches none of the engine's inputs reuses the last publish's engine output and runs only the post-steps. Builder: parallel-publish worktree.

- **PUBLISH_RUNTIME (Stan asked 2026-12-18 whether the runs need optimizing).** The regeneration dry run took about 2 hours (bom-reader-private builds/regen-2026-12-17/dry-ship.log timestamps): about 90 minutes in seam_sim's simulation of 13,208 verse-bands, about 2 minutes in the steps after it, and about 23 minutes in the v5 recheck (patch B). seam_sim.py and publish_edition.py have no multiprocessing, and the machine has 8 cores. Owed, in a worktree after the regeneration lands: (1) simulate the books in parallel processes. The gate is a full-corpus run, serial against parallel, with every output file (both stages, the band files and the provenance records) identical to the byte, and calibrations run in both modes. (2) Let the v5 recheck reuse the main run's work where it can. Measure each change's wall time before and after. **Ruled m208 (a)** (Stan 2026-12-18, atu-method 1c81d31: "using idle cores is absolutely the only sane decision"): first item after the m207 bundle, ahead of flag retirement; record publish wall time before (about 2 hours) and after for the 2026-12-25 re-review (atu-method 2-evidence/reviews-due.json). The real regeneration publish ran from about 01:12 to about 03:16 on one core. Sizing (atu-method 2026-12-18): split into even verse chunks, not books, because Alma is about 30% of the verses. Default to 4 workers; check free memory first (2.7 GB of 31.5 GB was free at 10:00, and a seam_sim process is about 1.1-1.2 GB) and use fewer workers rather than swap. Measure whether a worker that loads only its own chunk's parse is lighter. Machine load is counted in engine worker processes: at most 4 at once across all sessions (m207 (5), release-train §6, atu-method 8e9e73b), replacing the old chat-only "at most 3 heavy runs". A 4-worker publish uses the whole allowance. **m209** (Stan 2026-12-18, atu-method 299169c): the efficiency that counts is the time from Stan's flag to a live fix. So parallel publishing is written now, in a worktree alongside the bundle (builder started 2026-12-18), and its byte-identical full-corpus gate runs as soon as the bundle's publish frees the machine, ahead of TF 1.2. A per-book fast path for changes whose verses are known in advance (Stan's lines, pins) follows; it requires changed_vs_head to equal exactly the named verses. For every Stan-flagged fix, record the time from his flag to the fix being live, for the 12-25 review.
- **2 Ne 12:5, 2 Ne 6:9 and Alma 56:44 go back to their earlier lines in the next bundle, as holds** (Stan's yes: a107; atu-method checked all
  333 m204 releases, 2026-12-18). 2 Ne 6:9 (gates sec. 56): "... they should scourge him and crucify him, / according to ...";
  Alma 56:44 (sec. 45) is one line. Both equal the lines before c7cd5c7. 2 Ne 12:5: c7cd5c7 released it joined
  ("come ye and let us walk ..."), a join both lenses had rejected (gates sec. 15: the postposed "ye" makes "come" not
  bare). Hold it at: O house of Jacob, come ye / and let us walk in the light of the Lord; / yea, come, for ye have all gone
  astray, every one to his wicked ways. The engine fix stays owed as PAIR_WALK_POSTPOSED_SUBJ.
- **The engine-output reuse patch (m214) is CodBM's to repair** (w353 (a) as amended, 2026-12-18; handed over about 23:01Z).
  readers-bofm reviews it and runs the tests that go through the publisher. It stays out of use until atu-method's four terms
  (344a62d) pass.
