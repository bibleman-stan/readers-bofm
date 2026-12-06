# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\v5_head`. Parse, deployed side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`; candidate side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_rule_19_ud.py | env | 80 | 78 | 3153 | 3151 | 2 | 4 |

**Scanned** (the validator's own `Books/Files scanned` line; `[skip]` = books it skipped):

| validator | scanned deployed | scanned candidate | skips deployed | skips candidate |
|---|---:|---:|---:|---:|
| validate_rule_19_ud.py | 15 | 15 | 0 | 0 |

### validate_rule_19_ud.py — 2 new

- [alma] @alma 19:29
- [alma] @alma 50:7

### validate_rule_19_ud.py — 4 cleared

- [1nephi] @1nephi 17:27
- [2nephi] @2nephi 8:17
- [alma] @alma 24:28
- [ether] @ether 2:12
