# Design: step provenance, the kept branch only (atu-method's option (A)), 2026-12-13

**Status: design only, for atu-method's §7.3 gate (both lenses). Nothing is built before it passes.** atu-method chose (A)
over a global log on 2026-12-13: a log written by every run, trials included, "can't tell two steps apart when both could
explain a break" (the same inference that mislabelled 2,604 of 8,030 gaps in the gold-study trace).

## Consumers (one mechanism; none of them builds its own)

1. **TF 1.1's ledger** (design v5.1 §3): every engine-made break and every row placed in a bucket, `engine-moved` and
   `engine-made-no-row` needing a step as owner. Measured at dfa39e8's code (saved output, private): 31 oral and 2 silent
   engine breaks have no row and no log that names them by offset.
2. **The gold-study trace (a)**, NOT APPROVED for settling a gap by the final span.
3. **m187 v2 §10**: each changed gap classed direct or induced.
4. **atu-method's fault-placement test** (component map §5: "which step made the break?").

## 1. The record

Each entry: `(step, from, to, rule_ids, band)`.

- `step`: the pass's name, from a closed list (§2).
- `from` / `to`: the engine's alnum character offset of the verse (the unit of the TF 1.1 key, `seam_probe.al`). A join is
  `(from=o, to=None)`, a cut `(None, o)`, a move `(o1, o2)` (one break removed and one added by the same call).
- `rule_ids`: for a seam taken by `split_line`, the FW IDs in the reasons `score()` returned, plus the TF 1.1 key; for
  every other pass, the FW IDs the pass declares in one table (`STEP_RULES`), each checked against framework.md's ID list
  at import (an unknown ID refuses, as m187's `tc_current` does).
- `band`.

## 2. Coverage: every layout-changing pass

Receipts (seam_sim.py at 3c443da, Grep this turn):

- input passes, `_input_passes` l.12367-12395: `g1_join`, `inv_cop_join`, `line_end_join`, `lone_end_join`,
  `lineend_prep_join`, `aside_stranded_join`, `comparative_than_join`, `w99_join`, `a34_join` (two calls), `frame_input_join`,
  `w143_join`, `w87b_join`;
- `input_guard_join` (l.12363);
- `move_gen_breaks` (l.11924; off, `SEAM_GEN_MOVE` unset);
- `aictp_join` (l.14121);
- `split_line`'s takes (through `_simulate_once`, l.14128, the rows `added` already carries);
- `m107_split`, `pair_join`, `w84_alike`, `remnant_floor` (l.14135-14136);
- `insomuch_mark` (l.11926);
- `frame_input_join` on the frame veto's out0 (l.12321);
- `_w17x_settle` (l.12260) and `w174_attach` (l.12262).

Each call goes through one wrapper, `_prov(step, before, after, rule_ids)`, which diffs the two layouts' break sets and
writes the entries. A pass not wrapped leaves an unowned change, and the coverage gate below catches it.

**Gate (in the run):** for every verse and band, replaying the kept list on the input's breaks must give the output's
breaks exactly. An output break with no owner, an input break gone with no remover, or two owners of one break each fail
the run. The ledger already shows the failure is real: deleting one saved row in 1 Ne 1:1 exposes an unowned break.

## 3. Riding with the layout: two carriers, one recommended

The kept branch's list must survive branch selection, and only it. The branch points (receipts): W87B l.12277-12295;
FRAME_JOIN's veto l.12296-12326; M119's held re-run l.12334; STAN_OV l.12344; PAIR_SCORE l.12346-12355; R7INF l.12405-12414;
the W17X settle l.12243 / l.12260; the guard trials (`guard_trial` l.11929, discarded by construction).

**(i) A third return value**, threaded as `added` is. Every two-value unpack of `simulate`, `_simulate_fj`,
`_simulate_inner`, `_layout_tail`, `_simulate_all`, `_simulate_r7` changes:

- seam_sim internals: l.11925, 11939, 12300, 12304, 12350, 12353, 12407, 12412; the run loop l.23948, 23961, 23971;
- calibrations: l.14446, 14466, 14473, 14482, 15990, 16110, 18540, 18543, 18552, 18561, 19994;
- other scripts: anchor_replay.py:51 (whole result), aside_recall.py:29, describe_queue.py:40, fold_regate_trace.py:63,
  w57d_longlines.py:20, w57d_probe.py:16.

Calls that take `[0]` (more than a hundred calibration sites) are unaffected. A missed unpack raises a ValueError at once,
so misses cannot pass silently.

**(ii) Recommended: the list rides on the layout itself.** The layout is a list of lines. `Laid(list)` is a list subclass
whose `.prov` holds the entries. Each branch's `out` carries its own `.prov`, so whichever `(out, added)` a selection
returns brings exactly its own history, with no caller changed. Equality, slicing to plain lists, and JSON output behave
as for a list. The risk is a pass that builds a fresh list and drops `.prov`. Every pass already goes through `_prov`
(§2), which re-attaches it, and the coverage gate fails any verse where a drop loses an owner. Cost: the wrapper, the
subclass, and the `_prov` calls, without touching 25 call sites. The lenses choose; (ii) is recommended because it
cannot desynchronise the history from the layout it describes.

## 4. Output, and identity

A new side file per band in the engine's output folder, step-provenance-oral.json and step-provenance-silent.json (verse → entries). Nothing else
changes. Identity chain against dfa39e8: the band `.txt`, the output folder's summary.json, split-drops.txt and `changed-*.json` are
byte-identical (seeded, `PYTHONHASHSEED=0`), and `publish_edition --dry-run` shows 0 of 15 books differing from v5. The
file is private-safe: offsets, step names and FW IDs only, no text. Whether any of it becomes public is TF 1.1's leak
gate's question, not this design's.

## 5. Calibration, asserted in the run

- **Must-find:** each of the 31 oral and 2 silent breaks that have no row today gets exactly one owner — `m107_split` for
  the "… / and …" member shape (oral only), `lone_end_join` for 2 Ne 28:21's move ("Zion; yea, / Zion" to
  "Zion; / yea, Zion").
- **Must-find, the coverage proof:** Ether 13:10's one-word input move ("and blessed / are they" to "Jerusalem; / and
  blessed are"), which no log names today, is owned by the step that made it.
- **Must-not:** a break made only in a discarded branch (a FRAME_JOIN-off trial whose layout the veto did not keep,
  taken from FJ_VETO_LOG / FRAME_DISPLACED's data) never appears in the kept list.
- **Must-not:** a planted pass that changes a break without the wrapper makes the coverage gate fail on that verse.
- Two seeded runs give byte-identical provenance files.

## 6. Not in this design

The ledger's own gates (TF 1.1), the trace's gap records (gold study), and the direct/induced rule (m187 §10) are each
the consumer's own design. Each reads this file and builds no record of its own.
