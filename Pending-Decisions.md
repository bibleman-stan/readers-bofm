# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a30**).

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

*a28 comes from the documentation audit of 2026-11-30 —
[`2-evidence/doc-audit-2026-11-30.md`](2-evidence/doc-audit-2026-11-30.md).*

### a28 — [2026-11-30] Audio highlighting will drift after the regeneration

**The ask.** The narration highlights each line as it is read, using a per-chapter timing
file. Most timing files predate the May re-break (sampled by the audit: Enos 1, Mosiah 18
and Alma 32 do not match their current line counts; Moroni 10, made in June, does). The
coming one-time regeneration (m15) will change lines again.

**Options.** (a) **after the regeneration, rebuild the timing for every chapter whose
lines changed** — first estimate whether that needs new audio or only re-alignment of the
existing audio · (b) accept the drift.

**Recommendation: (a), starting with the cost estimate.** Line-by-line highlighting is a
core feature for the ESL and young readers the edition is for. *Cost:* unknown until
estimated; possibly ElevenLabs credits if re-synthesis is needed.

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
