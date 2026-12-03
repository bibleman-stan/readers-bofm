# m115 (a): C2 on the Book of Mormon - the PROPOSED parse overlay (2026-12-03)

**Status: proposed, not applied.** Nothing here enters v0-cache or the edition until atu-method's two-lens audit (over-merge + atomicity) passes, and Stan sees the line changes.

**The run.**
- C2 passed the held-out gate in the m115 re-test (fixed : (broke + churn) 181 : 39, agreement 86%).
- It was asked of the edition's own parse: v0-cache-conllu plus the a61 overlay, as `seam_sim.py` reads it.
- 3,011 questions; 168 calls of 18 + 2 calibration; Sonnet + Opus, 336 runs; all answer files checked against their batch ids.
- Calibration was missed in 0 of Opus's calls and 8 of Sonnet's. Those calls are not counted (144 questions).

**Outcome:**
- both readers agree with the parse: 1,729;
- disagree or unsure: 453;
- **agreed change: 685**.

**Tree-validity gate** (`overlay_validity.py`, a61's gate): **678 pass.** 7 are refused because they would form a cycle or a second root: 2 Ne 29:9 *suppose*, Alma 36:18 *encircled*, Alma 27:7 *go*, Mosiah 15:11 *believed*, 3 Ne 16:8 *scattered*, 3 Ne 16:10 *reject*, Morm 7:10 *baptized*.

**Files:**
- `proposed-overlay.json`: the 678, in the a61 overlay's shape. Each entry keeps the parse's old head (`was`) and its question id.
- `parse-diff.md`: per verb, the parse's head against the readers' head.
- `line-diff.md`: `seam_sim.py` with the overlay (`SEAM_L2_OVERLAY`) against the shipped edition. **94 verses change: 41 pure removals, 53 move or add a break.** The simulation's calibration passed with the overlay applied.

**Reproduce:** `lever2_trial.py bofm` / `overlay-bofm` (db0a7e4); `overlay_validity.py`; `SEAM_L2_OVERLAY=<overlay> seam_sim.py <out>`; `layout_diff.py`, `removal_check.py`.
