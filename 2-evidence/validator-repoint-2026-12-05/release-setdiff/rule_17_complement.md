# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\v5_head`. Parse, deployed side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`; candidate side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_rule_17_complement_integrity.py | v2dir | 13 | 12 | 13 | 12 | 1 | 2 |

**Scanned** (the validator's own `Books/Files scanned` line; `[skip]` = books it skipped):

| validator | scanned deployed | scanned candidate | skips deployed | skips candidate |
|---|---:|---:|---:|---:|
| validate_rule_17_complement_integrity.py | 15 | 15 | 0 | 0 |

### validate_rule_17_complement_integrity.py — 1 new

- [DEVIATION] alma 18:17 [desirest]

### validate_rule_17_complement_integrity.py — 2 cleared

- [DEVIATION] alma 32:34 [know]
- [DEVIATION] mosiah 5:12 [remember]
