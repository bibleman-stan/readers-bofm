# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a67**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a64 — [2026-12-02] Repair the parse's broken structure, measured in scratch first?

**Context.** The lever-2 review, confirmed by a hostile check ([`2-evidence/lever2-fitness-review-2026-12-02.md`](2-evidence/lever2-fitness-review-2026-12-02.md)), found mechanical damage in the live parse from June's sentence merges:
- 40 sentences with two interleaved roots, plus 15 root-label faults;
- 86 edits whose head points into the wrong sentence;
- 19 words hung on a punctuation mark;
- 3 sentence breaks the 2026-11-30 repair put one word off;
- 4 loops made at load time by one parse repair.

These are malformed, not matters of analysis.

**Options:**
- **(a)** Repair them mechanically, measure the line diff in scratch, read it for over-merge, then write to the parse.
- **(b)** Leave them.

**Recommend: (a), first, whatever else is chosen.** Con: some published lines will move. An earlier attempt on the 40 merged lines into other places (3 Ne 13:25, Mosiah 20:25, Ether 14:17), which is why the scratch diff comes first.

---

### a65 — [2026-12-02] The 712 sentence merges June wrote into the parse: keep, undo, or keep only where the words require?

**Context.** June joined 712 verses' sentences across a full stop. The full stop alone selected them, and the prompt presupposed "re-join", so the merge is a punctuation decision in reverse. Effects on the site:
- 26 published lines now hold two sentences that the original parse kept apart (e.g. 4 Ne 1:41, 37 words);
- all 55 malformed trees come from these merges.

**Options:**
- **(a)** Keep them all.
- **(b)** Undo them all.
- **(c)** Keep a merge only where the later piece can't stand alone on its words (speech after "saying:", a clause opening with a subordinator).

**Recommend: (c), after a scratch line diff.** Con: undoing restores Stanza's splits, which depend on punctuation too. The theory half (what makes a sentence, when the stops are editorial) is atu-nlp-wiki's.

---

### a66 — [2026-12-02] Series in the parse: return to UD's convention, or keep the project's "flat siblings"?

**Context.** June relabelled 284 coordinated words so that series members hang side by side ("flat siblings"), as the line rules wanted. UD's own guidelines hang a series on its first member. The hostile check's punctuation-stripped reparse keeps UD's shape for about three quarters of them, so these were not punctuation fixes. They are a choice about what the parse is *for*.

**Options:**
- **(a)** Return to UD's convention, and have the line rules read the chain.
- **(b)** Keep the project shape, documented as a UD variant.

**Recommend: (a), after a scratch line diff.** It keeps the parse a grammar record, which your grammar-first ruling now depends on. Con: the "that"-series rule (a32) must learn to read chains first, or its splits change.

---

### a61 — [2026-12-02] Launch agents to check the parse where it decides a line?

**Context.** You asked: "is it time to launch a horde on the UD and make sure it's correct?". The lever-2 review, confirmed by a hostile check, answers part of that:
- The June edits are all still live: 2,454 words.
- On two independent samples, about 4 in 10 are plain grammar, about a quarter are line rulings written into the parse, and about 1 in 5 are wrong.
- **Correcting this entry's earlier claims:**
  - the June pipeline's two blind audits did *not* gate what shipped; the mass runs used a propose-only path;
  - all 781 earlier candidates were already run;
  - the LLM-made second parse is too damaged to be a witness as it stands (218 malformed trees).

**Options:**
- **(a) Aimed, rebuilt.** Compare parses only where the simulation takes or bars a split. Send disagreements to a new, line-blind proposer whose prompt quotes only UD guidelines and the zero-punctuation rule, then to a line-blind second reader. A tree-validity gate checks every result. Not the existing `build_ud_*` scripts.
- **(b) Everything.** The same, over every attachment.
- **(c) Not yet.**

**Recommend: (a), after a64 and after the prompts and gate are rebuilt.** Con: a large agent run that needs your explicit go-ahead; nothing is published without the usual gates.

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
