# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a45**).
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
