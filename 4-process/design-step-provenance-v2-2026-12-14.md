# Design v2: step provenance through to the engine's edition, 2026-12-14

**Status: design only, for atu-method's §7.3 gate (both lenses). Nothing is built before it passes.** v1
([design-step-provenance-2026-12-13.md](design-step-provenance-2026-12-13.md), e29e3f7) failed both lenses on 2026-12-13
(`atu-method/4-process/log.md` l.322, `atu-method/3-implementation/component-map.md` §6 item 4). v1's carrier held: an in-memory probe
over every verse in both bands passed the replay gate. Two faults decided against it, and they set what v2 owes:

- **It stopped at seam_sim.** publish_edition then applies pins, holds and the ruled steps, which record nothing. So for a
  pinned, held or stepped verse the record named an engine rule as the owner of a break the engine never put in the
  edition (C9 read as C8, component map §5).
- **The W17X settle was treated as a step over the first layout.** It is a choice between two layouts, and treating it as
  a step gave 17 breaks the wrong owner. No gate or calibration in v1 noticed.

The lenses' terms for v2: carry gap verdicts and selection entries on the same carrier, extend the diff through
publish_edition to v5, and stamp each verse's protections from the existing `guard_protected()`.

The consumers are v1's four, unchanged: TF 1.1's ledger, the gold-study trace (a), m187 v2 §10's direct / induced
classing, and atu-method's fault-placement test. Each reads this record, and none builds its own.

## 1. One carrier, four kinds of entry

The carrier is v1 (ii), which the lenses found sound: `Laid`, a list subclass whose `.prov` holds the entries, so each
branch's layout carries its own history and whichever layout a selection returns brings exactly its own record. Every
entry has `kind`, `band` and `depth` (the simulate depth, for nested re-runs).

1. **step**: `(step, from, to, rule_ids)`, as v1. `from` / `to` are the verse's alnum offsets (the TF 1.1 key's unit). A
   join is `(o, None)`, a cut `(None, o)`, a move `(o1, o2)`. Written only by the `_prov` wrapper, which diffs a pass's
   input and output break sets.
2. **gap**: `(span, o, verdict, rule_ids)`, one per candidate seam `split_line` meets in the kept layout, each time it meets
   it. `span` is the line span `[a, b)` it was judging. `verdict` is one of:
   - `taken`;
   - `scored:<total>` (weighed and not taken), with the reasons `score()` returned;
   - `skipped:<gate>`, for the gates `split_line` applies before scoring (l.10703-10725 at ae99e1c: `FORBID`, a frame whose
     join is on the line (`FRAME_WHOLE`), past the bound outside the frame join (`OUTER_SHUT`), a73's frame tail, the m87
     under-span filter).
   A line `split_line` returns whole without trying a seam (pressure 0, depth past 12) gets one entry, `whole:<why>`. A word
   gap that is no candidate (not in `v.cands`) has no entry: it is "no seam", and a consumer reads it as that. This is what
   the gold-study trace (a) lacked when it settled 2,604 of 8,030 gaps by the final span. A gap's verdict and the break
   that resulted are now in one record, kept by the same branch.
3. **select**: `(selector, kept, dropped_diff, why)`, written by each branch point when it returns one layout of two.
   - `kept` names the branch.
   - `dropped_diff` is the break-set difference between the kept and the dropped layout: offsets only, the dropped
     layout's own entries discarded.
   - `why` is the selector's test (subset, veto, held).

   The kept layout's entries stay, and the select entry is appended. The branch points, Grep receipts at ae99e1c:
   - `_simulate_body`: W121 (l.12918), A1_REL (l.12941), W87B (l.12972), FRAME_JOIN's veto (l.12992 on; the `frame_input_join`
     on the kept out0 is then a step);
   - `_simulate_fj`: M119's held re-run (l.13033, kept "off", why "held"), STAN_OV (l.13043, a protect entry, below),
     PAIR_SCORE (l.13045);
   - `_simulate_all`: R7INF's veto and VETO_FRAME (l.13105-13127);
   - `_simulate_r7`'s rounds (l.14943: an R7 or BC round that re-lays out is a selection of the last round, with the
     forbidden offsets as `why`);
   - the W17X settle (§2).

   `guard_trial` (l.12414) runs are discarded by construction and write nothing.
4. **protect**: `(names, source)`. Once per verse and band at the outermost `simulate()`, `guard_protected(verse, band,
   lines)` (l.12365) is stamped as is (its names, and "cross-verse line"). publish_edition adds `pin`, `hold:<list>` and
   `stan-override` stamps at its own steps (§3). A consumer splits C8 from C9 by this stamp and by the owning step's kind,
   never by inference.

## 2. The W17X settle is a selection

`_w17x_settle` (l.12703) re-runs `_simulate_body` with an enlarged veto, up to five rounds, and returns the last
layout. v1 diffed the final layout against round 0 and charged the difference to a "settle" step. That is the fault: the
breaks of the final layout were made by the passes inside the last re-run, and those passes' own entries are the true
owners.

In v2 the settle returns the last round's `Laid` with that round's own `.prov` (its steps, gaps and selections). It
appends one select entry: `kept: round k`, `dropped_diff` against round 0, and `why`, the vetoed offsets
(`W17X_VETO` for this verse and band) with each one's cap. The rounds before k leave nothing. The settle is never a step.

## 3. Through publish_edition to v5-pregold

