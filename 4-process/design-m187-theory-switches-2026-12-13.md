# Design: theory switches, one per thesis claim (m187 (a)), 2026-12-13, v2

**Status: design v2, passed atu-method's §7.3 gate on 2026-12-13 (an LLM gate, delegated; not Stan's approval). Order
of work: TF 1.1's three gates first; then the inventory, one claim at a time from TC1, with its tagging commits
(script-only, no line moves, identity chain against dfa39e8); then the mechanism code through the built-code gate
(identity at all-current against dfa39e8, its own must-finds / must-nots, atu-method's check); then each claim's
alternate branch set through both lenses before its first alternate build. TC5 (a)/(b) wait for w310 / w305.** Stan ruled
m187 (a) on 2026-12-13 ("m287 a", then "I meant 187", in the atu-method session; logged at atu-method ec18e55). v1
(acc201f) was NOT APPROVED by both lenses; atu-method listed 14 points, and each is answered below under its number
(§n ↔ point n). The shape v1 had stands: one switch per claim, alternates in dry runs only, an identity gate, a manifest.

Sources, all fixed by commit:

- **Kind list:** atu-nlp-wiki `admin/kind-sort/kinds-2026-12-13.tsv` at c6b1fe4 — the committed blob is 25,762 bytes,
  SHA-256 `9463fa6f0606acb0935b9b6992e92799be205b85ae641506509fbd734adb8e59` (read with `git cat-file blob`, byte-exact).
  193 rows: F 34, D 6, T 50, P 63, S 8, X 32, with a `fw_line` column (the framework line, located when the wiki built the
  list; membership is still matched by ID only, since lines drift). (The 13552e3 list, 189 rows, hashed b60247a1…, is
  superseded.)
- **Alternates:** switch-alternates.md in atu-nlp-wiki's admin/kind-sort folder at c6b1fe4, audited (w58) and corrected. It
  settles: alternates are stated per subclass, with a pull direction for every T rule; rules that already lean to the
  alternate (FW-W176, FW-W215, FW-W293, FW-OPENING-END under TC1, and the like under the others) are **kept** in the
  alternate, never reversed; FW-COMPLETE is split (the definition D; its application to settings T under TC1; its
  direct-speech sentence, FW:380, T under TC3); FW-ACT is split (its clause-seam half T under TC2; m88's carry-over split
  between TC2 and TC6; the rest P); FW-MOT-D3 stays P whole; TC2 is renamed "Clause ends". **TC5 (a) and (b) collide
  with D** (FW-COMPLETE, FW-SEAM-SG-RETIRED) and are not buildable until that collision is ruled (w310, with w305).
- **Identity baseline:** dfa39e8 (the nine-flag retirement), measured: `publish_edition --dry-run --keep` gave anchors
  8 replayed / 0 red, parity identical (19,643 → 24,883 lines), ruled cases 0 failing, 0 of 15 books differing from v5,
  with the hashes of seam_sim, seam_probe, publish_edition, edition-flags.json and w215.py identical at start and end.

## 0. Terms

A rule is one of six kinds in the wiki's list: F fixed ground, D definition, T theory, P preference, S sized value, X not
a break rule. A **T** rule is a choice the thesis makes where the evidence is open. The switch belongs to the **claim**:
TC1 Openings, TC2 Clause ends, TC3 Complements, TC4 Phrases, TC5 Members of a period, TC6 Relatives, TC7 Cues.

| setting | what it is | lifetime |
|---|---|---|
| **rollout flag** (`flags` in edition-flags.json) | ships a built change in small steps | retired to a constant once shipped (m185 (3)), unless it carries a T rule |
| **theory switch** (`theory` block) | the value of a thesis claim | permanent; its value changes only by ruling |
| **sized value** (constants in seam_sim) | a number fitted to a witness | refitted, never switched |

**Precedence (the wiki's order of evaluation, for every build):** F bars and D definitions first; then TC1, TC3, TC5,
TC6 and TC4 at their own sites, each by its own rule or by handing the site to TC2's default where its rule says so; then
TC2's default at every clause seam left; TC7 activates within whatever seams are licensed by then. Each alternate is
defined one claim at a time, the other six at `current`.

**Sites that move with TC2.** TC1 (e) (the break between two coordinated frames, w176, FW:323), TC1 (f) (the fronted
absolute, w293, FW:310) and TC3 (b) and (c) (a change of mood, FW:444) take their breaks *through* TC2's default. So a
TC2 `alternate` build moves them too. They are TC2's direct sites in that build — the inventory (§1) tags each with both
its own claim and "via TC2" — and a build that also flips TC1 or TC3 is an interaction run (§10).

## 1. Site inventory first (point 1)

No claim's alternate is built until **every site of that claim** is inventoried and tagged. atu-method measured that 30
of the 46 T IDs appear nowhere in seam_sim.py or publish_edition.py, and that only about a third of reason tags carry an FW
ID (both measured on the 13552e3 list); the flag map (below) finds an own rule by ID for 71 of 261 SEAM_ flags. Rule IDs alone do not find the sites.

**The inventory script** (read-only, one claim at a time) keys each site three ways — FW ID, w/m ruling number, SEAM_
flag — over seam_sim.py, seam_probe.py, publish_edition.py and every ruled step script it runs (l.455-574: w214, w174,
w218, series groups, w222, w225, w212, w215, w211, w205, w208, w238, a79, w231, w240). A site is a code location that
bars, joins, weighs, releases or retypes. Each row: file:line, the IDs it names, the subclass of the claim it serves
(from switch-alternates.md), its pull (toward current / toward alternate / neutral), and whether skipping it gives the
alternate. Its calibration: the known TC1 sites must all be found (FW-KEEP-JD's join-default, w176's two-frame cut, the
phrase-frame join at seam_sim ~l.8507 tagged w54 only, the w215 step), and a site of another claim must not be listed.

**Gate:** a claim's alternate may be built only when its inventory has no untagged site. Untagged sites are tagged
(their reason strings gain the FW ID) in a script-only commit that moves no line, before any gating.

The flag map that feeds it (flag_tc_map.py, in the private reviews folder m185-a1-2026-12-13, run on the c6b1fe4 blob above): 261 flags — 143
retired, 109 unshipped, 9 shipped; 31 carry a T rule; shipped with a T rule: SEAM_W172 (TC2), SEAM_W176_TWO_FRAMES
(TC1), SEAM_W215_STACKED (TC1); three flags span two claims (SEAM_REASON_JD_INNER, SEAM_SA_DEFAULT_KEEP,
SEAM_SHORT_QUOTE_FRAME_JOIN) and are gated per site (§2). Membership is by
rule ID only; a flag whose own rule is not found is "unmapped", never guessed.

## 2. tc_current, and sites that name several rules (point 2)

`tc_current(fw_id)` returns whether that rule's claim is at `current`. It **refuses** (raises, the build stops) on an ID
that is not in framework.md's ID list, and on an ID that is not in the pinned kind list. An F, D, P, S or X ID returns
true. A site that names several IDs declares how they combine:

- `tc_any(ids)` — independent grounds: the site acts while any of its T rules is at `current`;
- `tc_all(ids)` — conjunctive: it acts only while all are.

A site gated on one ID while its own reason tag names several is a **finding** the audit lists (the tags already carry
FW IDs where m185 (2) C put them, b22df7c). Retired multi-rule constants (FRAME_JOIN, M119 and their like) are gated
**per site**, each site on its own IDs; the constant is never flipped whole. The lens probe that shows why: FRAME_JOIN
off moves 1 Ne 4:20 for reasons beyond its −2.

## 3. Alternates: explicit branches where skipping is not the alternate (point 3)

The alternate of each claim is the wiki's per-subclass table, applied with the pull directions: a rule that pulls toward
`current` is gated off under `alternate`; a rule that already pulls toward the alternate is **kept**. Where gating off
does not produce the stated alternate, the site gets an **explicit alternate branch**, written to the wiki's words and
listed in the gate as new behaviour. TC1 needs at least these (from switch-alternates.md):

- (b) a phrase frame with a dependent of its own takes its seam by default (the phrase-frame join at seam_sim ~l.8507,
  tagged w54 only, is the current-side site);
- (c) past the outer bound, the frame seam is open to the forced split like any licensed seam, and the split takes its
  best seam by weight (w102 (1), (5)) — the FW-SIZE-OUTER sites: outer_open's rule (3) and the frame-join v2 past-bound
  branch;
- (d) after *it came to pass*, the circumstance takes its own line: a *when / after / if* clause at any length, and a
  *reign of* date as w214 (a) had it. The dormant w214 step is a narrower ruled form (its six-syllable floor), so it is
  not the alternate's code; the branch is written to the wiki's words;
- (e) each of two coordinated frames takes its own line, the break before the main clause included.

FW-MOT-D3 stays P whole (the corrected alternates): no D3 point moves to a frame seam under either value, so TC1 does
not gate it. **TC5 (a) and (b) are not built** until the D collision is ruled (w310 / w305); TC5's inventory still runs.

The other claims' explicit branches come out of their inventories (§1) and are listed per claim before that claim's
build. The alternate of a claim is built and judged only after its own inventory gate.

## 4. Calibration state (point 4)

atu-method counted 53 globals hard-restored to True inside calibrations (37 of them retired constants) and 27 calibration
blocks guarded by flags of more than one claim. In an alternate build that would put the canon back mid-run. So:

- **Snapshot** every T-gated global before the calibrations run; assert each equals its `tc` value after them, and again
  at the end of layout. A mismatch refuses the build.
- **Saved-value restores:** every `X = True` restore inside a calibration becomes `X = saved_X`.
- **Skip by declared claims, never by a runtime global:** each calibration block declares the FW IDs it asserts; it is
  skipped exactly when one of those IDs' claims is at `alternate`. A block skipped while all its claims are `current` is a
  refusal.
- Each skipped block prints `not run: TCn alternate (<block>)`, and the build prints the count. SEAM_REACH_MODE's
  catch-all is not reused.

## 5. The compare layout (point 5)

The side-by-side compares **the engine plus the ruled steps, with pins, holds, Stan's overrides (stan-overrides.json, 8
verses) and held literals off**, through ONE shared off-switch in publish_edition. The gold study needs the same switch;
one is built, not two. A **with-holds** variant runs both sides with the current build's review-held.txt.

Counts are reported in separate columns, never pooled:

| column | what | use |
|---|---|---|
| unpinned, unheld | verses no pin or hold touches | evidence |
| pinned after w254 | pins set since w254 | diagnostic only, never evidence |
| pinned before w254 | older pins | test cases |
| overrides / held literals | Stan's overrides, held-lines literals | excluded, counted |

## 6. Blindness (point 6)

The compare reads the gold-study split labels (w303 / w304):

- test chapters before their one scoring: aggregates only — no per-verse output, no v5 or gold column;
- a chapter shown to Stan verse by verse is marked **exposed**, and the test draw skips it from then on;
- Stan sees current and alternate unlabelled, in random order, v5 withheld;
- claim values are compared on dev chapters and Skousen's check half only; the score record carries the full theory
  vector (all seven values);
- the w292 wall validator covers the `--keep` folder too. It is not built yet: the gold-study build owes it ("The wall
  validator scans the repo root and the validators folder too, catches v5 readers on the calibration side, and carries
  its own must-find / must-not", atu-method/2-evidence/gold-study-build-plan-2026-12-13.md l.53). It is ONE validator,
  built once by whichever build comes first, as with the shared off-switch (§5).

## 7. The guard on the switch (point 7)

- **Only one source:** `publish_edition.py --dry-run --theory TC1=alternate`. publish_edition refuses any `ATU_TC*` in its
  own incoming environment, so the command line is the only way in (this is the precedence: the flag, never the
  environment).
- publish_edition then sets `ATU_TC1=alternate` and a fresh **dry-run token** (`ATU_THEORY_TOKEN`, a random nonce also
  written to the manifest) in the environment of the seam_sim and step subprocesses. seam_sim honours `ATU_TC*` only with
  that token present; any `ATU_TC*` without it exits non-zero.
- `--theory` refuses without `--dry-run`, and refuses alongside `--store-holds` or `--fill-holds`.
- Unknown TC names and any value other than `current` / `alternate` refuse.
- A start/end hash mismatch on edition-flags.json (or seam_sim, seam_probe, publish_edition, the step scripts) refuses.

## 8. Membership and values (point 8)

Claim membership is **read from the wiki TSV at the named commit**, never hand-listed in edition-flags.json. The manifest
names the commit and the blob hash; the loader recomputes the hash and refuses on a mismatch. The `theory` block holds
only:

```json
"theory": {
  "kinds": {"repo": "atu-nlp-wiki", "commit": "c6b1fe4", "path": "admin/kind-sort/kinds-2026-12-13.tsv",
            "sha256": "9463fa6f0606acb0935b9b6992e92799be205b85ae641506509fbd734adb8e59"},
  "TC1": {"value": "current", "values": ["current", "alternate"], "ruled_by": null},
  "...": {}
}
```

`values` is exactly `["current", "alternate"]`. A published value other than `current` needs `ruled_by`, a wiki
decision-log row; the publish refuses without one.

## 9. Anchors (point 9)

Each m185 (1) anchor-registry entry gains an explicit `fw` list. An entry with no mapping gates (refuses) in any
alternate build. An entry whose `fw` list spans a flipped and an unflipped claim gates. Entries under a flipped claim
alone are reported, not refused, and the manifest lists every reported entry.

## 10. One claim per build (point 10)

A build flips one claim. A build that flips more is labelled an **interaction run** in its manifest and its output, and
is never read as a claim's evidence. Each changed gap is classed **direct** (a site of the flipped claim acted) or
**induced** (a knock-on: another site moved because the line changed) from the engine's trace, and induced gaps are
reported apart. This depends on the gold-study trace, which is not approved yet; until it is, gaps are reported unclassed
and the build is not evidence.

## 11. Must-finds and must-nots, per subclass, in the script (point 11)

Asserted in the build script before it reports:

- **TC1 must-find, 1 Ne 4:20:** under TC1 `alternate`, FW-KEEP-JD's reason is gone from the seam's trace AND "I went
  forth" opens a line.
- **Must-nots:** an F bar at a fronted opening still holds under TC1 `alternate`; TC2 and TC5 sites do not move under TC1
  `alternate` (a moved one is induced, §10, or a refusal); a gate on an unknown ID refuses; two identical alternate runs
  are byte-identical.
- One must-find and one must-not per subclass of each claim, from its inventory, before that claim's first build.

## 12. Sized values (point 12)

The S values inside a claim were fitted with every claim at `current`. For an alternate's evidence each S value inside it
is either refitted on Skousen's fit half and the dev chapters and judged on the rest, or **declared held** — and then the
report lists every site that held value decides. No S value is fitted or judged on test chapters.

## 13. Leaks (point 13)

The committed list of moved verse keys **excludes**, and gives as counts only: pinned verses (final-pins.json, 408),
held-lines (1,797), edition-flags holds (63), Stan's overrides (8), and every `*-held` list the publish reads
(5-machinery/scripts: 21 `*-held.txt` files and lever2_review/a64-held-for-rules.json). Counts measured 2026-12-13 by
count_excl.py (in the private reviews folder m185-a1-2026-12-13). No per-verse Skousen or Parry column ever, in any file. The list's writer is
calibrated: a known pinned verse is left out, and 1 Ne 4:20 (unpinned, unheld) is kept.

## 14. Nits (point 14)

- The ruled-step block is publish_edition l.455-574.
- Kinds of the steps v1 left without one: **w174** (closing Amen) is FW-RBAR-LONE, **D** (FW-RBAR-LONE's row in the 13552e3 list; at c6b1fe4 its address clause is split off as T under
  TC5). **w214** is dormant (withdrawn by w254); it is a narrower ruled form of TC1 (d)'s alternate and is not that
  alternate's code (§3). **w211**,
  **w205**, **w208** are dormant (withdrawn: w254; w285 (c); w284 (c)) and have no row in the kind list; the wiki is
  asked to give each a kind before any build reads them.

## What is not changed

The default build is every claim at `current`: today's canon, byte-identical to dfa39e8. Alternate builds never leave the
dry-run folder; sw.js and the site build are untouched. No per-rule theory flag is built; a shipped rollout flag that
carries a T rule (W172, W176_TWO_FRAMES, W215_STACKED, W218_SINGLES, SERIES_IN_TWOS, W225_ADVERBIAL) folds into its claim
only after its sites read `tc_current` and the identity gate passes.
