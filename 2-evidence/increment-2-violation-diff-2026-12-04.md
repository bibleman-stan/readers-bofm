# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\inc2_cand`. Parse for both sides: `C:\Users\bibleman\repos\readers-bofm\data\parses\llm-direct`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_polysyndetic_verb_chain_ud.py | env | 130 | 131 | 191 | 192 | 1 | 0 |

### validate_polysyndetic_verb_chain_ud.py — 1 new

- [alma] sent=470 head='come' + chain [stand + acknowledge] — shared ; split before 'stand'
# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\inc2_cand`. Parse for both sides: `C:\Users\bibleman\repos\readers-bofm\data\parses\llm-direct`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_rule_07_ud.py | env | 406 | 407 | 406 | 407 | 1 | 0 |

### validate_rule_07_ud.py — 1 new

- [alma] sent=1462 matrix='keep' (lemma=keep) + that may show
# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\inc2_cand`. Parse for both sides: `C:\Users\bibleman\repos\readers-bofm\data\parses\llm-direct`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_rule_15_vocative.py | corpusdir | 144 | 145 | 144 | 145 | 1 | 0 |

### validate_rule_15_vocative.py — 1 new

- [DEVIATION] alma 32:24
