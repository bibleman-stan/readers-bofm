# Design v4: step provenance through to the engine's edition, 2026-12-14

**Status: design only, for atu-method's re-check of v3's findings. Nothing is built before it passes.**

## Why v4, and how to read it

v3 ([design-step-provenance-v3-2026-12-14.md](design-step-provenance-v3-2026-12-14.md), 9d25989) was re-checked by both
lenses on 2026-12-14. The strategic lens approved it with conditions and the tactical lens did not, so the combined
verdict was not approved. atu-method said a v4 that amends the text and adds the named calibrations can clear on
re-check, without a new round.

The protection half held completely. The tactical lens re-ran seam_sim at 02f55c6 and emulated the publish:
- 0 verses differ from v5-pregold;
- 408/408 pins end owned by `pin`;
- 1,790/1,797 holds end owned by `hold`, and the other 7 are the breaks w212b adds;
- STAN_OV holds.

**v3 stands except where a section below replaces it.** Each section names the finding it answers (A1-A12, in
atu-method's order) and the v3 text it replaces. Line numbers are at 02f55c6 and were re-read there for this text
(`git show 02f55c6:<path>`).

## A1. The OUTER_CONTENT minimal cut is a Pieces return (amends v3 §2)

seam_sim l.10966-10969:

```
oc_min = OUTER_CONTENT and outer_past and any(oc_released(w) for w in why)
...
left = [(a, o, None)] if oc_min and _wb(a, o) else split_line(v, a, o, band, depth + 1)
right = [(o, b, None)] if oc_min and _wb(o, b) else split_line(v, o, b, band, depth + 1)
```

The two literal sides are plain lists, not split_line returns. OUTER_CONTENT is shipped, and the lens counted 1,648 of
32,790 split returns taking a literal side. v3's carrier would have lost them.

**v4:**
- Both literals are built as `Pieces`.
- The new verdict `whole:oc-min` gets one entry for each candidate seam inside the part (`a < o' < o` on the left,
  `o < o' < b` on the right, over `v.cands`). The part was never laid out, so these seams were never weighed, and the
  entry says so.
- **Must-find.** A verse where `oc_min` takes a literal side is drawn from the run's first such return. Each candidate
  seam inside that part carries `whole:oc-min`. No verse is named in the code.

## A2. One verdict per seam: the deepest containing call (amends v3 §2)

The parent weighs every seam in its span before it splits. So a break that a child takes at depth 1 or deeper also has
a parent entry, usually `scored:`. The lens counted 2,003 such breaks, 1,940 of them in the final layout.

**v4:**
- Every gap entry carries `(depth, a, b)`: the call's depth and span.
- **The rule.** A seam's verdict is the entry from the deepest call whose span strictly contains it (`a < o < b`).
  - A break taken at depth 0 at `o` sits at the edge of both children's spans, so the depth-0 entry is its verdict.
  - A break taken at depth 1 has a depth-0 `scored:` entry and a depth-1 `taken` entry. Depth 1 wins.
  - Entries from calls with the same depth and span are ordered as written, and the later one wins. These are the
    backtracks at l.10836, l.10976 and l.10994, and the aside close in A10.
- The superseded entries stay in the record as history, the same as replaced owners (v3 §1).
- **Must-find.** A break taken at depth 1 or deeper, drawn from the run. Its verdict is the child's `taken`, and the
  parent's entry for the same offset is in the record and superseded.

## A3. Tags map to public IDs; the full verdict list (amends v3 §2's verdict table)

The lens found that 66% of `score()`'s None returns carry no FW ID. Examples are `[grammar]` (50,095), `[undecided]`
(48,252), "a side under 3 words" (18,694), `[ruling m105]` and `[ours m40]`.

**v4:**
- **A tag-to-ID table**, committed as provenance_tags.json (planned, in 5-machinery/scripts). It maps each `score()` None-return
  tag to its public ID: an FW, w, m or a ID. A bar that carries no tag gets the fixed code `untagged-bar`. The free
  text stays private (v3 §5, item 12).
- **The table is asserted complete in every run.** Every None-return tag that occurs must have a row. An unmapped tag
  stops the build, and the build prints the tag's prefix, never the reason text.
- **Verdicts added or changed:**

  | Verdict | Where (seam_sim at 02f55c6) |
  |---|---|
  | `barred:<ID>` | l.10730-10732, where `score()` returns None with a bar tag (`[grammar]`, `[ruling …]`, `[ours …]`, the rest) |
  | `undecided:<ID>` | the same lines, with an `[undecided]` tag. Not a bar: "grammatical either way, and the words alone cannot tell which … the case goes to v4 (m41)" (l.2294-2296) |
  | `no-seam` (plus `review` past the bound) | l.10827-10830. It replaces v3's `whole:no-seam` |
  | `scored:rel-end-demoted` | l.10816-10826, the seam `plain` would take where REL_END (shipped) takes another |

- **Scored entries carry the ranking key by name**, plus the offset that won. The key is built at l.10782-10810, and
  its parts are named:
  - `rank`, `score`, `balance`, `offset`, or `w102:score-first` when W102 reorders them (l.10783-10785);
  - `frame-join-yield` (l.10787-10790);
  - `w124-v4-short-join` (l.10791-10796);
  - `outer-lean` (l.10797-10805);
  - `outer-content-release` (l.10806-10810);
  - `rel-end` (above).

  A trace can then say why a seam lost and to which seam.
- **Must-find.** The m105 test, drawn from the run's pin returns. A pinned verse with a seam whose `score()` returns
  the `[ruling m105]` tag (l.3231) carries `barred:m105`, mapped through the table.

## A4. Gold-out: the check sees every stage (replaces v3 §4's rule 4p)

v3's rule 4p read only the final oral set. The lens measured the 57 gold verses whose published set differs from
pre-gold:
- the v4-assembled input equals gold on 4;
- the raw oral seam_sim output equals gold on 2;
- the silent output equals gold on 2.

All eight are legitimate: they are earlier engine states that agree with Stan. But 4p could not see any of them.

**v4's rule 4p.** For every gold verse it rebuilds every break set the record can give and compares each one with that
stage's own source:

| Set from the record | Compared with |
|---|---|
| the input | the v4-assembled file |
| each replay prefix | the replay of the steps before it |
| the kept seam_sim set, oral and silent | seam_sim's band files in the build's `td` |
| the final oral set | v5-pregold |
| the final silent set | the silent band after the publish steps |

- Sets are compared in alphanumeric units: offsets counted over letters and digits only. Rule 4's `breakset`
  (gold_wall l.221-225) counts every non-space character, punctuation included. 4p converts both sides to letters and
  digits, so the record's offsets, which are counted on seam_sim's own text, compare with the files whatever the
  punctuation.
- Rule 4's opening exemption applies here too (`held_before_opening`, gold_wall l.359). A set the stage already held
  before the chapter's opening is spared and listed, not red.
- **Red:** any set from the record that differs from its own source. A set that equals gold is allowed only where its
  source also equals gold. The eight measured cases then show as "agrees with gold, sourced", one row each in the
  report.
- **Red:** any owner outside the closed list: `input`, `override:<class>`, a seam_sim step name, a publish-step name,
  `pin`, `hold:<lists>`, `stan-override`, `merge`, `dropped`. The list is committed in provenance.py (planned).
- **Closing.** `provenance.close()` asserts `'gold_layer' not in sys.modules` and freezes the record. An append after
  close raises. A planted append is a must-find.
- **The write point, reconciled.** v3 §4 put the write before l.400, and v3 §7 put it in the L1 staged swap. v4 uses
  both:
  - `close()` runs at l.399, after `_ruled(oral, …)` (l.398) and before `import gold_layer` (l.400). It serialises
    the record into `td`.
  - The L1 staged swap (l.414-428) moves that file into `data/provenance/` together with the two editions.
  - A dry run returns at l.413. Its record stays in `td`, marked `dry`, and is copied out only with `--keep`.
- **Fixtures:**
  - a planted input entry carrying a gold verse's gold set where v4-assembled differs is red;
  - a planted silent entry carrying gold's set where the silent band differs is red;
  - v3's planted oral fixture stays.
- **No record, or a dry one.**
  - Until the first provenance build commits `data/provenance/`, 4p prints "no record" and passes.
  - Once a record is committed, a missing file is red.
  - A committed record marked `dry` is red.

## A5. The record mode is named for what it is (replaces v3 §5, item 13's mode)

`--dry-run --no-holds --no-pins` still leaves many protections on:
- PAIR_HELD, M119_HELD, DASH_HELD and STAN_OV inside seam_sim;
- the steps' own pin and override reads (w212b, w215, w225, a79, series_groups, set_expressions, w222_reach,
  w240_reach);
