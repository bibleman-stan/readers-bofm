# Overrides and pins against the full engine (2026-12-03)

**Why.** Stan asked: "i thought we had an accumulation of weighted criteria?" atu-method ruled (A) that no override may freeze a verse silently. Every override and pin is checked against what the weighing alone produces, and nothing is dropped or changed without review.

**Method.** `5-machinery/scripts/pin_audit_engine.py`.
- **Engine alone:** the generator with `BOFM_BYPASS_OVERRIDES=1`, then the shipped engine (`seam_sim.py`, current defaults). The repo's generated files were restored afterwards.
- **Compared against:** the shipped lines.
- This replaces `pin_vs_rules.py`, which compared against the old generator rules only.
- Skousen's column is counts only; his lines stay local.

| kind | verses | same: redundant, for review to drop | engine finer | engine coarser | mixed |
|---|---|---|---|---|---|
| overrides.json | 426 | **139** | 136 | 73 | 78 |
| final pins (Stan's 4) | 4 | 0 | 3 | 0 | 1 |

**Where shipped and engine differ, which matches Skousen's breaks better:**
- overrides: shipped 179, engine 83, tie 24;
- final pins: shipped 3, engine 1.

So most overrides carry something the engine does not yet reproduce, and Skousen tends to side with them. That is evidence for a rule review, not a licence to drop them.

**What each of the 426 was made for.** No entry records a reason. The a13 rule (2026-11-30) requires one, but these overrides predate it (`data/text-files/v4-editorial/README.md`). What does exist:
- `2-evidence/pin-audit-2026-11-30.csv` classifies each pin against the rules of that date;
- `2-evidence/pin-classes-2026-12-01.md` sorts the pin-versus-rule disagreements by class (direction × clause kind × opener; the "decided by law" rows).

Most entries came from the v2-spray LLM adjudications. Per-entry reasons have to be reconstructed.

**The full list** of every differing verse, shipped beside the engine alone, plus the redundant list: [`pin-audit-full-engine-2026-12-03-list.md`](pin-audit-full-engine-2026-12-03-list.md).

**Correction (atu-method, verified):** an override is **not** a freeze. `bofm_generate.py` puts the override in as the generator's *starting layout*, and `seam_sim.py` still weighs it and adds breaks: 203 of the 288 overridden verses ship lines that differ from `data/text-files/v4-editorial/overrides.json`. Rule changes in the simulation reach these verses; rule changes in the generator do not. Only Stan's four final pins are fixed (applied after the simulation). Reports say "starting layout from an override", not "bypassed".

**For calibration.** Overridden verses are still left out of agreement and calibration numbers, because their base layout is an LLM layout. Each report says how many were left out.
