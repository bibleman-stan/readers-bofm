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

Evidence for both: [`2-evidence/a27-lift-and-skousen-witness-2026-12-02.md`](2-evidence/a27-lift-and-skousen-witness-2026-12-02.md).

- **a71: Skousen's lines as a weight in the matrix?** (Stan, 2026-12-02: *"He made line breaking choices for a reason and perhaps they can sometimes shed a ray of light here and there?"*)
  - **(a) A weight.** Where Skousen breaks, the score goes up. This reverses a framework ruling (§2 step 3 and the punctuation rule: *"the te'amim and Skousen's lines are admitted only as outside witnesses"*), so it goes to atu-method as a method change.
  - **(b) A witness that finds classes (recommended).** We list where he breaks and we don't, grouped by structure, and treat each large group as a question about our own rules. The first run does exactly that: his biggest groups sit on our reason / purpose join-defaults and our relative-clause bar. Any change then comes from a rule, which works on every verse alike.
  - **Why (b):** a weight uses up the witness, because we can no longer measure against what we copied. An editor's line choice is an overlay, like punctuation, which has zero force in the canon. And a weight would carry part of his arrangement, which is not public domain, into the published edition.
- **a72: Lift a27 (a fronted *if*-clause joins its main clause by default)?** (Stan, 2026-12-02: *"I'm becoming less convinced that if-then constructs need to be on a single line in most instances."*)
  - **(a) Keep a27.**
  - **(b) Lift it (recommended):** the seam between the *if*-part and its main clause becomes an ordinary clause seam. Measured in the current simulation: 110 verses change, +114 lines. Every must-not and a19 join holds, including your Mosiah 2:21 join. Skousen breaks at 63% of the added places.
  - **The one caution:** in spoken English, about 7 in 10 if-then pairs are said as one unit, mostly when both halves are short (the wiki, citing Croft via Scheppers). Lifting splits 10 such pairs, for example "If thou eat / thou shalt surely die". The evidence file lists all 10, so you can judge them.
  - The wiki finds no theory objection to (b).
  - *Already fixed, whatever you decide:* the engine's a27 code held breaks *inside* the *if*-part too (f6a2b76).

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

