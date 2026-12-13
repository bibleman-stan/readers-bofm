# Design: theory switches, one per thesis claim (m187 (a)), 2026-12-13

**Status: design only. It goes through atu-method's §7.3 audit gate before any code is written.** Stan ruled m187 (a) on
2026-12-13 ("m287 a", then "I meant 187", in the atu-method session; logged at atu-method ec18e55). This note covers the
mechanism only. The per-claim rule lists stay empty until the wiki's w58 audit of its kind list sends a corrected TSV
(atu-method, 2026-12-13). Stan confirms the switch list itself under w309, so it is built to the wiki's current list and
treated as revisable.

## What a theory switch is

A rule is one of five kinds in the wiki's list (`atu-nlp-wiki/admin/kind-sort/`): F fixed ground, T theory switch,
P preference, S sized value, X not a break rule. A **T** rule is a choice the thesis makes where the evidence is open, and
both layouts can be built and witnessed. The switch belongs to the **claim**, not to the rule: TC1 Openings, TC2 Trailing
clauses, TC3 Complements, TC4 Phrases, TC5 Members, TC6 Relatives, TC7 Cues. Flipping a claim flips every rule under it,
so a side-by-side build tests the claim and not one rule at a time.

The three kinds of setting stay apart (atu-method's component map, m187):

| setting | what it is | lifetime |
|---|---|---|
| **rollout flag** (`flags` in edition-flags.json) | ships a built change in small steps | retired to a constant once shipped (m185 (3)), unless it carries a T rule |
| **theory switch** (new `theory` block) | the value of a thesis claim | permanent; its value changes only by ruling |
| **sized value** (constants in seam_sim) | a number fitted to a witness | refitted, never switched |

## 1. Where the list lives

A new top-level block in `5-machinery/scripts/edition-flags.json`, beside `flags`, `holds` and `retired`:

```json
"theory": {
  "TC1": {"claim": "Openings: a fronted setting, frame or adverbial clause awaits its main clause (w254)",
          "value": "current",
          "values": {"current": "<the canon as ruled today>", "alternate": "<the other layout the claim allows>"},
          "rules": [],
          "flags": []},
  "...": {}
}
```

- `value` is `current` for all seven: the default build is today's canon, unchanged.
- `values` names both settings in words. The wiki states each alternate precisely with the audited list. Example from
  atu-method: TC1 `alternate` = fronted frames and openings take their own line.
- `rules` lists FW IDs, matched by ID only (never by framework line, since lines drift). It stays empty until the audited TSV arrives.
- `flags` lists the SEAM_ rollout flags whose code carries one of the claim's rules. Also empty until then. The table is
  produced by a calibrated script that reads each flag's own definition comment against the TSV, not by hand. Its
  must-finds: SEAM_W176_TWO_FRAMES → TC1, SEAM_W172 → TC2, SEAM_W171 → TC5 (FW-GOAL-PAIR). Its must-not:
  SEAM_REL_WHICHNOUN → none.
- A rollout flag whose rule is T is labelled with its TC (for example SEAM_A1_REL → TC6), so m185 (3) never retires it as
  a plain rollout flag.

## 2. How one TC setting flips its rules

**Loader.** `edition_flags.py` gains `theory()`, returning `{TC: value}` from the file. An environment variable
`ATU_TC1=alternate` overrides it for a measurement. It deliberately carries no `SEAM_` prefix, so it is not confused with
a rollout flag. `publish_edition.py` already refuses environment overrides of shipped flags and any unshipped `SEAM_`
variable (l.424-427). It gains the same refusal for any `ATU_TC*` that differs from the file, except under `--dry-run`.

**In seam_sim.** One helper, `tc_current(fw_id)`, is true when the rule's claim is at `current`. It finds the claim by
looking the FW ID up in the `theory` block's `rules`. An ID that is in no claim is F/P/S, and the helper is always true for it. Each
code site that carries a T rule is gated on that rule's own ID:

- **a bar or a join-default** (the rule holds a line together): applied only when `tc_current(id)`. Under `alternate`,
  the seam goes back to what the grammar types it as (S-a takes its default break, an S-d seam is licensed).
- **a release or a weight toward a break**: applied only when `tc_current(id)`. Under `alternate`, the site keeps the
  bar or the join the release overrode.
- **a site whose alternate is neither of those**: it gets an explicit alternate branch, written to the wiki's stated
  alternate. It is listed in the gate as new behaviour, not a removal.

The engine's bar and reason tags already carry FW IDs (m185 (2) C, b22df7c). The audit can check each gated site against
its tag mechanically: a site gated on an ID its own tag does not name is a finding.

**Rollout flags that carry a T rule.** The effective switch is `rollout AND tc_current(id)`. An unshipped flag stays
off whatever the claim's value. A shipped one follows its claim. Flags already retired to a constant whose rule is T
(for example SEAM_M119 and SEAM_FRAME_JOIN, if the audited list keeps their rules T): the constant becomes
`tc_current(id)`. This is the only way those retired rules become switchable again, and it is identity at `current`.

**A flag carrying more than one rule** (SEAM_LEST_FEAR carries a T and an F rule): each branch is gated on its own ID,
never the flag as a whole. A flag whose branches cannot be separated is reported and stays a plain rollout flag until
it is split.

**In the ruled publish steps.** `publish_edition.py` runs each step when its flag is shipped or retired (l.469-568).
It gains the claim check: a step whose rule is T runs only when its claim is at `current`. The steps are w215, w222,
w225, w212, w238, a79, w231, w240, w218 and series groups. Under `alternate` the step does not run, and the layout the
engine laid out stands. A step whose alternate is something other than not running gets its own alternate mode, as in
the engine.

**Calibrations and anchors.** Every calibration asserts the canon, so it asserts `current`. In an alternate build, the
calibrations of rules under a flipped claim do not run. Each one prints "not run: TCn alternate", and the build says
so in its summary, as SEAM_REACH_MODE does today. A calibration of a rule under an unflipped claim still runs and
still refuses. The m185 (1) anchor replay does the same: anchors whose rule sits under a flipped claim are reported, not
refused, and the rest still gate.

## 3. Building an edition both ways

`publish_edition.py --dry-run --theory TC1=alternate --keep <folder>` (several claims may be given). It refuses
without `--dry-run`, so an alternate edition can never be published by accident. The output folder holds:

- the full chain output, as a dry run writes today;
- the raw engine layout before pins, holds and Stan's overrides. Pins re-impose Stan's lines and would hide the claim's
  effect, so the comparison needs the layout before they apply as well as after;
- a manifest: each claim's value, the git HEAD, and SHA-256 hashes of the engine, the publish steps and
  edition-flags.json at the start and end of the run.

A compare script reads two such folders and writes a side-by-side per moved verse: current lines, alternate lines and
v5. It gives counts per claim and per band. Its output goes to the private reviews folder (it is evidence). The verses are
public text, so a list of moved verse keys may be committed. This is what a witness study (w29's new gold) reads.

**Identity gate, required before the mechanism ships:** all seven claims at `current` must be byte-identical to the
current build (0 of 15 files differing from v5, the anchors green, the calibrations unchanged). That is the build-side proof
that adding the switches changed nothing.

**Calibration of the mechanism itself, in the script:**

- *Must-find:* TC1 `alternate` moves 1 Ne 4:20 "And after I had done this, / I went forth" (a fronted temporal clause
  that joins its main clause today: framework FW-KEEP-JD, w106 (f)).
- *Must-not:* a verse with no fronted opening must not move under TC1 `alternate`.
- *Must-not:* `--theory` without `--dry-run` refuses.

## 4. The default

Every claim is `current`: the canon as ruled today. A claim's published value changes only by a ruling. The wiki
proposes, Stan rules, and the file's `value` changes in a commit that names the ruling. The publish refuses any other
source of a change.

## 5. Flags that fold into a claim

The table (flag → FW ID → kind → TC) is produced by the calibrated script once the audited TSV arrives. What is known
today, from atu-method's check of 2026-12-13:

| flag | rule | TC |
|---|---|---|
| SEAM_W172 | FW-AS-IF (w172, w173) | TC2 |
| SEAM_W171 | FW-GOAL-PAIR (w171 (1)(d)); its ~10-word give-way is an S value inside it | TC5 |
| SEAM_W176_TWO_FRAMES | FW-W176 | TC1 |
| SEAM_FJ_VETO_FRAME_ONLY | FW-KEEP-JD | TC1 |
| SEAM_LEST_FEAR | FW-THAT-CONTENT (T) + FW-BAR-COMP (F) | TC3, per branch |
| SEAM_COP_OUTSIDE | a test repair inside FW-W285 | TC2 |
| SEAM_A1_REL (not built; rollout flag) | FW-REL-WEIGHT (w87 (b)), FW-REL-OPEN (w256), FW-SEAM-SA's note | TC6 |

Retired with atu-method's check (shipped values now constants; F/S rules): SEAM_REL_WHICHNOUN (FW-WHICH-NOUN),
SEAM_SA_NEAR_EDGE (FW-SEAM-SA, FW-RBAR-FLOOR).

**Folding.** A shipped rollout flag that carries a T rule folds into its claim once its code site reads `tc_current(id)`
and the identity gate passes. Its environment flag is then deleted, and it moves to `retired` with its TC named. Its
rule stays switchable through the claim. Until then it is kept (m187 (a)). No new per-rule theory flag is built.

## 6. Open, for the gate

- Each claim's alternate in words, from the wiki, before any alternate branch is coded.
- Whether a site whose alternate is "no rule" may simply skip, or whether every T site needs a written alternate (the
  default above is skip, and write a branch only where skipping is not the claim's alternate).
- Whether the m185 (1) anchor replay should report or refuse when a flipped claim moves an anchor (proposed: report).
- The sw.js and site build are untouched: alternate builds never leave the dry-run folder.
