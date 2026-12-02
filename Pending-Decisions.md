# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a69**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a68 — [2026-12-02] The 166 verses held on the old parse: give them the restored parse when the w37 engine ships?

**Context.** a64–a66 are written for 841 verses, with no visible change ([`2-evidence/a64-parse-restore-2026-12-02.md`](2-evidence/a64-parse-restore-2026-12-02.md)). In the other 166, the honest parse would change the lines, and a blind read found the joins there mostly over-merge and 7 splits cutting grammar. The published lines in those verses were right for the wrong reason: the line rules leaned on June's contaminated parse edits.

Three gaps in the live line engine are behind it:
- the coordinated-verb rule, **a67**;
- the missing grammar bars, which the w37 simulation already has;
- your join-defaults, which the blind reader judged worse for young readers. That is for the w37 sheet.

**Options:**
- **(a)** Hold these 166 verses on the current parse until the w37 engine ships (it carries the grammar bars, and a67 once ruled). Then write the restored parse there and measure again.
- **(b)** Fix the live engine's gaps now, separately from w37, then write.
- **(c)** Write the restored parse now and accept the line changes.

**Recommend: (a).** The w37 engine is where those fixes already live, so one measured change beats two. Con: the 166 verses keep June's contaminated parse until then, including the last 4 malformed trees.

---

### a67 — [2026-12-02] A coordinated verb with its own complement ("and said unto them: Be comforted"): its own line, or joined?

**Context.** Building a64–a66 in scratch surfaced a conflict that June's parse edits had been hiding.
- **The canon's rule** (`bofm_v1_fabric.py`, the coordinate-verb bind) binds a coordinated verb whenever it has no subject of its own, "regardless of what objects/obliques it carries": "and heard much", "and spake unto his children".
- **The framework** (atu-method, §2.1, m39) says a coordinated verb that shares the subject is a tail and joins only when it is *bare*, with no complement or adjunct of its own. One carrying its own complement is therefore a line.
- **June's relabels** had moved some of these verbs out of UD's coordination analysis, so they broke anyway. With a66 restoring UD, the canon rule takes over and joins them, for example "that the Lord did visit them with his Spirit, / and said unto them: Be comforted." (Alma 17:10).

In the a64–a66 measurement, about 20 published breaks of this kind would be lost. Across the whole book the class is far larger, because the canon rule binds every subjectless coordinated verb.

**Options:**
- **(a)** The framework governs: a coordinated verb with its own complement or adjunct takes its own line, and only a bare one joins. The canon rule is rewritten to match. Measured first; it touches many verses, so it goes through the w37 simulation's sheet.
- **(b)** The canon rule governs: every subjectless coordinated verb joins. The framework's m39 wording is amended to match, which is atu-method's.
- **(c)** Ship a64–a66 now with the canon rule as it stands, and decide this separately.

**Recommend: (a), measured before it ships.** Your grammar-first ruling and the framework agree: a verb with its own complement is a complete predication. The canon rule's own note says it "errs toward bind (safer)", but over-merge is the costlier error. Con: a large change, so a64–a66 wait for it. Otherwise (c) would join about 20 lines that later come apart again.

**Also found, being checked:** some reason-clause joins in the same measurement open a new sentence with "For" (2 Ne 27:27 "For shall the work say of him that made it"). a22 says a sentence-opening "For" stands, so a join there would be a defect, not a ruling.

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
