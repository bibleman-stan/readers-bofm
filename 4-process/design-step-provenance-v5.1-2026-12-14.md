# Design v5.1: step provenance, the conditions of approval, 2026-12-14

**Status: approved with conditions (atu-method, both lenses, on v5 29b95c4). This text adds the conditions. The build
follows it, and no new review round is needed.**

v5 ([design-step-provenance-v5-2026-12-14.md](design-step-provenance-v5-2026-12-14.md)) and the texts it amends stand,
except where a condition below replaces them. The lenses ran v5's main fixes as code:
- the patched run is byte-identical (118 files);
- the export is unchanged, and no `__pycache__` was written;
- A10's aside-close break resolves to `aside-close`;
- under the whole-return rule the m105 must-find finds 13 of 13;
- A7's read-back point is after l.226-228 and before l.230;
- A6's lines are as cited, and the settle unit is 17 verses / 30 selects.

Line numbers below are the lenses' receipts, except where the text says they were re-read here.

## C1. The in-build step check is a serialisation check, chained (replaces v5 A4 (b)'s per-step row)

**What was wrong.** For the 14 subprocess steps, v5's wrapper derives each step's entries from its own before/after
diff. Checking those entries against the same diff is therefore true by construction.

**v5.1** says what the check is and adds the chain:
- **What it is.** The per-step check is a serialisation check: it records each step's effect. It does not test it.
- **The chain.** It runs over the closed, ordered writer list: apply_pins, hold_drift, attach_amen, then the 14 step
  scripts in publish_edition's order.
  - The first before-snapshot equals the A7 read-back's kept oral set.
  - Each after-snapshot equals the next step's before-snapshot.
  - The last after-snapshot equals `td/oral` at `close()`.
  - The record, replayed from its input, gives that same set.
  - A write between two steps that no step covers therefore breaks a link.
- **The refactor.** There is no shared step helper today: the steps are 17 inline blocks (publish_edition l.230-361).
  They become calls to one `_step(name, fn)` that takes the snapshots. The refactor ships first, on its own, with a test
  publish showing identical output.
- **Fixture.** An uncovered write between two steps, planted in a dry run, is red in-build.

## C2. Stale is a commit difference, and the header names the build commit (amends v5 A4 (b))

- The record's header carries the build commit's sha.
- At commit time, a header hash of v4-assembled that differs from v4-assembled **at that build commit** is red. This is
  the same reason gold.json is checked at gold_wall l.203-204: the file the build read is not the file it names.
- **Stale** now means only one thing: HEAD differs from the build commit. It is report-only and never red.
- The alternative named by the lens is to add v4-assembled to the dirty guard at l.196. That is taken too: a build from
  a tree whose v4-assembled is modified does not start.

## C3. Units (replaces v5 A4 (d))

- v5 said the record's offsets are in `al()` units and that `al()` keeps a "--" distinction. Both claims about
  `al()` were wrong. `al()` keeps letters and digits only (`re.sub(r"[^a-z0-9]", "", s.lower())`, seam_probe.py l.30,
  re-read here), the same as v4's units.
- So the comparisons cannot tell which side of a "--" a break falls on. The text says so.
- **Assertion:** no compared layout has two breaks at one `al()` offset. Where one would, the build stops and names the
  verse. It does not pick a side.

## C4. The protections scan: classified, import-following, run-time (amends v5 A5)

- **Every scan hit is classified, and the classification is committed** and asserted by hash. The classes are:
  `protection`, `verdict literal`, `review`, `calibration fixture`. An unclassified hit stops the build. Only
  `protection` requires a writer.
- **A `literal:<LIST>` entry** marks a seam whose verdict a list sets, in either direction. The lists the lens names:
  W93_BOUND, W96_NONRESTRICTIVE, W108B_LICENSED, W108B_REVIEW_NAMED, A19_REASON.
- **The scan follows imports.** w208 reaches the pins only through `from w211 import _skip`. It also sees file-built
  protections (STAN_OV_VERSES), and it reads module sets **at run time**, not by literal match: M119_HELD is a BinOp, and
  W96_NONRESTRICTIVE grows by a conditional `.add`.
- **It reuses `_guard_protections()`** (standing default 5(b)) rather than a second registry, extended as needed.
- **The suffix gap is fixed on its own commit first.** `_guard_protections()` tested `n.endswith("_HELD")` (seam_sim
  l.12359 at e6b0cfc, re-read here). That misses SPEECH_ADJ_HELD_BAND (l.1940) and BP_HELD_NO_G7. G7_RESOLVES is a release
  list, not a protection: it removes a BP_HELD_NO_G7 entry when SEAM_G7 is on, and the registry reads it that way. This is
  a live gap in today's input guard, so it ships as an engine change with its own test publish, before the build.
- v5 wrote SPEECH_ADJ_BAND; the name is SPEECH_ADJ_HELD_BAND.
- **Tally to assert:**
  - 13 protections;
  - 6 verdict lists;
  - 7 GUARD_* fixtures;
  - STAN_OV_VERSES, file-built;
  - on the publish side, 17 writers, all reading pins or hold files.

## C5. The gold-study trace (a) (amends v5's trace section)

- In the provisional trace, `literal:` seams are marked and kept out of the headline numbers, like protected verses and
  seams.
- m198 (a1), restated in full: the trace reports **fixes per verse and κ**, and a **not-raw flag** on any pre-fill taken
  from a protected verse.

## C6. A6 precedence (amends v5 A6)

- `from_kept` resolves in the order **kept > evaluator:<fn> > discarded**, through the evaluated layout. The function
  goes in its own `via:<fn>` field. Without this order the m107 must-find fails 10 of 10.
- `move_gen_breaks`, `guard_veto` and `_w84_apply` made 0 stamps at 02f55c6, so each gets a **planted fixture**.
- The `r5_join_line` must-not is untested while SEAM_R5_M107 is off. It gets a planted fixture.

## C7. The shipped threshold path (amends v5 A10)

- The threshold return at l.10949-10950 runs only with RETRY_OLD on, so it is A/B-only. Its entry is
  `whole:threshold` and is marked A/B-only.
- **The shipped path is the same-depth retry at l.10945-10948.** It is recorded as `retry:threshold` at the retry's
  depth and span. The seams it weighed keep their loop entries, under the same rule as the whole returns.

## C8. A3's extraction (amends v5 A3)

- The extraction is scoped to the strings that can reach a `None` return from score(). That includes the five variable
  sources at l.8137, 8156, 8340, 8403 and 8485.
- The source holds 100 bracket literals; the run saw 31. The table is **generated from the source**, with a column
  marking which tags were seen.
- Rows for tags with no ID (`[grammar]` and others) are hand-written and committed.
- The side-under-3 floor is cited at l.8194.

## C9. The settle unit (amends v5 A6)

The gate asserts three counts and one hash:
- verses;
- verse-band selects;
- offset rows;
- the hash over the sorted rows.

## C10. Final oral also guards v5-pregold (information)

Staging copies oral after `gold_layer.build`. So the commit-time check of final oral against v5-pregold also guards
v5-pregold against a write after `close()`.

## Build order

1. The `_guard_protections()` suffix fix (C4): its own commit, test publish, Stan's OK if any verse moves.
2. The `_step()` refactor (C1): its own commit, test publish identical.
3. The record and its checks (v3, v4, v5, v5.1), behind the dry flag, with every fixture above.

TF 1.1 can rely on the record once step 3 lands.
