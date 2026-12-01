# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a55**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a54 — [2026-12-01] a53 Class 2: switch on heightened-speech series lines (`BOFM_A53H=sib`)?

**Context.** Your Class 2 ruling (*Weigh by register*) is built behind a switch. Three readings were measured with the self-consistency audit. The one that makes the edition **more** consistent (16.2% → 16.0%) gives a line, in heightened speech, to a third or later member of a series sharing one subject that carries its own complement: "For the Lord hath heard thy prayers, and hath judged of thy righteousness, / and hath sent me …". Letting *every* such member break made the edition less consistent (16.6%). 44 live verses change. Sheet: [`2-evidence/a53-class2-register-sheet-2026-12-01.md`](2-evidence/a53-class2-register-sheet-2026-12-01.md).

**Recommend on (`sib`).** Con: the second member of a pair still joins ("enter into the rock, and hide thee in the dust"); whether a pair counts as parallel is a grading question for the wiki's D4. One sheet verse (Mosiah 16:2) changes because of a parse error ("cause to howl").

---

### a46 — [2026-05-16] R19: confirm the 8 drafted Isaiah parser-error overrides and build the file?

**Context.** Canon R19 (`1-method/colometry-canon.md:1353`) plans a per-case override file for 8 Isaiah-chapter verses the parser mislabels as relative clauses, to be built "once Stan-confirmation of action values lands" (drafts: e4b2eae). No file exists.

**Recommend confirm and build.** Con: eight more hand exceptions; a parse repair could make them unnecessary.

*(Surfaced 2026-12-01 by atu-method's historical-decision sweep; re-checked against the repo.)*

---

### a47 — [2026-05-16] R19 bare-relative gap: validator accepts bare relatives (γ), or per-case overrides (β)?

**Context.** 340 bare relative clauses are invisible to the R19 validator; a survey found 94.4% are real relatives (4bd5281).

**Recommend γ** (the validator accepts them) after a §7.3 audit — one rule instead of 109 overrides. Con: ~19 tokens would be checked as relatives when they are not.

*(Surfaced 2026-12-01 by atu-method's historical-decision sweep; re-checked against the repo.)*

---

### a48 — [2026-05-16] Ratify the seeded retraction log?

**Context.** `2-evidence/retraction-log.md:5` still reads "INAUGURAL SEEDING — PROPOSED, AWAITING STAN REVIEW", yet the 3-strike counter (m10) counts its entries.

**Recommend ratify as drafted**, correcting any entry you mark. Con: needs a read of each entry's date and factor.

**What ratifying carries with it.** The log's 2026-05-17 entry supersedes the M1–M4 merge-overrides (and J1–J5); the canon still lists `M4-BoFM-1` as Active (`1-method/colometry-canon.md:2649`, its validator still runs in the commit gate) and R19 still describes the retired PRON/DET split. On ratification those are marked superseded and the M4 validator leaves the gate.

*(Surfaced 2026-12-01 by atu-method's historical-decision sweep; re-checked against the repo.)*

---

### a49 — [2026-05-19] Delete the Firestore leftovers?

**Context.** You called the experiment dead (2026-05-19). Still present: `annotations.js`, `firestore.rules`, `data/firebase-setup.md` (not published), and `index.html:5127` loads `firebase-app-compat.js` on every page.

**Recommend delete all four from HEAD** (the script tag included). Con: the API key stays in git history; restoring annotations later means digging in history.

*(Surfaced 2026-12-01 by atu-method's historical-decision sweep; re-checked against the repo.)*

---

### a50 — [2026-08-09] Keep the narration audio? (the question a28 deferred)

**Context.** a28 hid the Listen button. The 478 audio files are keyed to old line numbers (most cues no longer match a line) and `audio/` is 1.5 GB against a 1 GB Pages limit.

**Recommend retire it for now** and regenerate once the lines are stable, hosted outside Pages. Con: listeners lose it until then; regeneration costs credits.

*(Surfaced 2026-12-01 by atu-method's historical-decision sweep; re-checked against the repo.)*

---

### a51 — [2026-08-12] Adopt wiki w4: "And it came to pass" on its own line?

**Context.** Wiki w4 (yours, 2026-08-08) makes the formula a frame on its own line, yielding where no discrete thought follows. Canon R1 keeps it with its clause: of the published lines opening with it, none stands alone.

**Recommend build it behind a switch** (with the yield, and *that* on the following line) and show a sheet before shipping, as with a38. Con: touches up to ~1,100 lines; the yield needs a mechanical test.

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
