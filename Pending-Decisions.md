# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a39**).

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a38 — [2026-11-30] "Camera angle": a shift of scene activates a break the grammar permits

**Context.** Spot-checking Mosiah 17, you see many very long lines, and want to re-explore the
"change of camera angle" idea: description, then a zoom in/out or a new vantage point. The
canon uses it only narrowly today — one of R27's three conditions, and a post-hoc editorial
tiebreaker (Tier 7).

**What the literature allows.** The Event Indexing Model (Zwaan, Langston & Graesser 1995;
wiki: `event-indexing-model`, `situation-model`): readers update their model of the scene on
five dimensions — **time, place, cause, intention, protagonist** — and a shift on any of them
costs processing and starts a new model state. Event-segmentation research (Newtson; Zacks
2001; wiki: `event-segmentation`): people agree on boundaries at the points of greatest
change. That is "camera angle", made measurable. It fits your m27 exactly: a cue may
**activate** a break the grammar already permits, never license one.

**The proposal.** At a clause boundary the grammar permits but a join-default currently
joins (a21's trailing clauses, coordinated predicates, clauses inside a long complement), a
**shift of index** activates the break: a new protagonist (a different subject), a new place
or time (a fresh locative/temporal frame), a causal turn, or a new intention. No shift → the
join-default stands. Length stays a detector only (a5).
Mosiah 17 would read, for example:
  17:5 "…the king caused that his guards should surround Abinadi and take him; / and they
  bound him and cast him into prison." (protagonist: king → guards)
  17:1 "…that when Abinadi had finished these sayings, / that the king commanded …" (time
  frame, then protagonist shift)

**Options.** (a) adopt it as an activating cue, implemented on the parse (subject change,
temporal/locative frame, causal/purpose connective), measured on the gold yardstick and
on a Mosiah 17 sample sheet for you before shipping; (b) keep camera angle as a tiebreaker
only. **Recommend (a)** — it has the strongest literature grounding of any cue we use, and
it is the m27 mechanism, not a new licence. It is cross-corpus in nature, so atu-method would
log it too.

---

### a37 — [2026-11-30] A coordinated phrase that carries a clause of its own: its own line?

**Context.** Mosiah 18:2 (one line today): "Yea, concerning that which was to come, and also
concerning the resurrection of the dead, and the redemption of the people, which was to be
brought to pass through the power, and sufferings, and death of Christ, and his resurrection
and ascension into heaven." You asked whether "and also concerning the resurrection…" should
start a line.

**What the rules say today: no.** It has no verb of its own — it continues what Alma
*taught* (18:1). The framework you ratified (m37 b) names the twin as not a line: 1 Ne 4:21
"and also the sword girded about my loins" ("a single remnant is a coordinated phrase, not a
closed clause"). The canon's Rule 20 precedent agrees ("and also her mistress, the queen, and
the king," → merge). The series rule (each member its own line) starts at three members;
here there are two "concerning" phrases.

**The case for a break.** Unlike 1 Ne 4:21, this member is long and carries a clause of its
own ("which was to be brought to pass through …"). That is the distinction a30 (c) drew for
verbs: a member that carries more of its own takes a line; a bare one stays joined.

**Options.** (a) keep the rule: a coordinated phrase never takes its own line unless it is
the third-or-later member of a series; (b) a coordinated phrase that carries a clause of its
own (a relative or other finite clause) may take its own line, starting at its connective
("and also concerning …"); a bare phrase still joins (1 Ne 4:21 unchanged).
**Recommend (b), measured on the gold yardstick before it ships** — it extends a30's logic
to phrases and matches your instinct here. It touches the framework's m37 (b) wording, so
atu-method would need to agree it is a BoFM refinement, not a contradiction.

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
