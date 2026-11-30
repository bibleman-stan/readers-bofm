# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a37**).

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---







### a36 — [2026-11-30] A reason "for": decided by its job, not by the full stop before it

**Context.** a22(c) said: *for* inside a sentence behaves like *because* (joins by default,
a21); a sentence-initial *For* stands. The code decides "sentence-initial" by checking for a
full stop before it — the typesetter's punctuation, which you've ruled has no force. The
framework you ratified (atu-method m35) now says the same: which kind a *for* is "is decided
by its job … never by the edition's capital letter or full stop; in doubt it stands."
atu-method's audit: 2 Ne 2:21 "For he gave commandment…" stands while the next line
"for he showed unto all men…" (the same job) joins — only the full stop differs. About 208
deployed lines join a mid-line "; for".

**Options.** (a) every *for* is judged the same way, by what it explains: a reason for the
one clause before it joins (a21); a reason for a larger statement — several clauses, or the
whole argument so far — stands (a23, applied to every *for*). No punctuation anywhere.
(b) every *for* stands (the framework's "in doubt it stands", read strictly) — reverses
a22's join. (c) keep today's full-stop test.
**Recommend (a)** — it is the job test the framework asks for, it keeps your a21/a22
default, and it removes the last punctuation-driven decision from the engine. Expect a
visible change in both directions (some joined "; for" lines split, some "For…" lines join);
I'd measure it on the gold yardstick before it ships.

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
