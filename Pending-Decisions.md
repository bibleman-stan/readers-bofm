# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a61**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a59 — [2026-12-02] If you choose w37 (b), build the seam simulation here?

**Context.** atu-nlp-wiki **w37** asks whether the reader's span, not grammar, should set how long a line may be. Option (b) adopts it in principle and has readers-bofm simulate it before anything is published. The scoping is done: [`2-evidence/seam-scope-2026-12-02.md`](2-evidence/seam-scope-2026-12-02.md).
- The parse already shows the seams.
- 1,997 of the edition's 2,001 lines over 25 words have a place to split that grammar doesn't forbid.
- Both of your 1 Ne 19:10 layouts are reachable in full (8 and 11 breaks), with each "according to the words of …" found as an aside without help from commas.

**What it would be.** The simulation would split each long line at its best seam, then repeat:
- **seams** ranked;
- **cues:** the camera angle, parallels, asides, a new referent;
- **reasons to hold:** the same subject continues, a defining relative, a line too short;
- **length pressure:** past the outer bound, a split is required.

It produces a sheet of changed verses and audits, and changes nothing published. It runs both reading bands from one pass, as wiki w40 asks (one edition or two):
- read-aloud pace: pressure from about 6 words;
- fluent silent reading: pressure from about 13 words.

You would see the same verses laid out both ways, with each break's strength recorded.

Its test cases are your own lines:
- must split: 1 Ne 19:10, Mosiah 18:2, Mosiah 18:4;
- must stay joined: your a19 joins.

**The open question it must answer.** Your a19 marks joined lines of 9–17 words, which sit in the silent band. The simulation has to show where length pressure should start biting without breaking those joins. Which band the edition serves is your call, in w37 and w40.

**Recommend: yes, if you choose w37 (b)** (decided in atu-nlp-wiki). Con: it is the largest change to the method so far, and atu-method's guard would have to be amended before any of it is published.

---

### a60 — [2026-12-02] While w37 is open: rule a56–a58 as they stand, or hold them?

**Context.** If w37 (b) is adopted, it would take in all three:
- a56's 15 breaks (clause seams with a camera-angle cue);
- a57's asides (clause-like seams);
- a58's 4,457 joins (its sheet would be the simulation's sheet).

None of them conflicts with w37 ([`2-evidence/seam-scope-2026-12-02.md`](2-evidence/seam-scope-2026-12-02.md), "What would move").

**Options:**
- **(a)** Rule a56 and a57 now, and fold a58 into the simulation.
- **(b)** Hold all three until the w37 sheet.
- **(c)** Rule all three as they stand.

**Recommend: (a).** a56 and a57 are small and audited, and either architecture takes them. a58's sheet would be built twice otherwise. Con: under (a), a58's joins stay as they are until the simulation lands.

---

### a56 — [2026-12-01] Connect the boundary matrix to the line-breaker where it already says "break"?

**Context.** The length scrutiny ([`2-evidence/length-scrutiny-2026-12-01.md`](2-evidence/length-scrutiny-2026-12-01.md)) found 949 places inside over-long lines (686 lines past the 14-word ceiling) where the matrix you adopted (wiki w20) scores a break, but the edition joins: the matrix is measured offline and never applied. Framework step 3 lets it into the engine only after a two-lens audit, a self-consistency audit and a grounding audit. Separate from wiki **w36** (whether length itself should lower the threshold; filed in atu-nlp-wiki).

**Recommend: run the audits, then show a sheet** of what would change, as with a38 and a53. Con: it is the matrix's first live use; any grading error in its dimensions goes straight to the page.

**Ready for your ruling — 15 verses** (sheet: [`2-evidence/a56-matrix-sheet-2026-12-01.md`](2-evidence/a56-matrix-sheet-2026-12-01.md)). The pass is built behind `BOFM_MATRIX` (off). It carries w36 (b) as the amended framework words it: the lowered threshold applies only at a ratified join-default.

Two audit rounds narrowed it from 1,677 proposed breaks to 16:
- the wiki fixed its cue definitions;
- every failure class is blocked and asserted in calibration;
- the pass now acts only where a ratified join-default holds (a21–a23, a reason or purpose clause).

**Round 3 (2026-12-02, at your "a56 - run the audits")** audited the final set blind, mixed with 16 controls the pass declines:
- **Guard:** all 16 pass.
- **Grounding:** 15 of 16 are grounded by an independent reviewer, and all 16 controls join.
- **Self-consistency:** neutral, 23.4% on and off.

1 Ne 13:41 dropped: "for there is one God" states that something exists; no participant takes over. The class is fixed in the grader and calibrated.

All 15 are a reason or purpose clause given its own line because a real cue, independent of the reason word, says so:
- **13:** a new participant takes over in a line over 14 words. Example: "…withhold their labor from me, / for God had commanded me …".
- **2:** a parallel "for … / for …" in heightened speech (Mosiah 15:27, 3 Ne 15:22). 3 Ne 15:22 is the weakest of the 15: its speech counts as heightened on repetition alone.