- the steps' own hold lists;
- the 288 overrides.json entries at the generator.

**v4 takes the narrower of the two routes atu-method offered.**
- **Renamed honestly.** The mode is `holds-and-pins-off`, not "raw engine". Its record header lists the protections
  that stay on.
- **Every skip is recorded.** Each step that skips a verse because a protection list holds it writes
  `skip:protected:<list>` for that verse. This covers seam_sim's four lists and each publish step's own reads named
  above. The overrides.json breaks are already visible as `override:<class>` (A9). So in this mode a step that skipped
  a verse can no longer be read as "no site".
- **Calibration.** For each named step, one protected verse is drawn from the step's own list in the run, and it
  carries that step's `skip:protected:` entry. The code names no verse.
- **One shared off-switch** (build plan l.57) is not in this design. It stays a later design of its own.

The gold-study trace (a) is ready for re-check on this basis. The record serves TF 1.1 once A1-A4, A6 and A7 clear.

## A6. The W17X select records its caps where it reads them (replaces v3 §5, item 11)

A vetoed offset is never stamped again: l.8923 tests `not in W17X_VETO` before l.8925 adds to W17X_SEEN. So the kept
round cannot supply the cap, and v3's reading was wrong.

**v4:**
- **The select entry.** As each offset enters `new` at l.12719-12720, the settle records:
  - the offset;
  - the cap, from the W17X_SEEN tuple the engine read;
  - which test fired: `cap` (`_w17x_words(ln) > cap`) or `W102_SYL` (`line_syllables(…) > W102_SYL`);
  - `from_kept`: whether the stamp came from the kept branch.
