# Design note, revision 2: re-weigh input breaks at ruled join-default sites (§7.3 gate before code)

**Revision 1 (782e58f) failed the gate.** The tactical lens failed it and the strategic lens passed it with changes (atu-method, 2026-12-05). The tactical lens built revision 1's pre-pass and ran it on the corpus (atu-method scratchpad `reweigh_tac/`). The 1 Ne 3:5 must-find works there: it joins under W121, with no loop. This revision makes the gate's eleven changes; the item numbers below follow them.

**Why.** atu-method 009daf8, under UNLICENSED_INPUT_BREAK: while input breaks are never re-weighed, a join-default ruling cannot join a break already on the page.

**Correction to revision 1.** Its claim that input breaks are *never* re-weighed was wrong. `g1_join`, `inv_cop_join`, `line_end_join` and `w99_join` already join input lines, and `w99_join` does it as join-then-re-split. This pass is modelled on `w99_join`.

## The pass

**`SEAM_REWEIGH_JD=<tags>`, default empty, enabled per ruling** (item 7): for example `SEAM_REWEIGH_JD=W121` or `SEAM_REWEIGH_JD=W121,W115A`. Each tag has its own reach report and its own gate, so one clearance never ships another's reach.

**Where.** In `_simulate_inner`, with its own `REWEIGH_JOINED` log, beside `w99_join`. Not in `_simulate_once`, which re-runs every R7 / BC round and reads a stale FORBID before l.5848 resets it.

**For each input break *k*, judged once, on its own two lines *Lᵢ*, *Lᵢ₊₁*** (item Q2, per the gate). Join only if all of these hold:
1. **(a) Scope, by exact engine tag** (item 6). The seam on the joined span carries:
   - `join-default: indirect speech joins its frame (w121 (b), …)` (tag W121), or
   - `join-default: a first-person performative frame joins its content (w115 (a))` (tag W115A).

   It never acts on the bare `join-default:` prefix, which also carries w54 frames, fronted *if* and lifted reason joins. The seam must be S-a (FW-KEEP-SCOPE).
   - **Out:** JD_PURPOSE (item 5: FW-KEEP-GOLD, "Until an opener passes, it holds no long line whole". R7's infinitival test is 0.80 against 0.90, finite *that … may / might* rests on 19 calls, and PURPOSE_INFINITIVAL_VS_FINITE is open; re-admitted once an opener passes the gold mark). Also out: w123 (a) (a bare-phrase line is a guard failure, the rest of UNLICENSED_INPUT_BREAK), and w118 until it carries its own tag.
2. **(b) The hold test is `split_line`'s own** (item 2). Lay out the joined line with `split_line`. Keep the join only if `split_line` does not break at *k*. Nothing is re-derived: revision 1's (b) and (c) disagreed with `split_line` in 46 forced cases (Mosiah 12:17, Jacob 5:61, Mosiah 18:26).
3. **(c) The displacement veto** (item 1, the m106 / R7 veto). The verse's breaks with the join must be a **subset** of its breaks without it: a join may remove *k* and nothing else, and it never adds or moves a break. Revision 1 moved or added breaks in 16 verse-bands with the shipped flags and in 43 with W121 / W115A (Alma 7:22 "/ to a sense of your duty"; Mosiah 12:17 "commanded / that").
4. **(d) a51, structurally** (item 3). *Lᵢ* and *Lᵢ₊₁* must lie in one parser sentence, and the seam at *k* must not open a coordinated or paratactic clause with its own subject on a verb of *Lᵢ*. That covers the "; therefore / for / wherefore / nevertheless" clauses the parse hangs on a speech verb: Helaman 7:13 (two sentences), Alma 49:17, 1 Ne 2:11, 2 Ne 32:3, 3 Ne 19:26, Ether 12:25.
5. **(e) The outer bound** (OUTER; W102's syllable count when it ships) on the joined line.
6. **(f) Held verses** (item 8). The pass never acts in:
   - every `data/text-files/v4-editorial/overrides.json` verse (m41: "Until a class is ruled, its overrides stay as they are");
   - every `stan-overrides.json` verse, by name (the 10 vs 8 hand-set entries reconciled first);
   - seam_sim's own `*_HELD` sets.

   DRIFT_HELD (publish only) and the retired w111 entry are dropped from this list.
7. **(g) A run that would merge three or more input lines** goes to review, with published lines kept (Q2).

**To review, not to ship** (item 9): a join whose deciding seam came within one point of the threshold, or any join against a Stan line, goes to the v3/v4 queue with published lines kept (FW-REVIEW, m41).

## The W121 defect found by the lens (item 4): fixed in d963e2a

68 of 86 oral W121 joins sat at a generator "said:" break whose content is direct speech: Alma 11:28 "Is there more than one God?", Enos 1:7 "Lord, how is it done?", Alma 19:29, 3 Ne 24:7 "Wherein shall we return?". `direct_quote` read them as indirect by the a42 in-doubt default.

Under SEAM_W121 / SEAM_W115A, `direct_quote` now tests FW-QUOTE's shift by mood or address **before** the a42 default, for every frame (third-person included):
- a question (inversion, or a wh-word then inversion), a bare imperative, a wish, or an address opening the content lifts;
- the archaic *wherein / wherefore / whereby / whereunto* join the wh-list, and count only with inversion right after;
- calibrated: Alma 11:28 and Enos 1:7 are direct speech under W121, not weighed.

## Calibration (in-script; a failure refuses the run) (item 10)

**Must-find:** under W121, 1 Ne 3:5 "… murmur, saying it is a hard thing which I have required of them;" on one line.

**Must-nots:**
- "never a break the off-run lacks", asserted on every verse the pass touches in the calibration set;
- Helaman 7:13 (two sentences);
- Alma 49:17 (a clause on a speech verb);
- Alma 11:28 and Mosiah 11:20 (direct speech, a structural bar);
- Alma 7:22 (displacement);
- Mosiah 12:17 (displacement and forced);
- Helaman 13:39 (a conjoined content clause, outside Croft's 91%);
- Mosiah 18:10's Stan break "/ that he may pour out his Spirit";
- 3 Ne 24:14 (stan-rule provenance: "said: / It is vain");
- every ANCHORS_SPLIT break, as in-script must-nots (m92 (1)).

Ether 13:20 is dropped as a must-not: it is one input line, so the check was vacuous.

## Reporting

- `REWEIGH_JOINED` is written to the run folder, and pure joins enter `changed-*.json` and `verses_changed` (they are missing today).
- The silent band is reported separately.
- One reach report per tag, with every joined line, its deciding tag and its Skousen count (his lines private), from `reach_decider.py`.

## Order (item 11)

Build and calibrate now, behind the switch. No reach goes to the gate, and nothing ships, before the parse-audit corrections fold in.
