# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).
Work Claude still owes, which is not a decision, is in [`Open-Work.md`](Open-Work.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a74**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

## Open — Stan's to make

Nothing open here right now (a71 and a72 ruled 2026-12-03).

---

## Decided by Claude under Stan's delegation (2026-12-02)

Stan, 2026-12-02: *"Make the correct decisions on your open items (including m40 and describe-vs-identify) in light of that objective, record them in Pending-Decisions.md, and proceed."* The objective: *"better, more granular line splits"*, with Mosiah 18 as the sampling passage, *"while staying consistent with the wiki's rulings."*

Each is logged in [`Decision-Log.md`](Decision-Log.md) under its ID. **To overrule one, say so by ID**; it then reopens here.

- **a69**: m40's subject bar in the w37 engine: a bar or a weight? → **Weight (−2)**; **refined by atu-method m93** the same day: the bar holds between two coordinated members and before a bare member; the −2 weight applies at an apposition, a describing relative and a series of three or more (`SEAM_M40=m93`, the default).
- **a70**: Describe or identify: a relative or participle the words cannot classify. → **Resolve each case by v3 adjudication (m41), not by a default.** Two line-blind readers judge each case independently, with a which-one test and a removal test (Quirk §17.3). Only where both answer *describes* does the clause become a seam, weighted like a relative on a name (0). Anything else keeps the bar. Runs after the wiki's w47 cues (a name; a perfective participle; *that*, *when/where*, *that/those/such* define), as atu-method m94 adopted them, **without** the comma cue (withdrawn: punctuation has zero force). Mosiah pilot: calibration 7 of 7, agreement 92%; rerun on punctuation-stripped text (atu-method m95), so a case opens only where all four readers say *describes* (66 cases) ([`2-evidence/a70-describe-identify-pilot-2026-12-02.md`](2-evidence/a70-describe-identify-pilot-2026-12-02.md)). Also from atu-method m92: the read-aloud curve is 0/2/3, the finest of three tested that keeps every must-not case.
- **a68**: The 166 held verses: give them the restored parse when the w37 engine ships? → **(a) Hold until the w37 engine ships**, then write and measure.
- **a61**: Launch agents to check the parse where it decides a line? → **(a) Aimed and rebuilt**, after the w37 engine, with a line-blind prompt that quotes only UD guidelines and a tree-validity gate.
- **a60**: Fold a58 into the w37 simulation? → **(a) Fold it in.**
- **a58**: Re-examine the 4,457 joins no join-default ratifies? → **Through the w37 simulation (a60)**, which takes those breaks where the score clears; no separate sheet.
- **a46**: BOFM-R19: build the 8 drafted Isaiah parser-error overrides? → **Do not build them.** The 8 verses go to a61's aimed parse check instead.
- **a10**: Move `data/` into a numbered folder? → **Do not move it.**

---

