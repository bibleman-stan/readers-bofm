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

*a24–a29 come from the documentation audit of 2026-11-30 —
[`2-evidence/doc-audit-2026-11-30.md`](2-evidence/doc-audit-2026-11-30.md). Each was
re-verified in the files before filing.*

### a24 — [2026-11-30] A Parry-derived layer is still tracked and published

**The ask.** The August removal took out `parry_index.json` only. A second file,
`data/parallel_index.json` — built from `parry-parallels-full.txt`, Parry's published
parallels (per `4-process/03-build-pipeline.md:59`: text fragments with his A/B member
levels) — is still tracked in git, loaded on every build (`build_book.py:1844-1849`), and
present as 218 `data-parallel-group` markers in the committed `books/*.html`. No reader
control shows it, but it ships in the public pages and the public repo.

**Options.** (a) **remove it as in August** — drop it from the build, untrack the file,
rebuild the pages · (b) keep it.

**Recommendation: (a).** It is the same exposure CLAUDE.md's "Third-party material"
section forbids, and no reader loses anything (nothing displays it). *Cost:* a page
rebuild and publish; old commits still contain it (the same situation as a8).

---

### a25 — [2026-11-30] A Firebase/Google API key is published in an unused script

**The ask.** `annotations.js` (API key at line 26) is on the site's publish list
(`.github/site-files.txt`), though `index.html` no longer loads it.

**Options.** (a) **drop `annotations.js` from the publish list** · (b) also restrict or
rotate the key in the Google console (only you can do this part).

**Recommendation: (a) now, and (b) when convenient.** Removing it costs nothing — the page
does not use it. *Cost:* the key stays in git history, which is why (b) matters.

---

### a26 — [2026-11-30] The validators check the lines against a May copy of the parse

**The ask.** The validators read `data/parses/llm-direct/` (last written 2026-05-10;
`5-machinery/validators/parsing/line_mapping.py:43`), while the text is built from the
live parse, corrected through 2026-06-04. Every parse correction since May is invisible
to them. Repointing will move the counts.

**Options.** (a) **repoint inside a7** — build the per-violation set-diff, then repoint
and re-baseline together · (b) repoint now (counts jump; the gate gets redder) · (c) leave.

**Recommendation: (a).** a7 already plans a re-baseline from a known-good state; doing
both at once means the counts move once, with a diff to explain every change. *Cost:*
until then, document the gap (the audit lists where).

---

### a27 — [2026-11-30] The interim length test for *if*-clauses: 12 or 16 words?

**The ask.** a16 set "short" at 12 words; a21 retired it for reason/purpose clauses but
left it as the interim test for *if*-clauses (a12). The Mosiah trial and the ported code
use **16** — set by Claude from your Mosiah 2:21 call (*"I say, if ye should serve him with
all your whole souls yet ye would be unprofitable servants."*, joined). That was never
ruled.

**Options.** (a) 12, as logged · (b) **16**, as the trial and the port use · (c) give
*if*-clauses a21's structural treatment instead of a number.

**Recommendation: (b) as the interim**, revisiting (c) after a whole-book trial. Your two
*if*-clause calls so far (2:21 joined at 16; 18:10 and 2:38 split, both with long main
clauses) fit 16. *Cost:* still a number, which a21 showed is a proxy.

---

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

### a29 — [2026-11-30] Commit today's work

**The ask.** Today's rulings and instruments exist only on this laptop: `Decision-Log.md`,
`Pending-Decisions.md`, `1-method/discourse-word-table.md`, the evidence reports and
reading sheet, the pin README, the scripts (`trial_approved_rules.py`, `pin_audit.py`,
`discourse_marker_census.py`, `short_calibration_sheet.py`), and the port
(`bofm_decisions.py` + the wiring in `bofm_v1_fabric.py` / `bofm_generate.py`, verified to
reproduce the Mosiah trial on all 785 verses).

**Options.** (a) **commit everything except your hand edits to the Mosiah v2 file** (those
become reasoned pins under a13 first) · (b) commit the docs and evidence now, hold the
port until the [§7.3](<../atu-method/1-method/framework.md#§7.3 Mandatory-audit triggers (12 categories)>) audit.

**Recommendation: (a).** The audit's own loop finding is that "the instrument must land
with the finding"; the port is what the audit will examine; and committing code changes
nothing on the site until the text is regenerated. *Cost:* anyone regenerating from the
committed code now gets the new rules — atu-method knows, and regenerates only into
outside folders.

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