- **`from_kept`.** Each stamp at l.8925 (and the other W17X_SEEN adds) also writes a `weighed:w17x` gap entry on the
  stamping call's carrier. `from_kept` is true when the kept layout's `Laid` carries that entry. A stamp made only in a
  discarded branch shows `from_kept = false`, which the settle set's audit can then read.

## A7. The subprocess hand-off (amends v3 §7)

seam_sim runs as a subprocess (publish_edition l.224: `subprocess.run([sys.executable, …seam_sim.py, td], …)`).

**v4:**
- **The file.** seam_sim writes provenance-seam.json (planned) in the build's temporary folder: both bands' kept records, and a header with the count of
  (verse, band) iterations of the main loop (l.25573).
- **The read-back.** provenance.py reads that file after the subprocess returns (publish_edition l.226-229), before
  `apply_pins` (l.230).
- **The gate.** The record's verse-band count equals the header's count, and equals the verse count of the oral and
  silent band files times the two bands. A mismatch stops the build.

## A8-A12. Conditions on approval, adopted

8. **SPLIT_DROPS.** `dropped:split-drops` goes on the carrier each time a chosen break cannot be taken
   (`_simulate_once` l.15211-15214), before the de-duplication check at l.15212. That check guards only the global
   SPLIT_DROPS list, which re-layout rounds would otherwise repeat; the lens counted 28 carrier events against 4 global
   rows.
9. **overrides.json breaks.** They are owned by `override:<class>`, with override_provenance.py's classes, not by
   `input`. seam_sim already treats them as a protection (`_guard_protections`, l.12347).
10. **The split_line returns named in full:**
    - **The aside close (l.10998).** It gives the gap at `e` a second verdict, `taken:aside-close`, after the right
      child's entry. By A2's same-span order, the later one wins.
    - **The whole returns** at l.10830 (`no-seam`) and l.10950 (`whole:threshold`) carry the entries their own loop
      wrote before returning.
    - **The backtracks.** At l.10976 and l.10994, the children computed at l.10968-10969 are thrown away. Their entries
      are named as dropped trials (`trial:dropped`), kept out of the verdict rule, and never persisted as owners.
    - **Persistence** runs only in the main loop at l.25573. The `--anchors` tuning path at l.25560 keeps it off.
11. **"Held verse" in the C9 gate** means what `hold_drift` returns. `hold_drift` adds a key only when it restores it,
    skipping pinned and m140-released keys (publish_steps l.235-239).
    - 711 restored holds sit on more than one list, so the return becomes `{key: [lists]}` (v3 §1).
    - The current callers only iterate, join or take a set of the return, so a dict works for all of them: publish_edition
      l.239 (`", ".join(…)`), gate_d_publish_probe l.35 (`set(…)`), publish_reach l.35, misfire_switch_reach l.60 and
      train_reach l.29.
12. **Privacy** (replaces v3 §3's correction and v3 §6's named must-find).
    - v3 l.121 said the committed text "names no verse as pinned or held". That was false: v3 named a verse that is in the
      public final-pins.json. v4's text and code name no verse on a pin, hold or override list.
    - Every must-find that needs such a verse draws it from the run's returns. v3 §6's named must-find becomes
      A3's m105 must-find, drawn from the run.
    - The settle set stays asserted by count and hash (v3 §3). The 15 verses and 17 breaks are re-measured at the build
      commit, and the new count and hash go to the lenses before the gate is set.

## Calibration added by v4 (adds to v3 §6)

- A1: `whole:oc-min` on each candidate seam inside a literal part (from the run).
- A2: a break taken at depth 1 or deeper has the child's verdict, and the parent's entry is superseded (from the run).
- A3: the tag table is complete over the run, and the m105 must-find (from the run).
- A4: the planted input and silent fixtures are red, and a planted append after close raises.
- A5: each named step's `skip:protected:` entry on a verse drawn from its own list.
- A6: each settle select entry carries offset, cap, test and `from_kept`.
- A7: the hand-off count gate. A planted record missing one verse-band is red.

v3 §6's named must-find is withdrawn (A12).
