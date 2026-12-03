# Open Work — readers-bofm

Work Claude owes that is **not** a decision for Stan. Decisions waiting on Stan are in
[`Pending-Decisions.md`](Pending-Decisions.md); decisions made are in
[`Decision-Log.md`](Decision-Log.md). "Nothing pending" there never means nothing is
left to do here (Stan, 2026-12-02: *"i thought you said there was nothing pending, but
you still haven't built m90 yet...?"*). An item leaves this file when its commit lands;
say which commit.

Last checked against the repo: 2026-12-02.

## Before Stan judges the w37 simulation (`5-machinery/scripts/seam_sim.py`)

1. **m90 backward containment is not in the simulation.** Ruled (atu-method m90 via
   w46 (a′)): a guard, `[ours]`, its reach a tuned number fitted to m92's target. A new
   line whose pronoun or anaphoric phrase ("these things", *therefore*) reaches back past
   the line before, with no chain-continuity, must not be made. `seam_sim.py` has no such
   check.
2. **A short time phrase left alone on a line** — "And it came to pass / after many days /
   there were …" (Mosiah 18:7; also 1 Ne 7:7, Omni 1:20, Alma 47:31, 3 Ne 2:11, 3 Ne 3:22,
   Mormon 2:1; 12 other such verses keep the phrase with its clause). The parse hangs the
   phrase on "came to pass", so the break after it is scored as a clause seam (rank 3)
   when it is a frame before its clause. Fix as a class.
3. **New lines that run from the end of one clause into the next** — 59 added breaks,
   11 in Mosiah, none in Mosiah 18 (Mosiah 2:11 "that I should be a ruler / and a king
   over this people; and have been kept"). Not m90. The framework's "neither line carries
   a constituent of the other's phrase" is stated only for asides (class 1 (vii)) and the
   relative release. To atu-method as a question before any rule is written.
4. **Rank-first selection loses breaks Stan made** (1 Ne 19:10, Jacob 3:3, Mosiah 3:5).
5. **a70's v3 readers ran on Mosiah only.** Other books' unclassified relatives are not
   split (1 Ne 19:10: 6 of Stan's 11 breaks).
6. **`boundary_matrix.py` grades the pre-w37 matrix** (clause sites only, no size). The
   wiki's matrix page now describes the w37 design. The self-consistency audit runs, but
   it cannot judge phrase-level breaks.

## After Stan judges the simulation, before anything ships

7. **a61 aimed parse check** — queued cases: Mosiah 18:9 (the series misread; "even until
   death" hung on "that ye may be in", which bars Stan's "… may be in, / even until
   death,"), Mosiah 18:13 ("a covenant to serve him"), 1 Ne 1:6 ("which he saw and heard
   he did quake" parsed as "heard [that] he did quake"), a46's 8 Isaiah verses.
8. **a68: the 166 held verses** get the restored parse, then are measured.
9. **Shipping gates:** `violation_diff.py` (a7's per-violation set-diff; built) on the
   candidate; `quality_meter.py`; a7's re-baseline from a known-good state (never done; the
   baseline has not controlled since 2026-05-29); bump `sw.js`; verify the live site.

## Older loose ends

10. **a47 follow-ups** ([`2-evidence/a47-audit-2026-12-01.md`](2-evidence/a47-audit-2026-12-01.md)):
    `data/parses/llm-direct/2nephi.conllu` has 8 sentence blocks with restarted token IDs;
    `validate_severed_complement_ud.py:118` and `validate_frame_predication_merges_ud.py:143`
    still match only `acl:relcl`; Rule 17 precedence is unimplemented in
    `validate_rule_19_ud.py`.

## Stan's own (not Claude's to do)

- a25 (b): restrict or rotate the old Google API key in the Google console.
- a28: audio stays hidden until you decide whether the edition has audio.
