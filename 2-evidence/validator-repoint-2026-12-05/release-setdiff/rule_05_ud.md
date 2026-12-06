# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\v5_head`. Parse, deployed side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`; candidate side: `C:\Users\bibleman\repos\readers-bofm\data\parses\v0-cache-conllu`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_rule_05_ud.py | env | 218 | 213 | 218 | 213 | 7 | 12 |

**Scanned** (the validator's own `Books/Files scanned` line; `[skip]` = books it skipped):

| validator | scanned deployed | scanned candidate | skips deployed | skips candidate |
|---|---:|---:|---:|---:|
| validate_rule_05_ud.py | 15 | 15 | 0 | 0 |

### validate_rule_05_ud.py — 7 new

- [alma] @alma 57:14 'stones' (NOUN, sz=14) OR 'thing' (NOUN, sz=9) -> alma 57:14
- [ether] @ether 14:1 'shelf' (NOUN, sz=12) OR 'place' (NOUN, sz=9) -> ether 14:1
- [helaman] @helaman 11:24 'them' (PRON, sz=6) OR 'dissenters' (NOUN, sz=4) -> helaman 11:24
- [jacob] @jacob 1:4 'preaching' (NOUN, sz=11) OR 'prophesying' (NOUN, sz=2) -> jacob 1:4
- [jacob] @jacob 1:4 'preaching' (NOUN, sz=11) OR 'revelation' (NOUN, sz=5) -> jacob 1:4
- [mormon] @mormon 5:18 'sail' (NOUN, sz=11) OR 'anything' (PRON, sz=7) -> mormon 5:18
- [mosiah] @mosiah 25:23 'Christ' (PROPN, sz=5) OR 'God' (PROPN, sz=3) -> mosiah 25:23

### validate_rule_05_ud.py — 12 cleared

- [1nephi] @1nephi 19:4 'gives' (VERB, sz=20) OR 'gives' (VERB, sz=16) -> 1nephi 19:4
- [1nephi] @1nephi 21:24 'taken' (VERB, sz=14) OR 'delivered' (VERB, sz=5) -> 1nephi 21:24
- [2nephi] @2nephi 6:16 'taken' (VERB, sz=14) OR 'delivered' (VERB, sz=5) -> 2nephi 6:16
- [3nephi] @3nephi 17:7 'lame' (ADJ, sz=26) OR 'deaf' (ADJ, sz=4) -> 3nephi 17:7
- [3nephi] @3nephi 17:7 'lame' (ADJ, sz=26) OR 'withered' (VERB, sz=4) -> 3nephi 17:7
- [alma] @alma 31:37 'eat' (VERB, sz=15) OR 'drink' (VERB, sz=5) -> alma 31:37
- [alma] @alma 41:4 'raised' (VERB, sz=31) OR 'misery' (NOUN, sz=11) -> alma 41:4
- [alma] @alma 41:5 'raised' (VERB, sz=55) OR 'good' (ADJ, sz=8) -> alma 41:5
- [alma] @alma 43:38 'shielded' (VERB, sz=37) OR 'shielded' (VERB, sz=26) -> alma 43:38
- [helaman] @helaman 4:22 'laws' (NOUN, sz=16) OR 'that' (PRON, sz=12) -> helaman 4:22
- [moroni] @moroni 7:36 'last' (VERB, sz=22) OR 'be' (VERB, sz=13) -> moroni 7:36
- [moroni] @moroni 7:36 'last' (VERB, sz=22) OR 'stand' (VERB, sz=5) -> moroni 7:36
