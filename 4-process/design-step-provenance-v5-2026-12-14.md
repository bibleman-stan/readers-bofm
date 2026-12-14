# Design v5: step provenance through to the engine's edition, 2026-12-14

**Status: design only, for atu-method's re-check of v4. Nothing is built before it passes.**

## Why v5, and how to read it

v4 ([design-step-provenance-v4-2026-12-14.md](design-step-provenance-v4-2026-12-14.md), b676a89) was re-checked on
2026-12-14. The tactical lens approved it with conditions. The strategic lens did not approve it, on A4 alone. atu-method
said a v5 with the named points can clear on re-check.

The tactical lens ran v4's code fit:
- A1's Pieces patch plus every hook leaves seam_sim's output byte-identical (90 files);
- 0 of 1,648 literal sides stay non-Pieces;
- 0 of 9,272 taken seams in the final layout resolve to anything but `taken`;
- gold_layer is not in `sys.modules` before l.400;
- `from_kept` marks exactly the kept branch (28 true; the 2 false are genuine discarded stamps);
- the hand-off count gate holds (13,208 = 2 × 6,604).

**v3 and v4 stand except where a section below replaces them.** Sections are numbered by v4's findings. Line numbers are
at 02f55c6 (`git show 02f55c6:<path>`), re-read for this text. Those taken from the lenses' receipts say so.

## A4. Gold-out, split into an in-build check and a commit-time check (replaces v4 A4)

**What v4's 4p got wrong.** 4p checked the record only against files the build itself wrote. If gold had entered a
stage, that stage's file and its record would agree, and 4p would pass it as "agrees with gold, sourced". It could not
tell the eight legitimate cases from a leak. Three of its five rows also had no source when gold_wall runs:
- `td` is deleted when publish_edition's `with tempfile.TemporaryDirectory()` block ends (l.223);
- `td/oral` is rewritten in place, by `apply_pins` (l.230) and by each publish step;
- the replay row compared the record with itself.

**(a) What the check is, and where the real leak guards are.**
- Rule 4p is a **record-versus-file** check. It shows that the record says what the files say. It is not a leak guard.
- The pipeline's leak guards are gold_wall's **rule 1**, which keeps gold-side code out of the engine side, and **rule
  4**, which looks for gold's layouts in content files.
  - Rule 4 scans `5-machinery/scripts` and `data` (gold_wall l.268-274), so it scans v4-assembled.
  - It skips v5-published, v5-pregold, 6-stan-edits and data/parses (l.265-267).
- **seam_sim's `td` output and v5-pregold have no content guard.** v4 implied 4p closed that gap. It does not, and v5
  does not claim to.

**(b) The split.**

*In-build, engine-side, over every verse, dry runs included*, in provenance.py:
- **At the A7 read-back**, before `apply_pins` (l.230), the record's kept seam_sim sets, oral and silent, are compared
  with `td/oral` and `td/silent` as seam_sim wrote them. This is the last point those files are unmodified.
- **Each publish-step wrapper** snapshots the verse's break set before and after its step, and checks that the step's
  entries account for exactly the difference. This replaces v4's replay row.
- The results and the sha256 of every file read go into the record's header. A mismatch stops the build.

*At commit time*, in gold_wall's rule 4p:
- **input** against v4-assembled, at the record's build commit. The header carries v4-assembled's hash, so a later
  regeneration of v4-assembled reads as **stale**, not as a leak, and the check names the stale hash;
- **final oral** against v5-pregold;
- **every owner** in the closed list (v4 A4);
- **the dry flag**: a committed record marked `dry` is red.

**(c) The opening exemption becomes a transition report.**
- v4's held-before-opening clause had nothing to exempt, and its units did not match rule 4's. It is dropped.
- In its place 4p prints, for each gold verse, the step at which the verse's break set first equals gold's. The row
  reads "anchored" when the committed record from before the chapter's opening already had that set.
- The report uses the record's own units. It is a report, never red.

**(d) Units.**
- The record counts offsets by character on seam_sim's text, the units `al()` gives. v4's letters-and-digits
  conversion is withdrawn: it would merge the breaks either side of a "--" inside a token (the SEAM_DASH_SPLIT sites).
- The commit-time comparisons read v4-assembled and v5-pregold through `al()` too, so both sides are in the same units.

**L1 staging.** The staging assertion (publish_edition l.422-423) checks only the `*-v5.txt` names. The provenance files
get their own assertion: both band files are present in the staging folder, and their header hash matches the closed
record, before the swap.

Fixtures from v4 stand, re-pointed at (b): a planted kept-set entry that differs from `td/oral` is red in-build; a
planted step entry that does not account for its snapshot difference is red in-build; a planted input entry whose
header hash differs from v4-assembled reads stale.

## A5. The protections list is built mechanically and asserted complete (adds to v4 A5)

v4 named the protections by hand and missed some. atu-method's receipts list the misses:
- **publish steps:** w214, w218, w211, w205 and w208 (through `w211._skip`), w238;
- **seam_sim's verse-keyed lookups:** V2_HELD (l.11171), SPEECH_ADJ_HELD (l.1930) and SPEECH_ADJ_BAND, SHARED_HELD
  (l.7364), INSOMUCH_HELD (l.7331), FRAME_FUTURE_HELD (l.9170), L39_HELD (l.14106), BP_HELD and BP_HELD_NO_G7
  (l.14175, l.14182), G7_RESOLVES (l.14187).

