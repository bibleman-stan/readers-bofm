# The two drift holds: engine fixes (2026-12-03)

`publish_edition.py`'s DRIFT_HELD keeps Ether 1:43 and Alma 46:40 at their v5 lines (drift verdict 2ae96b6). atu-method asked for each one's engine fix behind a flag, calibrated, with Skousen raw and excluded. The default output is unchanged (default run vs `base12`: 0 verses in both bands).

## Ether 1:43: `SEAM_REL_END`

**Cause.** The line "And there shall be none greater than the nation which I will raise up unto me of thy seed, upon all the face of the earth" has two S-h seams: before *of thy seed*, inside the relative, and before *upon all the face*, where the relative ends. Both score rank 0, score 1. The tie goes to the more balanced split, which is the one inside the relative.

**Fix.** When a line offers a licensed seam right after a relative clause ends, a seam inside that relative drops below every seam of its rank. Rank still comes first, so a clause seam is never passed over. One step is added to the selection key in `split_line`; the helper is `_rel_pos`.

**Calibration** (asserted):
- Ether 1:43 breaks after the relative, in both bands.
- 1 Ne 11:25 keeps "which led to the fountain of living waters, / or to the tree of life": the relative runs to the line's end, so there is no end seam to lose to.

| band | verses | breaks | Skousen raw | excluded |
|---|---|---|---|---|
| oral | 4 | +3 / −3 | 4 toward / 0 away | 4 / 0 |
| silent | 8 | +7 / −6 | 10 / 1 | 10 / 1 |

The changes:
- **Ether 1:43** (both bands): "… unto me of thy seed, / upon all the face of the earth." This matches the published line.
- **Mormon 3:14** (both bands): "by our Lord and Savior / Jesus Christ," becomes "… Savior Jesus Christ, / that they would go up". This repairs a name cut in two.
- **Alma 6:8** (both bands): "the church which was established / in the valley of Gideon," is joined.
- **Mosiah 2:20:**
  - oral: "and has kept and preserved you, / and has caused …".
  - silent: "to that God who has created you, and has kept and preserved you," is joined. This is the one Skousen away.
- **Silent only:**
  - Mosiah 29:25: "which are correct, / and which were given them".
  - Alma 11:44: "which is one Eternal God, / to be judged".
  - Alma 62:42: "until they were sufficiently strong, / he returned".
  - Mosiah 10:12: "a blood-thirsty people, / believing in the tradition of their fathers, which is this--Believing …". This new line is **27 words**, past 25: the break moves to a seam inside the dash-joined token "this--Believing", which the layout cannot split without `SEAM_DASH_SPLIT`.

**Corrected after atu-method's audit (2026-12-03).** `_rel_pos` counted the seam right before a relative's *which* as inside the relative, because the relative's span opens on its comma. Now fixed, with a calibration on Alma 11:44's ", / which is one Eternal God". After the fix:
- **Oral:** unchanged, 4 verses. **Cleared.** Ether 1:43 is byte-identical to v5.
- **Silent:** 6 verses. Mosiah 10:12 and Alma 11:44 no longer change. **Silent Mosiah 2:20 is held**: its join comes from a misparse.
- **Mormon 3:14 is not a repair.** "Savior Jesus Christ" rejoins, but the break still cuts *sworn* from its content clause: an a61 parse case.
- Ether 1:43's DRIFT_HELD is released in the same change that turns `SEAM_REL_END` on for the publish run. All four oral verses are on Stan's sheet.

## Alma 46:40: a misparse, then a missing seam

**Diagnosis.** The 60-word line is the parse first.
- In the live parse (a61 round 2, d1061a7), the elliptical "but not so much so with fevers" hangs as an adverb (*so*, advmod) on *frequent*. So the line offers no conjunct seam at "--but".
- Both round-2 readers noted this and left it unchanged:
  - Reader A: "the elliptical clause itself (28) would better be conj of 19 rather than advmod".
  - Reader B: *which … were very frequent* refers to *fevers*, not *some*.

Three things stand in the way, in order:

1. **Parse (a61 round 3).** Proposed overlay: `drift-hold-fixes-2026-12-03/a61-r3-alma-46-40-proposed.json`.
   - *so* (28) becomes conj of *frequent* (19): reader A.
   - *frequent* (19) becomes acl:relcl of *fevers* (8): reader B.
   - Read through `SEAM_L2_OVERLAY`, so nothing enters the live parse. Three variants (A alone; A + B; *so* as conj of the main verb + B) give the same lines. It goes to the two line-blind readers as round 3 before anything is applied.
   - With it, the "--but" seam is the line's best (S-b, rank 1, score 2) and split_line takes it.
2. **The dash.** The chosen break falls inside the token "land--but". The layout drops it (a SPLIT_DROP) unless `SEAM_DASH_SPLIT` is on. That switch is on Stan's review sheet.
3. **An S-h seam on an elliptical conjunct: `SEAM_ELLIPSIS`.** S-h opens only before an adjunct on a predicate, and the remnant's head *so* is an adverb. The fix: a conjunct whose partner is a predicate stands in for its elided predicate (UD's promotion), so an adjunct on it is on a predicate. Nouns and pronouns are excluded.
   - In the default parse it opens S-h in 25 verses: mostly a second adjective sharing one copula, such as 1 Ne 14:23 "most precious and easy / to the understanding". **It takes none of them: 0 verses change in either band.**
   - Calibration (asserted): it opens S-h at 1 Ne 14:23 and opens nothing at Mosiah 3:19 "full / of love" (*full* is a conjunct of *child*, which is no predicate).

With all three, both bands lay the verse out as:

    And there were some who died with fevers, which at some seasons of the year were very frequent in the land--
    but not so much so with fevers,
    because of the excellent qualities of the many plants and roots which God had prepared to remove the cause of diseases, to which men were subject by the nature of the climate--

v5 has two lines, broken before *because of*. The third line is still **31 words**. Its two remaining seams are relatives the engine leaves undecided (v4: "the words cannot tell"), and *and roots* is barred (a shared determiner). Releasing the hold needs one of two things: a v4 describe / identify call on one of those relatives, or the hold kept for that line alone.

## Release

- **Ether 1:43:** `SEAM_REL_END` passes on its own. Its hold can go once the lenses clear it.
- **Alma 46:40:** needs round 3's readers, Stan's dash decision, `SEAM_ELLIPSIS`, and then still the 31-word tail. Keep the hold.

Reproduce: `SEAM_REL_END=1 seam_sim.py <out>`; `SEAM_ELLIPSIS=1 seam_sim.py <out>`; the Alma 46:40 layout with `SEAM_L2_OVERLAY=<the proposed json> SEAM_DASH_SPLIT=1 SEAM_ELLIPSIS=1`.
