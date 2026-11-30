# Pending Decisions — readers-bofm

Open decisions only — each one **Stan's to make**. Each carries the ask, the options,
a recommendation, and what happens next. If this file has no entries, nothing is
waiting on you. Decisions already made are in [`Decision-Log.md`](Decision-Log.md).

**Every decision has a permanent ID — `a1`, `a2`, `a3` …** An entry that bundles
several decisions carries one ID per decision, so each can be closed on its own.
- **To close one, say so by ID:** *"close a7: waive"*.
- **When closed, it leaves this file** and is entered in the log under the same ID.
- **IDs are never renumbered or reused.** A new decision takes the next unused number
  (next: **a36**).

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

### a34 — [2026-11-30] "…, saith the Lord" after the words — its own line, or joined?

**Context.** A speech tag placed *after* the words ("Wo be unto the Gentiles, saith the Lord
God of Hosts!"; "and a wife of youth, when thou wast refused, saith thy God.", 3 Ne 22:6)
attributes words already spoken. Since today's fix to reported speech (Alma 11:26 class)
the rules keep a short tag on the line of the words it attributes; the old pins and the
rule-28 validator put it on its own line ("…when thou wast refused, / saith thy God.").

**Options.** (a) the tag joins the words it attributes — it adds no new thought, only who
said it; (b) the tag takes its own line — it marks the speaker, which a reader hearing the
text needs; (c) (a) for short tags ("saith the Lord"), (b) when the tag is long or carries
more ("saith the Lord of Hosts, the God of the whole earth").
**Recommend (a)** — the bidirectional test: "saith thy God" cannot stand as a thought on its
own and needs the line before it. Your call either way; the validator follows the ruling.

---

### a35 — [2026-11-30] Does "O Lord" / "my brethren" still force its own line?

**Context.** The canon's Rule 15 (tightened 2026-04-26) gives a vocative its own line. Your
2026-11-30 rulings now keep some lines whole that contain one: "And I know, O Lord, that
thou hast all power …" (Ether 3:4 — the complement stays with "know", R17); "Thou art
merciful, O God, for thou hast heard my prayer" (Alma 33:4 — an in-sentence *for* joins,
a22). The vocative validator flags these.

**Options.** (a) the November rulings win: a vocative sits where the grammar puts it and
never by itself breaks a complement or a joining reason; it takes its own line only at
the head of an address ("O my son, …"); (b) Rule 15 wins: the vocative always takes its
own line, even if that cuts "know / that" or "merciful / for".
**Recommend (a)** — (b) would re-cut the complements you ruled must stay joined.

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
