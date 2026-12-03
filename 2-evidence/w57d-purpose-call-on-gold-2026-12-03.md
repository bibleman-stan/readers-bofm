# How well the parse calls a purpose clause, on PPCHE gold (w57 (d), 2026-12-03)

Asked by atu-method (measurement under m109 (a); no default change, nothing published), from the wiki's
w57 (d) evaluation design. It matters now because R7's purpose join is on and rests on this call.

**Gold** (PPCEME, the 1611 AV and Tyndale, marked by `5-machinery/scripts/ppche/ppche_build.py`
`phrase_marks`): a purpose infinitive is an IP-INF-PRP (AV 150, Tyndale 151 heads in the rebuilt
sentences); any other IP-INF (complement, subject) is the negative (AV 451, Tyndale 472); a finite purpose
clause is a CP-ADV opened by "that" whose clause has may / might (AV 122, Tyndale 28), against CP-THT
complement that-clauses of the same shape (AV 17, Tyndale 1). (atu-method's grep counted 158 / 156
IP-INF-PRP labels over the six .psd files; the counts here are clause heads that survive the conversion,
traces and empty clauses removed.) Calibration asserted: John 1:7 "to beare witnesse" is a gold purpose
infinitive (and "that all men through him might beleeue" a finite one); a complement infinitive after
"began" is not.

**Measured** (`5-machinery/scripts/ppche/purpose_eval.py`; Stanza as the edition runs it, pre-tokenised
on the gold tokens; a second coordinated purpose, a conj of the first in UD, takes the first's call):

| text | call | gold purpose | gold other | right | false | missed | precision | recall |
|---|---|---|---|---|---|---|---|---|
| AV 1611 | **any trailing purpose, finite or not, any verb (primary)** | 272 | 468 | 127 | 101 | 145 | **56%** | **47%** |
| AV 1611 | infinitives: the parse's advcl | 150 | 451 | 109 | 100 | 41 | 52% | 73% |
| AV 1611 | infinitives: R7's site test (motion verbs only) | 150 | 451 | 36 | 9 | 114 | 80% | 24% |
| AV 1611 | finite "that … may/might": the parse's advcl | 122 | 17 | 18 | 1 | 104 | 95% | 15% |
| Tyndale | **any trailing purpose (primary)** | 179 | 473 | 111 | 117 | 68 | **49%** | **62%** |
| Tyndale | infinitives: the parse's advcl | 151 | 472 | 107 | 117 | 44 | 48% | 71% |
| Tyndale | infinitives: R7's site test | 151 | 472 | 28 | 12 | 123 | 70% | 19% |
| Tyndale | finite: the parse's advcl | 28 | 1 | 4 | 0 | 24 | 100% | 14% |

**What it says.**
- The parse's own purpose call is close to a coin toss on precision (about half of what it calls purpose is
  purpose) and misses about half of the purpose clauses. On finite "that … may/might" purpose clauses it
  almost never says purpose (14-15% recall): it makes them complements, parataxis or conjuncts.
- R7's narrower test is more precise (70-80%) but finds only a fifth of the purpose infinitives. Its false
  calls are mostly complement infinitives on motion verbs - and a complement infinitive joins its verb
  anyway under the complement bar, so an R7 false join costs little; its misses are the cost.
- So the purpose decision is not one to leave to the parse or to the motion-verb shape. By atu-method's
  rule the follow-up options (a lever-2 purpose class, or review) go to Stan; nothing joins silently.

**Hand check, 30 disagreements** (first scoring, before the conjunct correction): **17 Stanza wrong, 5 gold
or scoring convention, 8 ambiguous.** Stanza wrong: complements called purpose ("sought the more to kill
him", "the land which the Lord sware … to giue vnto them", "counted worthy to suffer shame"), purposes
called complements or parataxis ("Get you vp … , that I may consume them" as ccomp; "This he said to prove
him" as xcomp; "deliuered he him … to be crucified" as xcomp). Convention: a second coordinated purpose as
conj (the scoring fix above), "go ouer to possesse it" marked IP-INF but read as purpose, a copular head.
Ambiguous: a purpose clause after a full stop ("That the saying might be fulfilled …"), "beckening … to
hold their peace", "for to come".

**On BoFM's own parse** (the 2a19b1a lesson), the wiki's claim checked, not assumed: Mosiah 18:3 "he taught
them privately, that it might not come to the knowledge of the king" (come: ccomp of taught); 18:25 "set
apart that they should gather" (gather: ccomp of set); 18:31 "these things were done in the borders of the
land, that they might not come to the knowledge of the king" (come: ccomp of done). All three are purpose
clauses the parse reads as complements, as the wiki said.
