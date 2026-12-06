# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\v5_head`. Parse, deployed side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`; candidate side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_compound_coord_ud.py | env | 8 | 7 | 36 | 38 | 4 | 2 |

**Scanned** (the validator's own `Books/Files scanned` line; `[skip]` = books it skipped):

| validator | scanned deployed | scanned candidate | skips deployed | skips candidate |
|---|---:|---:|---:|---:|
| validate_compound_coord_ud.py | 15 | 15 | 0 | 0 |

### validate_compound_coord_ud.py — 4 new

- [1nephi] @1nephi 13:35 head='seed' conj='seed' (over-length-cap (98>85))
- [alma] @alma 16:19 head='coming' conj='resurrection' (over-length-cap (113>85))
- [alma] @alma 23:14 head='hearts' conj='hearts' (over-length-cap (95>85))
- [ether] @ether 11:7 head='wars' conj='famines' (over-length-cap (88>85))

### validate_compound_coord_ud.py — 2 cleared

- [3nephi] @3nephi 6:11 head='merchants' conj='lawyers' gov='were'(be) -> 3nephi 6:11
- [mormon] @mormon 9:5 head='nakedness' conj='glory' (over-length-cap (97>85))
