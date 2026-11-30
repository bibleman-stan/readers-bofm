# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a34**).

Same name and format as `atu-nlp-wiki/Pending-Decisions.md`, deliberately — one
place to look, in every repo.

---

### a30–a32 — [2026-11-30] Three rule questions raised by your Mosiah 2 and 18 hand edits

**Context.** You re-broke Mosiah 2:21, 18:8, 18:9 and 18:10 by feel. The regenerated
text would have overwritten those lines, so they are now **pins** (in `overrides.json`,
decision a13) and ship exactly as you wrote them. Under a13 a pin that shows a rule is
missing goes here; once you decide and the rule is in the code, the pin is dropped.
Each question below is what the rules do today vs what you did.

**a30 — Members of a series that share one subject: own lines?**
"him who has created you from the beginning, / and is preserving you from day to day,
/ by lending you breath …" (2:21) · "as ye are desirous to come into the fold of God, /
and to be called his people, / and are willing to bear one another's burdens" (18:8) ·
"yea, and comfort those that stand in need of comfort, / and to stand as witnesses of
God …" (18:9). The rules keep each series on one line, because the later members share
the first one's subject and the canon binds a predicate with no subject of its own. You
split every member. **Options:** (a) your way — each member of a series of predicates
takes a line; (b) keep the rule and drop the pins; (c) split only when a member is a
full thought on its own (has its own object or complement). **Recommend (c)**: it
covers all three verses and keeps short pairs ("arise and go") together.
*Further evidence (your Alma 12:15 re-break, 2026-11-30):* "we must come forth and
stand before him in his glory, … and dominion, / and acknowledge to our everlasting
shame that …" — you split off the member with its own complement and kept "come forth
and stand" together, which is exactly (c).

**a31 — A purpose clause after a list: whose purpose is it?**
18:8 "… and are willing to bear one another's burdens, that they may be light". a21
splits a trailing purpose clause after a list (the purpose belongs to the whole list),
so the rules give "… bear one another's burdens, / that they may be light". You joined
it: the burdens are what is made light — the purpose belongs to the last member only.
**Options:** (a) the a21 list license applies only when the purpose belongs to the
whole list — judged by what the purpose clause is about (here "they" = the burdens);
(b) leave a21 as is. **Recommend (a)**; it is the precise form of what a21 meant.

**a32 — First member of a that-series: with its word, or on its own line?**
18:10 "as a witness before him that ye have entered into a covenant with him, / that ye
will serve him …, / that he may pour out his Spirit …". The rules put all three
that-clauses on their own lines (a21 stack). You kept the first on the line of the word
it completes ("a witness … that ye have entered"), and split the rest. **Options:**
(a) your way, everywhere — the first member stays with the word it completes, later
members each take a line; (b) keep all members on their own lines (today's rule).
*Further evidence:* you re-broke Alma 12:15 (2026-11-30) the same way — "and acknowledge
to our everlasting shame that all his judgments are just; / that he is just in all his
works, / and that he is merciful …, / and that he has all power …". Two verses, one
pattern. **Recommend (a).** (Both verses are pinned to your lines until you rule.)

---

### a33 — [2026-11-30] Does a citation of scripture count as a quotation?

**Context.** Your re-break of Alma 12:21 (pinned, ships as you wrote it):
"What does the scripture mean, which saith that / God placed cherubim and a flaming
sword on the east of the garden of Eden, / lest our first parents should enter …".
What follows "saith that" is Genesis 3:22–24, paraphrased.

**What the rules say today.** "saith **that** X" is reported speech, which stays joined
(a17), and a joining *that* never ends a line. atu-method's m33 counts quote-status
only when it is shown by a deictic shift (the quoted words have their own "I", "you",
"here", "now"). "God placed …" is third person, so nothing shifts — and a citation of
*narrative* scripture never can, because the source is itself third-person narrative.
So the rules cannot see this as a quotation, and the break is not licensed.

**The case for your break.** In Early Modern English "saith that" before a cited text
works like a colon — the *that* introduces the words, it does not subordinate them
(like Greek *hoti* introducing a direct quotation, which the GNT engine already
handles). The text even marks the source: "the scripture … saith". The canon already
keeps *that* on the frame line before a quotation ("thou saidst that:").

**Options.** (a) A citation of scripture — a speech verb whose subject is the scripture,
a prophet's words, or "it is written", followed by the cited words — counts as a
quotation: the citation starts its own line and *that* stays on the frame line; (b) keep
today's rule (cited words introduced by *that* stay joined).
**Recommend (a)** — it is the case m33's deictic test cannot reach, and the subject
("the scripture saith") marks it without guessing. Goes to atu-method too, since m33 is
theirs.

(The other break in your 12:21, before "lest our first parents …", is grammatical: a
negative-purpose clause, a real clause boundary that a21 ranks low by default; the
line's length — 42 words — is what made you look, which is what a5's length flag is for.)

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
