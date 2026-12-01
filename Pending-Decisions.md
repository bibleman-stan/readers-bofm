# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a52**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a44 — [2026-12-01] Which in-doubt quotations does intertextual knowledge show to be quotes?

**Context.** a42: words after a speech verb are indirect unless the text shows a new speaker
**or** intertextual knowledge shows a quotation, as with Alma 10:9 ("he is a holy man", the
angel's words in 10:7). The rules cannot see the second test; it is your reading.

**The ask (optional, any time).** In
[`2-evidence/quote-in-doubt-2026-11-30.md`](2-evidence/quote-in-doubt-2026-11-30.md) mark any of
the 78 that you know to be a quotation. Each becomes an editorial pin; unmarked ones stay
joined. A five-word scan for the same words quoted elsewhere was too noisy to help (mostly
stock phrases) and missed Alma 10:9 itself.

**An outside witness (Grant Hardy).** Hardy's list of biblical quotations (the *Annotated Book of
Mormon* appendix, `research/hardy_biblical_references.json`; his full edition with its quotation
marks is not on this machine) marks three of the 78 verses as quoting scripture: **1 Ne 22:15**
("saith the prophet, the time cometh speedily …" — Malachi 4:1), **2 Ne 27:15** (Isaiah 29:11),
**Mosiah 15:10** (Isaiah 53:8–12). A fourth, 1 Ne 10:9, borrows John's words inside Lehi's
indirect report, so a biblical source alone does not make a quotation. The list covers only the
Bible, not quotations inside the Book of Mormon (Alma 10:9).

**Checked against Hardy's own pages (Stan's photos, 2026-12-01).** 1 Ne 22:15, 2 Ne 27:13–15,
Mosiah 15:10 and Alma 10:9 all read in the edition as Hardy punctuates them. Hardy quotes only
where the words show a new speaker; even Alma 10:9 ("the angel said unto me he is a holy man")
he leaves unquoted despite 10:7. **The one difference:** 1 Ne 22:17, where Hardy quotes "They
shall be saved, even if it so be as by fire" and the edition keeps it on the line of "for thus
saith the prophet". **Recommend** that one break, and close a44.

---

### a45 — [2026-04-16] Alma 21:16 — break before "or in every assembly of the Lamanites"?

**Context.** You said (2026-04-16): "it feels to me there should be a break on the last section of 21.16"; never ruled. Live: one line, no pin.

**Recommend keep joined**: "or in every assembly …" is a single remnant heavy only through its trailing *where*-clause — the case m40 joins (1 Ne 15:14). Con: overrides your April reading; if you still want the break it becomes a pin with a reason.

*(Surfaced 2026-12-01 by atu-method's historical-decision sweep; re-checked against the repo.)*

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