publish_edition runs, after seam_sim (receipts, `publish_edition.py` at ae99e1c):
- `apply_pins` (l.230);
- `hold_drift` (l.239);
- the ruled steps in order:
  - `w214` (l.242-251);
  - the w174 Amen attach (l.255);
  - `w218` (l.258-267);
  - `series_groups` (lists in twos, l.269);
  - `w222_reach` (l.277);
  - `w225` (l.285);
  - `w212b` (l.293);
  - `w215` (l.301);
  - `w211` (l.312);
  - `w205` (l.320);
  - `w208` (l.328);
  - `w238` (l.336);
  - `a79` (l.344);
  - `set_expressions` (l.352);
  - `w240_reach` (l.360).

Each step except the pins and the Amen attach runs as its own script on the oral folder. Only the switches marked shipped
in edition-flags.json run.

v2 changes none of those scripts. publish_edition wraps each call in one folder-level `_prov_folder(step, rule_ids)`:
1. Before the step, it reads every verse's break set from the oral folder.
2. After it, it reads them again.
3. It writes each verse's difference as step entries owned by that step.

The rule IDs come from one table, keyed by the switch name, each checked against framework.md's ID list at import (as v1's
`STEP_RULES`). The wrapper also writes these protect entries:
- **pins:** `pin` on each verse `apply_pins` returns (its list of pinned verses);
- **holds:** `hold:<list>` on each verse `hold_drift` restores, the list named as `hold_drift` reports it. The restore is a
  step owned by `hold`, from the engine's layout back to the held one.
- **Stan's override verses** (STAN_OV), which seam_sim already returns untouched: `stan-override`.

The silent band has no publish steps: its record ends at seam_sim's silent output, and the record says so (`ends:
seam_sim`). The oral record ends at v5-pregold (`ends: v5-pregold`).

**Gold stays out.** The record stops at v5-pregold, the engine's edition. v5-published is the gold layer over it, and a
gold verse's owner there is gold.json's entry, which only the gold side reads (gold_wall rule 1). Nothing in this record
names gold, and the gold wall's rule 4 scope needs no change: the record holds offsets, step names and IDs, never lines.

## 4. The gate, through to v5-pregold

In every build, the record must replay exactly:
- **Oral:** replaying a verse's step entries in order on its v4-assembled input breaks must give its v5-pregold breaks
  exactly.
- **Silent:** the same replay, on seam_sim's silent output.

Any of these fails the build:
- an output break with no owner;
- an input break gone with no remover;
- two owners of one break;
- a select entry whose `dropped_diff` is non-empty but whose kept layout has no entry for a break in that difference;
- a verse with a pin or hold stamp whose final breaks are owned by an engine step after the pin or hold (an engine rule
  named as the owner of a pinned break is exactly v1's C9-as-C8 fault).

The build refuses on a failure, as the ruled-cases gate does.

## 5. Calibration, asserted in the run

v1's must-finds and must-nots stand:
- the 31 oral and 2 silent unowned breaks each get one owner;
- Ether 13:10's one-word input move is owned by the step that made it;
- a break made only in a discarded FRAME_JOIN trial never appears;
- a planted unwrapped pass fails the gate;
- two seeded runs give byte-identical files.

v2 adds:

- **Must-find, the settle:**
  - the 17 breaks v1 charged to the settle are each owned by a step inside the kept round;
  - each of those verses carries one W17X select entry naming its vetoed offsets;
  - none carries a "settle" step.

  The 17 are taken at run time from the verses where round 0 and the kept round differ. If atu-method's lenses kept their
  list, it is asserted equal.
- **Must-find, C9:** each verse `apply_pins` pins and each verse `hold_drift` restores has its final breaks owned by `pin`
  or `hold`, not by an engine step. The calibration draws these verses from the run's own pin and hold returns, so no pin
  or hold verse is named in committed code.
- **Must-find, a ruled step:** a verse w218 changes in the run owns those breaks by `w218`.
- **Must-find, gap verdicts:** in Mosiah 18:1 (Stan's test passage) the seam before "repented" has a `taken` gap entry, and
  the seam before "who" has a `skipped:` or `scored:` entry with m105's reason, in the kept branch only.
- **Must-not:** a gap entry from a discarded branch (a W87B-off or FRAME_JOIN-off trial the selector did not keep) never
  appears.
- **Must-not:** protect entries never name a verse that is not in the protection lists `guard_protected` reads.

## 6. Output and identity

The files, offsets, names and IDs only, private-safe as in v1:
- step-provenance-oral.json and step-provenance-silent.json in seam_sim's output folder;
- publish_edition extends the oral one through its steps and writes the final pair to `data/provenance/`, committed with
  each publish so a consumer reads the record of the edition it measures.

The identity chain against the parent commit:
- seam_sim's band files, summary.json, split-drops.txt and `changed-*.json` byte-identical (`PYTHONHASHSEED=0`);
- `publish_edition --dry-run` 0 of 15 books differing from v5-pregold;
- the gold wall green.

**Cost, measured before the build.** v1's in-memory probe gives the carrier's cost. v2 adds gap entries, which are about
one per candidate seam per `split_line` call. The probe is re-run with them on, to give the file size and run time before
the lenses decide.

## 7. Not in this design

The ledger's own gates (TF 1.1), the trace's use of gap verdicts (the gold study), and the direct / induced rule (m187 §10)
stay their consumers' designs. A W320-style step after the layout (`w320_apply`, l.12860, default off) goes through
`_prov` like every other pass, and its coverage-list entry is added when it ships.