**v5:**
- **Built, not named.** The list is built by scanning the engine and every publish step for a module-level set or dict
  keyed by verse, and for every read of the pins, holds, overrides and STAN_OV files. The build asserts that each one
  found has a `skip:protected:` or `exempt:` writer. A new list with no writer stops the build.
- **Two entry kinds:**
  - a step that skips a whole verse writes `skip:protected:<list>` for that verse;
  - a rule switched off at one seam by a list writes `exempt:<LIST>` on that seam, naming the list literally.
- **The m159 mark.** Each entry records whether the verse is an m159 class anchor.
- **Calibration:**
  - a verse on no list never gets either entry;
  - for each list, the entries written equal the list's verses the step met in the run.

## A6. Stamps outside split_line, and the settle unit (adds to v4 A6)

**Stamps from evaluators.** W17X_SEEN is also stamped outside split_line, by functions that weigh a layout rather than
build one:
- `move_gen_breaks` (l.11047);
- `guard_veto` (l.12470);
- `_m107_site` (l.14821; atu-method's receipt places the stamp at l.14854);
- `_w84_apply` (l.15149).

Their stamps have no carrier of their own, so `from_kept` becomes three-valued:
- `kept`: the stamp is on a carrier in the kept layout;
- `discarded`: on a carrier the selector dropped;
- `evaluator:<fn>`: made by one of the four functions above, with the function named.

Calibration:
- **must-find:** an `_m107_site` stamp on the kept layout reads `kept`, through the layout it was evaluated on;
- **must-not:** the stamps `r5_join_line` (l.15011) restores leave no entry.

**The settle unit.** At 02f55c6 the settle set is **17 verses, 30 verse-band selects**, not v3's 15 / 17. The hash is
over the sorted `(verse, band, offset)` rows of the selects, so the unit is the verse-band select. It is re-measured at
the build commit, and the count goes to the lenses before the gate is set.

## A10. The aside close, and the whole returns (amends v4 A10 and A2)

**The aside close.** v4 wrote `taken:aside-close` at the closing call's span. Under A2's own rule the right child's
deeper entry wins, so in the run the one aside-close break resolved to `whole`. v5 writes the entry at the **depth and
span of the call that returned the piece being split**: `right[k]` is `(pa, pb)`, returned by the call at `depth + 1`
over `(o, b)` or deeper. The entry then sits at the deepest call whose span strictly contains `e`, and A2's rule picks it
without an exception.

**The whole returns.** `no-seam` (l.10827-10830), `whole:threshold` (l.10949-10950) and `whole:pressure` /
`whole:depth` (l.10699-10700) write a per-seam entry **only for seams their own loop did not weigh**, plus one
call-level marker naming the return. A seam the loop weighed keeps its loop entry, so a `barred:` entry is never
overwritten. Otherwise the m105 must-find would find 0 seams instead of 13.

## A3. The tag table, refreshed and complete (amends v4 A3)

- **32 rows, not 14.** The table is generated at the build commit from the tags seen, not from v4's hand list. One
  tag's text has already changed at HEAD. A row may carry more than one ID (a reason that cites two rulings).
- **"a side under 3 words" is not a bar.** `licensed()` says the floor is step 3's, not the licence (l.10990-10991). It
  gets its own verdict, `floor:side-under-3`.
- **`untagged-bar` gets a planted fixture**: a reason string with no bracket tag returned from score() maps to it.
- **An untagged reason outside an enumerated list stops the build.** The list of known untagged reasons is committed by
  hash. The stop prints only the count and the hash, never the text.
- **A commit-time calibration** extracts the bracket literals from seam_sim's source and asserts that each has a table
  row.

## A1. The must-find draws a part with a seam in it (amends v4 A1)

788 of the 2,780 kept literal parts contain no candidate seam, and would make the must-find vacuous. It is drawn from the
first kept literal part with at least one candidate seam.

## A8. Split drops: the expected count (information)

The kept record will show 8 split-drop events, not v4's 28. The 28 counted every trial, the discarded ones included.

## The gold-study trace (a)

Not approved yet. After v5, the record may serve it only as a **provisional trace**:
- labelled "engine literals on";
- with protected verses and seams marked;
- with those verses and seams kept out of the headline κ.

The raw trace waits on the shared off-switch. atu-method is amending its build plan and putting the staging to Stan as
m198.

## Calibration added by v5 (adds to v3 §6 and v4's list)

- **A4 (b):** a planted kept-set entry that differs from `td/oral` is red in-build; a planted step entry that misses its
  snapshot difference is red; a planted input header hash reads stale at commit time.
- **A4 L1:** a staging folder missing a provenance band file stops the swap.
- **A5:** a verse on no list gets no entry; for each list, entries equal the list's verses the step met; a planted new
  verse-keyed list with no writer stops the build.
- **A6:** the `_m107_site` must-find (`kept`) and the `r5_join_line` must-not.
- **A10:** the run's aside-close break resolves to `taken:aside-close`; with the whole-return change, the m105
  must-find finds its 13 `barred:` seams.
- **A3:** the `untagged-bar` fixture, and the commit-time literal extraction.
- **A1:** the must-find's part has at least one candidate seam.