Earlier, Ether 3:26 dropped out: it is narration (wiki c21e823).

**Further breaks you see in these verses don't block this ruling.** a56 asks only whether these 15 breaks are right. Mark any others and each is traced to what holds it: a58's class, a framework limit (atu-method), or a v4 pin.

Record: [`2-evidence/matrix-pass-audit-2026-12-01.md`](2-evidence/matrix-pass-audit-2026-12-01.md).

**Recommend: switch on, for these 15.** Con: it is the matrix's first live use. What it fixes is small next to a58's class, which is where the edition's coarseness really sits.

---

### a57 — [2026-12-01] Switch on m45 (descriptive participial asides) — changes 2 verses?

**Context.** m45 is now framework §2.1 named class 1 (atu-method m80/m81). The detector is rebuilt to the adopted text and passes calibration on the framework's own cases ([`2-evidence/m45-measure-2026-12-01.md`](2-evidence/m45-measure-2026-12-01.md)). It licenses only the cases the words settle: the aside describes a noun identified by its **name**, and its own words rule out the sentence's subject ("having received **its** name"). Switching it on changes exactly two verses:
- **Mosiah 18:4:** "…to a place which was called Mormon, / having received its name from the king, being in the borders of the land having been infested, by times or at seasons, by wild beasts."
- **Alma 6:7:** "…which was in the valley that was called Gideon, / being called after the man who was slain by the hand of Nehor with the sword."

202 other candidates are in doubt and wait for v3/v4. Among them is 18:4's second aside "being in the borders …": the words can't show whether it describes the place or the land.

**Recommend: switch on.** Both lines are the framework's own worked examples. Con: 18:4 then splits once, not twice as the worked example shows; the second split would be a v4 pin.

**Added 2026-12-02 — your own lineation of 18:4** breaks at all three asides: "/ having received its name from the king, / being in the borders of the land / having been infested, by times or at seasons, by wild beasts." Switching m45 on gives only the first. The other two are cases the framework itself sends to v4: the second is stacked on the first, and the third is nested inside the second (framework §2.1 class 1). If you want them, the route is a v4 ruling on those two lines, separate from switching m45 on: *"a57: on, and pin 18:4's two later asides."*

---

### a58 — [2026-12-01] Rule joins that no join-default ratifies — the method says break; re-examine them?

**Context.** The matrix audit found that the rules join 4,457 sites that the matrix grades as licensed (its own rough test: a subject or registry marker, plus content of its own - not the full guard, so some will fail it) and that have no ratified join-default: trailing *until*/*while*/*when* clauses, and coordinated clauses with their own subject. Framework §2 step 3 says such a break **is taken** unless a ratified join-default or the read-aloud test joins it. So these joins are the rules' defaults, never ruled. (The 620 reason/purpose joins are ratified, a21–a23.)

**Options:**
- (a) Measure the class by kind of clause and bring a sheet, the way a53 went.
- (b) Propose join-defaults for the kinds you'd keep joined.
- (c) Leave it until the matrix pass ships.

**Recommend: (a).** It is the largest gap between the method and the edition that the audits have found. Con: it may touch many verses; a sheet comes first.

---

### a46 — [2026-05-16] BOFM-R19: confirm the 8 drafted Isaiah parser-error overrides and build the file?

**Context.** Canon BOFM-R19 (`1-method/colometry-canon.md:1353`) plans a per-case override file for 8 Isaiah-chapter verses the parser mislabels as relative clauses, to be built "once Stan-confirmation of action values lands" (drafts: e4b2eae). No file exists.

**Recommend confirm and build.** Con: eight more hand exceptions; a parse repair could make them unnecessary.

*(Surfaced 2026-12-01 by atu-method's historical-decision sweep; re-checked against the repo.)*

---

### a10 — [2026-08-07] Repo reorganisation — move `data/`?

**Context.** Stage A (numbered top-level folders `1-method/` … `4-process/`) was done
2026-08-07, and the machine went to `5-machinery/` on 2026-08-08 (closed as a9). What
remains is the data folder.

**Not moved, and why.** `index.html`, `books/`, `sw.js`, `CNAME`, `manifest.json`,
the JS and the icons must stay at the repo root — GitHub Pages serves from root and
the site's relative URLs depend on it. That is a hard constraint, not an oversight.

**The ask — Stage C, the data (proposed, cautious).** Moving `data/` into a numbered
folder touches ~1,016 tracked files and nearly every script's hard-coded paths, plus
`booklist.txt`. High cost, purely navigational benefit. **Recommend not doing this
one** unless `data/` is actively confusing you. *(The originally proposed name
`5-text/` now collides with `5-machinery/`.)*

**Procedure for any further move:** `.claude/skills/repoint-paths-safely/`.
