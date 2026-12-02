# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a64**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a61 — [2026-12-02] Launch agents to check the parse where it decides a line?

**Context.** You asked: "is it time to launch a horde on the UD and make sure it's correct?". With grammar a hard bar in the w37 simulation (your ruling, 2026-12-02), a wrong parse now blocks a good break or allows a bad one. The simulation's audits found parse errors deciding lines:
- "into the hands of wicked men" hung on "words" (1 Ne 19:10);
- "which" hung on "people", not "redemption" (Mosiah 18:2);
- a doubled "that" (Mosiah 2:21);
- "either … or" not seen as a pair (1 Ne 14:7);
- "having received its name" read as a second verb of "go forth" (Mosiah 18:4);
- 2 Nephi's word numbering restarting mid-verse.

**What already exists.**
- A second, independent parse of the whole book by an LLM (`data/parses/llm-direct/`).
- The correction pipeline: an agent proposes a fix, two blind audits gate it, and it lands in the parse cache (`build_ud_correction_workflow*.py`, `build_ud_fullclass_workflow.py`; 781 earlier candidates remain).
- Training a new parser was closed (Stanza won 21–6). LLM correction of Stanza's output was not (CLAUDE.md).

**Options:**
- **(a) Aimed.** Compare the two parses only at the points where the simulation takes or bars a split in a line over span. Where they agree, accept. Where they disagree, agents check them through the existing pipeline. Then rerun the simulation.
- **(b) Everything.** Agents re-verify every attachment in the book.
- **(c) Not yet.** Finish the simulation on the current parse first.

**Recommend: (a).** A parse error matters only where it changes a line, and the simulation knows exactly where those are. The count of disagreement points comes with the next sheet. Con: it is a large agent run (tokens). It needs your explicit go-ahead, and nothing is published from it without the usual gates.

---

### a60 — [2026-12-02] While the w37 simulation is being judged: fold a58 into it?

**Context.** a56 and a57 were ruled and shipped on 2026-12-02. What remains of this decision is a58 (4,457 joins no join-default ratifies). The w37 simulation reaches the same joins, so a separate a58 sheet would be built twice.

**Options:**
- **(a)** Fold a58 into the w37 simulation's sheet.
- **(b)** Build a58's own sheet now, by kind of clause.

**Recommend: (a).** Con: a58's joins stay as published until the simulation is judged.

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
