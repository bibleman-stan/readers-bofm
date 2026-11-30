# Reason-clause markers the rules miss — audit, 2026-11-30

Follow-up to decision a11 (reason-*for* breaks like *because*). Run read-only by a
background agent; its scripts and full per-marker listings are in the session
scratchpad (not kept). Two of its claims were re-verified by hand in the main session —
marked ✔ below. Counts are from the live parse unless marked *hand-read* or *estimate*.

## The headline: R6 is not carried out even for *because* ✔

The rulebook says a trailing *because*-clause **must** get its own line
([`colometry-canon.md:521`](../1-method/colometry-canon.md)). The code that builds the
edition deliberately does the opposite: a clause opened by *any* linking word —
*because, that* (purpose), *so, insomuch, though, when, after, while* — is joined to its
main clause ([`bofm_v1_fabric.py:352-361`](../5-machinery/scripts/bofm_v1_fabric.py)),
with the comment that the old R6/R7 splits *"manufactured the stranded 'because thou
art merciful,' / 'that they might take it away' fragments the bidirectional audit
flagged (338 'that' + 70 'because')."* That reversal never reached the rulebook.

Result on the page: of trailing *because*-clauses, 27 start their own line and 128
share a line (parse-based). Independent text scan: 216 lines carry a clause-*because*;
in 162 it is mid-line ✔. Meanwhile reason-*for* — same meaning — mostly **does** get its
own line (772 of 886 trailing), because a different code path splits *for* + its own
subject. Same job, opposite treatment.

## Other reason markers no rule covers

| marker | reason uses | own line / shared | parse can tell reason from other senses? |
|---|---:|---|---|
| **as** | ~36 of 306 clause-opening (*hand-read*) | most share a line | **no** — time (*as he went forth*), comparison (*as I have done*), oath (*as the Lord liveth*) all tagged the same |
| **seeing (that)** | 14 of 23 (*hand-read*) | 3 / 10 (1 unparsed) | **no** — "perceiving" (*Alma, seeing that the words of Amulek…*) tagged the same |
| **since** | 5 of 19 (*hand-read*) | 1 / 4 | **no** — mostly time (*since the world began*) |
| **inasmuch as** | ~3 of 31 (*hand-read*) | — | **no** — ~25 are conditions ("to the extent that") |
| **insomuch as** | 1–2 | — | medium |
| **forasmuch as** | 2 (Isaiah) | both start a line | the parse mis-tags it as a main verb |
| **for that** | 1 (Alma 21:21) | shared | — |
| **considering that** | 1 (Alma 25:15) | own line | — |

About 65 reason clauses in all, ~40 sharing a line. Not reason markers here: *whereas*
(never occurs), *in that* (all prepositional), *now that* (both purpose).

Examples sharing a line: Mosiah 1:17 *"Therefore, as they were unfaithful they did not
prosper…"* · Alma 12:18 *"and they cannot die, seeing there is no more corruption."* ·
Alma 22:14 *"And since man had fallen he could not merit anything of himself;"* ·
Helaman 11:25 *"…inasmuch as there were dissenters that went forth unto them."*

## Reason-*for*: the parse hides about a third

The parse tags 1,090 reason-*for* as conjunctions, but tags another **257** as a
preposition although a clause follows (*"for behold"* 228, *"for he"*, *"for verily"*),
and a 25-line sample suggests ~180 more (*estimate*). **Implementing a11 must not rely
on the parse's conjunction tag alone.**

## Same drift in neighbouring rules

| marker | job | mid-line | rule |
|---|---|---:|---|
| *insomuch that* | result | 164 of 178 | R27 says split by default — mostly not done |
| *lest* | negative purpose | 61 of 70 | none (R7 fires only on *that* + modal) |
| *so that* | purpose/result | 12 of 14 | none |
| *though / although* | concession | 5 of 7 | joined as frame words |

## Proposed R6 wording (by job, not by word)

*"A clause with its own subject and verb, opened by a marker whose job is to give the
reason for its main clause, starts its own line."* Markers in one registry, like the
discourse-word table: **always reason** — *because, because that, for* (conjunction),
*for that, forasmuch as*; **reason only if a sense check passes** — *as, since, seeing
(that), insomuch as, inasmuch as, considering that* → a review bucket, never an
automatic split, since the parse cannot tell their senses apart. Fronted reason clauses
keep R6's existing review rule.

## Side finding — the checkers read an old parse ✔

The validators locate their parse at `data/parses/llm-direct/`
([`line_mapping.py:43`](../5-machinery/validators/parsing/line_mapping.py)), last
written 2026-05-10. The live parse is `data/parses/v0-cache-conllu/` (CLAUDE.md), last
corrected 2026-06-04. Every grammar correction since May 10 is invisible to the
checkers — one more reason the validator baseline stopped working as a control (a7).
