# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a41**).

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

**Measured** (on the 2026-12-01 base, gold 0.776): S1 0.777, S2 0.775, S3 0.776, all three
0.776. The gold holds few such boundaries, so your reading is the test. The only gold verse
against any site is Alma 32:4 (S2).

**Order:** atu-method asks that this wait for your answer to its **m43** (in May you demoted
"camera angle" to a caveat; m43 asks whether a38 supersedes that in part).

**Options, per site:** ship · hold · ship with changes (name a verse that reads wrong).
**Recommend: ship S2 and S1, hold S3.** S2 is the narrative's "when X had done this, / Y
did that" hinge — the clearest camera cut; S1 is gold-positive; S3 rests on no prior
permission and is where a picture and a plain manner phrase are hardest to tell apart.

---

### a40 — [2026-12-01] The zoom-in: may a description of a place or person take its own line?

**Context.** Mosiah 18, which you named as the better test, shows a camera move a38 cannot
reach. Nobody new takes over; the narrator stops the action to describe a place or a
person:
- 18:4 "…did go forth to a place which was called Mormon, / having received its name from
  the king, / being in the borders of the land / having been infested … by wild beasts."
- 18:5 "and Alma resorted thither, / there being near the water a thicket of small trees, /
  where he did hide himself in the daytime from the searches of the king."
- 18:12 "And now it came to pass that Alma took Helam, / he being one of the first, / and
  went and stood forth in the water, and cried, saying:"

**What the rules say today: no.** Each zoom is a participle ("having received", "being")
or a "there being" phrase. None has a finite verb of its own, so it fails the framework's
forward-closure test (§2.1: a line must be able to stand as a complete thought) and binds.
a38 cannot open these, because a cue may only activate a break the grammar already allows
(m27). This needs a new permission. It is also cross-corpus (the framework's §2.1), so
atu-method would have to agree.

**Options.** (a) **A description aside may take its own line** when it follows a finished
clause and describes a place or person just named (18:4, 18:5, 18:12), never inside a
subject before its verb (18:1 "Alma, who had fled from the servants of king Noah,
repented…" stays whole). Built narrow, measured on the gold, and shown to you on Mosiah 18
before shipping. (b) Keep the rule: a participle binds.
**Recommend (a), as a proposal to atu-method first.** It is the zoom you described, it
reads well in all three verses, and the existing "coordinator-led participial beat" rule
already lets some participles stand. But it bends §2.1, so atu-method must weigh in before
it is built.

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
