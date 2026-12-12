# Discourse words — one table (PROPOSAL)

**Status:** decisions **a1–a4 APPROVED by Stan, 2026-11-30** — all four as
recommended. **a3 was reversed the same day by a17:** the *"Verily I say unto you"*
formula frames the speaker's own words, so it joins what follows; a *quotation* (the
*I/you* changes) is what starts a new line. a18 adds that an amplifier line closes where
the main thought resumes. **Not yet canon,
and no code has changed:** the rule edits happen at step 5 of the order of work below,
after the Mosiah trial and the §7.3 audit. Rulings recorded in
[`bofm-decision-log.md`](../bofm-decision-log.md).

---

## Why this exists

Words like *yea*, *even*, *behold* and *verily* are handled in **eight separate
lists** — two in the framework, five in the code, one in a validator — and the lists
have drifted apart. *yea* is in all eight; *behold* in four; *verily* in three;
*even* in none. Each list was added to fix one case, so each answers a slightly
different question, and that is what keeps producing contradictions:

| contradiction | one side | other side |
|---|---|---|
| a *yea* phrase with no verb of its own | **split** — [framework.md:81](../../atu-method/1-method/framework.md) "Discourse-particle amplification", worked example 1 Nephi 11:1 | **don't split** — [framework.md:114](../../atu-method/1-method/framework.md) "NOT a shared subject / object / prepositional phrase" |
| "Verily I say unto you" | **own line** — [colometry-canon.md:41](colometry-canon.md) *"Formula stands on its own line; content clause leads next line"* | **joins its content** — [framework.md:44](../../atu-method/1-method/framework.md) *"binds its content — it is a complement-taker"* |
| a leader word at the end of a line | **never** — leaders "lead, never alone" ([bofm_generate.py:1068](../5-machinery/scripts/bofm_generate.py)) | the code only moves a leader when the **whole line** is leaders ([bofm_generate.py:1084](../5-machinery/scripts/bofm_generate.py)) |

