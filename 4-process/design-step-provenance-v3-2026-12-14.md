# Design v3: step provenance through to the engine's edition, 2026-12-14

**Status: design only, for atu-method's §7.3 gate (both lenses). Nothing is built before it passes.**

## Why v3

v2 ([design-step-provenance-v2-2026-12-14.md](design-step-provenance-v2-2026-12-14.md), 0234ea4) failed both lenses on
2026-12-14. Both lenses held the shape:
- the `Laid` carrier;
- the W17X settle read as a selection;
- the publish_edition emulation (0 of 15 books differ).

v3 keeps that shape and changes what the fourteen findings require. Each section names the findings it answers.

All line numbers are at 02f55c6. Its additions (W320's fix, W321) moved seam_sim's line numbers from the lenses' ae99e1c
receipts; each one here was re-read at 02f55c6.

## 1. A protection replaces; it does not diff (findings 1, 2, 7)

**The v2 fault.** v2 wrote a pin or hold as a diff. Where a pin or hold matches the engine's layout, the diff is empty,
so the engine's steps stayed the owners. That is C9 read as C8 again. The lenses measured it:
- 19 of 408 pins give the engine's break set;
- 107 of 1,797 restored holds change no break.

**The v3 entry.** Every protection writes a `replace` entry `(owner, breakset)` over the verse's whole break set, every
time it applies, whether or not anything changed:

| Protection | Where it applies | Owner |
|---|---|---|
| `apply_pins` | publish_steps l.74, `L[i + 1:j] = pin["lines"]` | `pin` |
| `_restore`, called by `hold_drift` | l.146, `L[a:b] = keep`; l.238 | `hold:<lists>` |
| STAN_OV | seam_sim, which returns the verse's input lines untouched | `stan-override` |

`apply_pins` already returns every pin it applies, the no-ops included (l.76: `done.append(key)` for each pin). So the
19 no-ops are in its return today.

**Replay.** A replace is a set assignment. It supersedes every earlier owner of the verse's breaks, and the entries
before it stay in the record as history.

**Hold lists.** `hold_drift` today builds one dict, key to reason, by successive `holds.update(...)` calls (l.156-219),
so the last list wins. It returns keys only (l.240). v3 has it return `{key: [every list that holds it]}`. The replace
entry names all of them, so `hold:` is never one list chosen by update order.

**What "engine step" means.** An engine step is any seam_sim entry. The ruled publish steps are not engine steps.
w250 runs them after the holds on purpose (publish_edition l.240: "a ruled step applies after the holds (w250): a hold
keeps back unreviewed engine drift, never a ruled change"). In the lenses' emulation, w212b changed 25 held verses, 7 of
them with a break added. That is correct behaviour, not a fault.

**The C9 gate**, applied in every build:
- In a pinned or held verse, no final break is owned by a seam_sim entry.
- In a pinned verse, no entry of any kind follows the pin's replace.
  - The first build measures this before the gate refuses anything, and lists any pinned verse a ruled step changes.
  - w218 skips pinned verses itself (publish_edition l.257).
  - The other ruled steps are measured, not assumed.

## 2. split_line's carrier and the full verdict list (finding 3)

**The v2 fault.** `split_line` returns piece tuples and has no carrier of its own. It runs trial layouts and discards
them:
- `held_v4` (l.10879);
- `held` (l.10901);
- `w124_v4_short_join` (l.10590, called at l.10796).

So v2's global gap log would have taken entries from runs it never kept.

**The v3 carrier.** `split_line` returns `Pieces`, a list subclass with `.gaps`, the same pattern as `Laid`. Each return
builds its own:
- **A split:** `left.gaps + right.gaps + this call's entries`.
- **A backtrack** (`split_line(..., skip | {o})`): the returned call's `.gaps`, plus this call's entry for `o`.
- **A held trial that is used:** its own `.gaps`, kept (l.10936, l.10942, l.10944).
- **A held trial that is not used:** dropped with the trial.
- **`w124_v4_short_join`'s trial:** never read for gaps.

`_simulate_once` (l.15201) moves each line's `pieces.gaps` onto the `Laid` it builds. Nothing writes a global gap log.

The verdicts, each tied to the code that produces it:

| Verdict | Where (seam_sim at 02f55c6) |
|---|---|
| `whole:pressure` / `whole:depth` | l.10699-10700 (pressure 0, depth past 12) |
| `whole:no-seam` (plus `review` past the bound) | l.10827-10830 (no best; OUTER_REVIEW) |
| `skip:forbid` / `skip:backtrack-set` | l.10706 (`o in FORBID`, `o in skip`) |
| `skip:sa-under` | l.10708 (m87: under the span only S-a seams) |
| `skip:frame-whole` | l.10710-10714 (FRAME_WHOLE) |
| `skip:outer-frame` | l.10715-10718 (OUTER_SHUT, the frame join past the bound) |
| `skip:a73-tail` | l.10720-10726 (the frame tail, W57D off) |
| `barred:<FW ID>` | l.10730-10731 (`score()` returns None) |
| `shut:fj-short-clause` | l.10743-10747 |
| `shut:bar-comp-fix` | l.10752-10753 |
| `shut:outer-open` | l.10755-10757 |
| `shut:outer-content` | l.10758-10765 |
| `shut:outer-content2` | l.10766-10772 |
| `scored:<total>` | a seam weighed and not the best (l.10782-10814) |
| `backtrack:w57d` | l.10835-10836 |
| `held:join-default` | l.10900-10944 (the held layout is returned) |
| `held:a21-neg-ceiling` | l.10932-10936 |
| `released:r5-ceiling` | l.10937-10940 (the join is released: the R5 ceiling) |
| `backtrack:threshold` / `whole:threshold` | l.10945-10950 |
| `backtrack:outer-content-frame` | l.10970-10976 |
| `backtrack:aside-refused` | l.10992-10994 |
| `taken` | l.11001-11003 |
| `taken:aside-close` | l.10996-10998 (the break at the aside's far edge) |
| `dropped:split-drops` | `_simulate_once` l.15211-15214 (a chosen break the line text could not take; SPLIT_DROPS) |

Mosiah 18:1's seam before "who" is `barred:` with m105's FW ID. It is neither skipped nor scored. v2's must-find
wrongly allowed `skipped:` or `scored:`.

## 3. The settle list stays private (finding 4)

v1's settle set is 15 verses and 17 breaks, identical at ae99e1c. Nine of the 15 are on a pin, hold or protection
list, so the list never enters committed code as keys. atu-method keeps it in
the private folder's reviews/step-provenance-v2-2026-12-14, file w17x-settle-17-ae99e1c (JSON).

The calibration asserts the run's settle set by:
- count: 15 verses, 17 breaks;
- a sha256 of its sorted (verse, band, offset) rows.

When the private file is present, it also reports any difference by name. It never prints the keys otherwise.

**Correction to v2 §5.** v2 claimed "no pin or hold verse named". That was false: Mosiah 18:1 is a pin (final-pins.json,
already public). v3's committed text and code name no verse as pinned or held. The C9 must-finds draw their verses from
the run's own pin and hold returns, and the Mosiah 18:1 must-find below is written without saying which protection
holds it.

## 4. Gold stays out, enforced (finding 5)

**The v2 fault.** v2 planned the record writer in publish_edition, which is GOLD_SIDE (gold_wall l.48), so gold_wall's
rule 1 does not police it. Rule 4 has two blind spots:
- it reads layouts as text, so it cannot see break sets written as offsets;
- it skips any file over 60,000,000 bytes (l.272).

The probe's upper bound for both record files was 61.5 MB.

**The v3 fixes:**
- **Writer.** The record writer is a new engine-side module, provenance.py (planned). It is not in GOLD_SIDE, so rule 1
  polices it. publish_edition only calls it.
- **Closing.** The record is closed and written after `_ruled(oral, ...)` (l.398) and before `import gold_layer`
  (l.400). Nothing after that point appends to it.
- **gold_wall, rule 4p (new).**
  - For each gold verse, the record's final oral break set must equal the break set read from the v5-pregold file the
    same build wrote. A record agreeing with gold is allowed only where v5-pregold itself agrees.
  - Must-find: a planted fixture step-provenance-oral.json (planned) that carries a gold verse's gold break set as offsets, where
    v5-pregold differs, is red.
  - Must-not: the real record of this build is green.
- **Size.** Only the kept layout's entries are persisted. The tactical lens estimates 5-10 MB of JSON.
  - The build measures the committed files and refuses either one over 30,000,000 bytes, half of rule 4's skip size, so
    rule 4 always reads it.
  - The probe is re-run before the build with persistence limited to kept entries, and its size goes to the lenses
    first.

## 5. Conditions on approval, adopted (findings 6-14)

6. **Only the main loop persists.** Re-runs at depth 0 never stamp or persist:
   - `bar_address_pair_review` (l.13779);
   - `noun_appos_review` (l.5635);
   - the W143-off re-run (l.25581, l.16004);
   - `anchor_report` (l.15380);
   - every calibration.

   A module flag set only around the main loop's `out, added = simulate(...)` (l.25560, l.25573) gates persistence.
   Must-not: a verse with a review trial has exactly one record.
7. **Return types.** `hold_drift` returns `{key: [lists]}` (§1). The `guard_protected` must-not covers seam_sim's own
   protect stamps only. `_guard_protections` (l.12331-12364) does not read most of the files `hold_drift` reads
   (publish_steps l.162-220):
   - `chain3-held.txt`, `undo-held.txt`, `fold-held.txt` (as distinct from `ud-fold-held.txt`, which it does read),
     `w254-held.txt` and `regen-held.txt`;
   - the build's own review-held.txt (written beside the band folders);
   - `m140-released.txt` (l.228), a release that outranks every hold.

   So it cannot be the oracle for publish_edition's holds.
8. **The select gate.** It checks two things only:
   - the breaks in the kept layout that are not in the dropped one each have an entry in the kept record;
   - the input breaks the kept layout removed each have a remover.

   (R7INF keeping `out0` would fail v2's wording.)
9. **W121's merge.** W121 (off) merges two layouts at l.13052, `_relayout(out0[0], b0_ | add_)`. It records a select
   (out0 kept) and then a `merge` step owning `add_`.
10. **The frame veto.** It is wrapped at its call: `frame_input_join(list(out0), sents)` at l.13133. `list()` drops the
    record, and without the wrap 83 verse-bands differ. The wrapper re-attaches out0's record and diffs it as a step.
11. **The W17X select's why.** It reads each vetoed offset's cap from W17X_SEEN before the per-round clear (l.12728).
    W17X_SEEN is also filled by discarded branches, so the caps are taken from the kept round's own stamps (the round's
    `Laid` carries its seen set), not from the global.
12. **Reason text.** score()'s reasons are free text with the verse's words. The committed record holds FW IDs only. The
    reason text goes to a private side file, keyed by the same entry index, and publication goes through TF 1.1's leak
    gate.
13. **The gold-study trace (a).**
    - Each input break carries an `input:` verdict on the carrier, from the input pass and from `input_guard_join`.
      Today those verdicts go only to the global INPUT_GUARD_LOG. 2,936 of 4,064 final breaks are input breaks.
    - A record mode for `--dry-run --no-holds` and a new dry-run-only `--no-pins` gives the raw engine's record. The
      trace reads that, never the published record.
    - The limit is stated openly: a later step that declines to act leaves no entry. Only what a step changes is
      recorded.
14. **Smaller items.**
    - w218's classes get a rule ID each (pairs, series, singles).
    - "Move" is used only for a one-for-one replacement. Otherwise the entries are a join and a cut.
    - The record write joins the L1 staged swap.
    - A dry run marks its record `dry`.
    - The discarded-branch must-not uses A1_REL or FRAME_JOIN, not W87B (off, so it cannot fire).
    - The `stan-override` stamp means only "seam_sim returned it untouched". Only w212b, w215 and a79 skip those verses
      later, so the stamp does not mean untouched at v5. The later steps' own entries say what they changed.
    - The post-layout steps added since v2 (W320's `w320_apply`, W321's `w321_apply`, both default off) are `_prov`
      passes like the rest.

## 6. Calibration (replaces v2 §5)

Asserted in the run. The build refuses on a failure.

v1's must-finds and must-nots stand:
- each unowned break gets one owner;
- Ether 13:10's input move is owned by the step that made it;
- a break made only in a discarded FRAME_JOIN trial never appears;
- a planted unwrapped pass fails the gate;
- two seeded runs give byte-identical files.

New or changed:

- **Must-find, protection replaces.** The calibration takes a protected verse whose protected break the engine also
  takes. It is drawn from the run's own `apply_pins` and `hold_drift` returns, and the code names no verse. That break
  is owned by the protection, while its seam_sim gap entry still reads `taken`.

  For Stan's test passage, Mosiah 18:1: in the oral band, the break before "repented" is owned by the protection that
  holds the verse, and its seam_sim gap entry reads `taken`. The seam before "who" reads `barred:` with m105's FW ID.
- **Must-find, a ruled step after a hold.** A held verse that a ruled step changes, drawn from the run: the changed break
  is owned by the step, and the rest by `hold`.
- **Must-find, the settle.** The count and hash of §3. Each settle verse carries one W17X select entry with its caps, and
  none carries a `settle` step.
- **Must-find, a ruled step.** A verse w218 changes owns those breaks by `w218:<class>`.
- **Must-not, a discarded branch.** Neither a gap entry nor a step from an A1_REL or FRAME_JOIN trial the selector did
  not keep ever appears.
- **Must-not, re-runs.** A verse that `noun_appos_review` or `bar_address_pair_review` re-laid has exactly one record.
- **Must-find, the gold wall.** Rule 4p's planted fixture is red.
- **Must-not, size.** Each committed record file is under 30,000,000 bytes.

## 7. Output and identity

- **Files.** step-provenance-oral.json (planned) and step-provenance-silent.json (planned), written by provenance.py (planned) into
  `data/provenance/`, with offsets, names and FW IDs only. They are committed with each publish, inside the L1 staged
  swap. The reason text is a private side file (§5, item 12).
- **Identity chain** against the parent commit:
  - seam_sim's band files and reports are byte-identical (`PYTHONHASHSEED=0`);
  - `publish_edition --dry-run` reproduces v5-pregold (0 of 15 books differ);
  - the gold wall is green, rule 4p included.
- **Cost.** It is re-measured with persistence limited to kept entries before the lenses decide (§4). The carrier's run
  time was unmeasurable at ae99e1c (lens receipt), and the gap entries are measured on top of it.

## 8. Not in this design

These stay their consumers' designs:
- TF 1.1's ledger gates;
- the gold study's use of gap verdicts;
- m187 §10's direct / induced rule.

TF 1.1 waits on this design.
