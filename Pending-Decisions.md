# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a44**).
- **No decision hides** (Stan, 2026-12-01): every open question for Stan — including one
  raised in chat, in a proposal or in an evidence file — has an entry here until he closes
  it. Method questions live in `atu-method/Pending-Decisions.md`, theory in
  `atu-nlp-wiki/Pending-Decisions.md`.

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a39 — [2026-11-30] a38 "camera angle": which parts go live?

**Context.** You ruled a38 (a) — a new scene may activate a break the grammar already
permits — and asked to see it on Mosiah 17 before it ships. It is built and switched off.
The sheet shows every verse it would change:
[`2-evidence/a38-camera-angle-sheet-2026-11-30.md`](2-evidence/a38-camera-angle-sheet-2026-11-30.md).

**The cue:** a new character takes over — the subject is a name or noun not already in
the sentence (a pronoun never counts: it is the text saying "same people"). It fires at
three kinds of place:
- **S1** (27 verses) — a trailing *because / that … might / insomuch that* clause: "and
  began to slay them exceedingly, / insomuch that the whole army of the Lamanites halted".
- **S2** (100 verses) — a fronted *when / after / as* frame: "Now when Alma had spoken these
  words, / Zeezrom began to tremble more exceedingly"; Mosiah 17:1 and 17:15.
- **S3** (17 verses) — a trailing *even as* picture: Mosiah 17:17 "…scattered to and fro, /
  even as a wild flock is driven by wild and ferocious beasts". Rests on no earlier
  permission.

**Measured against the gold, now retired (a43)** — these numbers are agreement with a retired yardstick, not evidence of accuracy. (On the 2026-12-01 base, gold 0.776): S1 0.777, S2 0.775, S3 0.776, all three
0.776. The gold holds few such boundaries, so your reading is the test. The only gold verse
against any site is Alma 32:4 (S2).

**Ready.** You answered atu-method m43 on 2026-12-01 (a38 supersedes the May demotion in
part), so this is yours to decide now.

**Options, per site:** ship · hold · ship with changes (name a verse that reads wrong).
**Recommend: ship S2 and S1, hold S3.** S2 is the narrative's "when X had done this, / Y
did that" hinge — the clearest camera cut; S1 is gold-positive; S3 rests on no prior
permission and is where a picture and a plain manner phrase are hardest to tell apart.

---

### a42 — [2026-11-30] Quotations in doubt: which of 78 should stand as their own line?

**Context.** Under atu-method m37 (f), a complement after a speech verb with no sign of a new
speaker (no own *I / we / thou / ye*, no vocative, no *that*, no colon) is in doubt. The
edition keeps each one joined, as you ruled on Alma 11:26 ("Thou sayest there is a true and
living God?"), and lists it for you:
[`2-evidence/quote-in-doubt-2026-11-30.md`](2-evidence/quote-in-doubt-2026-11-30.md).

**The ask.** Mark any that should be a quotation on its own line (e.g. 1 Ne 15:34 "I say
unto you, the kingdom of God is not filthy …"; 1 Ne 22:15 "For behold, saith the prophet,
the time cometh speedily …"). Unmarked ones stay joined.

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