What the reader sees: 1 Nephi 11:1 shows *"yea, into an exceedingly high
mountain…"* on its own line only because that verse is pinned by hand in
`overrides.json`; Mosiah 29:40 has the same construction (*"yea, for that lucre
which doth corrupt the soul"*), is not pinned, and is merged. 3 Nephi 11:29 puts the
verily-formula on its own line; 3 Nephi 14:1 joins it to *"Judge not."* Forty-one
deployed lines end on a stranded *yea*.

Fixing these one word at a time is bug-swatting. This table replaces the eight lists.

---

## The idea in one sentence

**Decide by the word's *job*, not by the word.** *yea* is sometimes a short answer,
sometimes an amplifier, sometimes the opening of a full statement — three jobs, three
different right answers. Decide each job once; then every word that can do that job
inherits the decision.

The job is identified from **what follows the word** (grammar), never from the
punctuation around it — the framework gives punctuation zero force
([framework.md:101](../../atu-method/1-method/framework.md)).

---

## The jobs

| | job | what it looks like | what it does to the line |
|---|---|---|---|
| **A** | **Short answer** | *"I say unto you, Nay."* — *"Yea."* after a speech verb | Stays on the speech line. **Unchanged** (existing short-answer rule). |
| **B** | **Amplifier** — restates or intensifies something in the line before; what follows has no main verb of its own | *"yea, for that lucre which doth corrupt the soul"* · *"even the church of God"* · *"yea, into an exceedingly high mountain"* | **Starts a new line** — *proposed, a1 + a2.* |
| **C** | **Clause opener** — what follows has its own subject and verb | *"behold, ye have become subjected to the spirit of the devil"* · *"yea, I make a record"* | **Not a discourse-word decision.** The clause rules decide like any other clause; the word rides at the head of whatever line the clause gets. |
| **D** | **Fixed formula** | *"Verily, verily, I say unto you"* · *"thus saith the Lord"* | **One ruling needed** — *a3.* |
| **E** | **Form of address** | *"O Lord,"* · *"O my son,"* | **Unchanged.** BOFM-R15 keeps the address itself in one piece. Listed only so the table is complete. |
| **F** | **Pronouncement** | *"wo unto Jerusalem"* · *"wo be unto them"* | **Starts a new line** — *proposed, a4.* |
| **G** | **Stranded** — a leader word with nothing after it on its line | *"…come against us; and behold"* (Mosiah 20:19) · *"…a descendant of Joseph; yea, even"* (1 Nephi 5:14) | **Always moves to the start of the next line.** A code bug against an existing rule — no decision needed. |

### Rules that apply to every job

1. **Never leave a leader stranded** (job G). This sits above everything else.
2. **A new line must carry more than the marker words.** *"yea, even"* alone is never a line.
3. **Stacked markers count as one.** *"yea, even the Father"* breaks before *yea*, never between *yea* and *even*.
4. **The grammar bans still hold.** No job may leave a line ending on *and*, *the*, a preposition, or split a verb from its object (BOFM-R9–BOFM-R13a).

---

## Word by word

| word | jobs it can do | how to tell which |
|---|---|---|
| **yea** | A, B, C | after a speech verb + nothing else → A; own subject + verb follows → C; otherwise → B |
| **even** | B, or opens a subordinate clause | followed by *as / that / if* + a clause (*"even as their fathers did dwindle"*, *"even that ye may have success"*) → subordinate clause, the clause rules handle it; otherwise a restating phrase → B |
| **behold** | C, presentative, or a plain verb | own subject + verb follows → C; *"behold, a/an X"* → presentative, already passes the grammar test ([framework.md:42](../../atu-method/1-method/framework.md)); *"lift up thine eyes… and behold"* → the verb "look", not a discourse word |
| **verily** | D (almost always) | the *"verily … I say unto you/thee"* formula → D |
| **nay** | A, C | as *yea* |
| **wo** | F, or a noun | *"wo (be) unto …"* → F; *"everlasting wo"* → a noun, not a discourse word |
| **O** | E | always E |
| **lo** | B, C | as *yea*; only 4 occurrences in the whole book |
| **now** / **and now** | C, leader | leader only; never stranded (G) |
| **or rather** | B, C | already registered alongside *yea*; follows *yea*'s decisions |
| **for** | C, or a preposition | own subject + verb follows (*"for thus were they called"*, Mosiah 18:8) → a reason clause, job C, gets its line from the clause rules ([framework.md:109](../../atu-method/1-method/framework.md) names it); otherwise a preposition (*"for gain"*, *"yea, for that lucre"*) → not a discourse word. The parser separates the two (991 conjunction, 1,528 preposition). Whether reason-*for* breaks like *because*: see **a11**. |
| **amen** | closing word | leave as is |

### The one hard case: "even"

*even* cannot be identified by the comma in front of it (punctuation has no force), and
plain *even* also appears inside clauses (*"can ye pay even one senine?"*). The test
has to come from the grammar: *even* at the head of a phrase that **repeats the role of
a phrase in the line before** (*"the church, even the church of God"*). Whether the
parser marks that reliably is **unknown until it is tried on Mosiah** — this is the
part most likely to need adjusting.

---

## How often each word appears

Text scan of the deployed edition, 2026-11-30, with
[`discourse_marker_census.py`](../5-machinery/scripts/discourse_marker_census.py). *Mid*
= real content on both sides within a line; *stranded* = last real word on its line.
Counts are approximate (*now* and *even* only counted after punctuation or *and/yea*),
and the stranded column includes the legitimate cases noted above.

| word | starts a line | mid-line | stranded |
|---|---:|---:|---:|
| yea | 899 | 308 | 41 |
| behold | 1,299 | 324 | 13 |
| even | 143 | 386 | 4 |
| O | 166 | 98 | 0 |
| wo | 63 | 22 | 3 |
| nay | 10 | 13 | 21 |
| verily | 69 | 7 | 0 |
| amen | 42 | 0 | 0 |
| lo | 4 | 0 | 0 |

Mid-line *behold* (324) is mostly job C — full clauses merged onto the clause before
(e.g. 1 Nephi 1:18 *"…yea, concerning the destruction of Jerusalem, behold he went
forth among the people…"*). That is the edition's general "lines too long" problem and
belongs to the clause rules. **This table deliberately does not touch it.**

---

## What replaces the eight lists

One data file of words and jobs; every list below becomes a view of it.

| today | where | becomes |
|---|---|---|
| particle-in-speech list | [framework.md:78](../../atu-method/1-method/framework.md) | jobs B, C inside reported speech |
| amplification allowance | [framework.md:81](../../atu-method/1-method/framework.md) | job B |
| `_MARKER_REGISTRY` | [bofm_generate.py:476](../5-machinery/scripts/bofm_generate.py) | job B |
| `_SHORT_ANSWER` | [bofm_generate.py:481](../5-machinery/scripts/bofm_generate.py) | job A |
| `_DISCOURSE_LEADERS` | [bofm_generate.py:395](../5-machinery/scripts/bofm_generate.py) | leaders (G) |
| `_LEADERS` | [bofm_generate.py:1065](../5-machinery/scripts/bofm_generate.py) | leaders (G) |
| `_LEAD_INTJ` | [bofm_v1_fabric.py:67](../5-machinery/scripts/bofm_v1_fabric.py) | job B + C openers of participle phrases |
| `CONNECTIVE_LEMMAS` | [validate_rule_20_ud.py:84](../5-machinery/validators/syntax/validate_rule_20_ud.py) | every word that may lead its own line |

---

## Decisions (Stan's)

**a1 — Amplifiers start a new line.** Replace framework §2.2 condition (ii) with:
*the phrase restates or intensifies something in the line just before it (borrowing
anything from that line is fine), and it carries more than the marker words.* Keep
condition (i), the closed word list — that is what actually stops unmarked parallel
phrases from being split.
→ **Recommend yes.** It makes framework lines 81 and 114 agree, fixes Mosiah 29:40,
and makes the hand-pin on 1 Nephi 11:1 unnecessary. *Cost:* loosens the one rule
that creates breaks; the Hebrew and Greek candidate markers (Hebrew *af*, Greek
*nai*) inherit the looser wording.

**a2 — *even* is an amplifier, like *yea*.**
→ **Recommend yes.** Without it, *"yea, even the Father"* and *", even the Father"*
come out differently. *Cost:* the detection problem above; needs the Mosiah trial
first.

**a3 — The verily formula: its own line, or joined to its content?**
- (a) **own line, always** — the BoFM rulebook's existing rule;
- (b) **joined** — the framework's existing rule;
- (c) own line when what follows is longer than one clause, joined when it is one
  short clause.

→ **Recommend (a).** It is the same fixed formula in every instance, so readers learn it as
a signal; it is a natural pause read aloud; and it moves in the direction the
measurements say the edition needs. *Cost:* contradicts framework §2.1 (line 44),
which also governs the Greek *amen lego hymin* in the GNT edition — **the GNT
consequence has not been checked.** *"thus saith the Lord"* has not been measured
here and should follow whatever is chosen.

**a4 — *"wo unto …"* starts its own line.**
→ **Recommend yes.** It is a pronouncement, not a restatement; the text itself writes
the fuller *"wo be unto"* (2 Nephi 28:15, Helaman 7:27, 13:14), so the missing verb
is recoverable. Small: about 22 mid-line cases.

---

## Order of work, and how we will know each step worked

1. **Fix stranded leaders (G).** Code only, no rule change. *Check:* lines ending on
   a leader word → zero, except short answers and *behold* as a verb.
2. **Build the one word file; point the eight lists at it — with no change in output.**
   *Check:* regenerate → byte-identical to before. This proves the refactor changed
   nothing before any decision is applied.
3. **Apply a1–a4 to Mosiah only, into a scratch folder.** Stan reads every changed
   *yea / even / verily / wo* line before and after.
4. **§7.3 adversarial audit** (over-merge and over-split lenses) and a **re-run of the
   33-verse hand-checked sample**, which has not been run since 2026-05-28.
5. **Only then edit the rules:** framework §2.2 (lines 111, 114), §2.1 (lines 44, 78,
   81); BoFM rulebook (lines 41, 285, 312–320); retraction-log entry for reversing the
   2 Nephi 23:5 exclusion.
6. **Regenerate book by book**, not all at once. The 2026-08-09 audit found 789
   deployed lines the current code does not reproduce (not re-checked since);
   regenerating everything at once would mix those with this change.

## Not covered

- Mid-line *behold* clauses and the edition's general coarseness — clause rules.
- How forms of address (*O*) break internally — BOFM-R15, unchanged.
- The 52 hand-pinned verses that contain a mid-line *yea* — each needs re-reading
  after step 3, since a rule change does not reach them.
