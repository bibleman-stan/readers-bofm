# Load-time repair firings on the folded parse that the pre-fold parse did not have (2026-12-05)

atu-method asked for these (2026-12-05): the audit saw each repair's output only where the repair fired on the pre-fold
parse, so a token a repair moves only on the corrected tree is an unaudited parse change the fold made. Source:
`repair_firings.py --changes <repair>` on data/parses/v0-cache (folded) and on v0-cache.2026-12-05-fold-bak (pre-fold);
a row is new when its (verse, sentence, token) was not moved by that repair before. The value is deprel>head-word#id,
before the repair and after it. "audited" = the audit sets that token, so the loader puts the audit's value back.

| repair | token changes pre-fold | folded | new on the folded parse | new on an audited token |
|---|---|---|---|---|
| BOFM-R-WLD | 37 | 33 | 0 | 0 |
| BOFM-R-REL | 82 | 56 | 5 | 4 |
| BOFM-R-NEEDS | 173 | 160 | 0 | 0 |
| BOFM-R-CROSS-N | 20 | 20 | 12 | 12 |
| BOFM-R-CMP | 19 | 15 | 2 | 2 |
| BOFM-R-CROSS | 21 | 9 | 2 | 1 |
| BOFM-R-INV | 3 | 1 | 0 | 0 |
| BOFM-R-CC | 4 | 2 | 0 | 0 |
| BOFM-R-THERE | 2 | 2 | 0 | 0 |
| BOFM-R-VOC | 4 | 0 | 0 | 0 |

## BOFM-R-REL: 5 new

| verse | word (sent:id) | folded value | value the repair sets | audited |
|---|---|---|---|---|
| 2nephi 7:10 | feareth (0:6) | acl:relcl>Who#1 | acl:relcl>you#4 | yes |
| alma 10:14 | lawyers (0:14) | acl:relcl>men#5 | acl:relcl>them#10 | yes |
| alma 12:29 | caused (0:11) | acl:relcl>angels#4 | acl:relcl>them#8 | yes |
| 3nephi 9:9 | destroy (0:60) | acl:relcl>murders#50 | acl:relcl>they#57 |  |
| 3nephi 14:9 | give (0:18) | acl:relcl>man#3 | acl:relcl>you#7 | yes |

## BOFM-R-CROSS-N: 12 new

| verse | word (sent:id) | folded value | value the repair sets | audited |
|---|---|---|---|---|
| 1nephi 9:1 | things (0:35) | conj>things#4 | conj>Lemuel#27 | yes |
| 1nephi 13:35 | seed (0:53) | conj>seed#40 | conj>unbelief#48 | yes |
| 1nephi 13:36 | rock (0:16) | conj>gospel#8 | conj>Lamb#12 | yes |
| 1nephi 13:36 | salvation (0:19) | conj>gospel#8 | conj>Lamb#12 | yes |
| 2nephi 29:2 | father (0:23) | conj>thee#15 | conj>Nephi#17 | yes |
| words-of-mormon 1:18 | prophets (0:32) | conj>king#9 | conj>soul#27 | yes |
| alma 21:11 | Ammah (0:45) | conj>Muloki#36 | conj>word#39 | yes |
| 3nephi 9:10 | inhabitants (0:38) | conj>city#5 | conj>fire#34 | yes |
| 3nephi 16:7 | unbelief (0:18) | conj>belief#6 | conj>Father#12 | yes |
| 3nephi 25:1 | stubble (0:29) | conj>cometh#6 | conj>oven#12 | yes |
| 3nephi 28:9 | sorrow (0:18) | conj>pain#8 | conj>flesh#15 | yes |
| ether 6:4 | food (0:27) | conj>manner#12 | conj>water#23 | yes |

## BOFM-R-CMP: 2 new

| verse | word (sent:id) | folded value | value the repair sets | audited |
|---|---|---|---|---|
| 1nephi 4:33 | man (0:24) | conj>fear#16 | ccomp>fear#16 | yes |
| moroni 7:15 | know (0:18) | advcl>given#9 | ccomp>judge#13 | yes |

## BOFM-R-CROSS: 2 new

| verse | word (sent:id) | folded value | value the repair sets | audited |
|---|---|---|---|---|
| 3nephi 11:8 | wist (0:78) | conj>turned#60 | conj>open#68 |  |
| 3nephi 24:10 | open (0:35) | ccomp>prove#20 | ccomp>saith#25 | yes |

## Reading

- **BOFM-R-WLD's rise (29 → 75 in `repair()`'s count) moves no new token.** Its second branch counts a firing whenever "would" + a following *that*-clause is in place, and sets "would" VERB and the clause ccomp even when they already are; the audit set that shape in many "I would that ye …" sentences, so the count rose while the tokens it changes fell (37 → 33, none new).
- **New token changes: 21, of which 19 fall on audited tokens** (the loader re-applies the audit's value after the repairs, so these are no-ops in the parse the engine reads) **and 2 are unaudited parse changes the fold made:** 3 Ne 9:9 'destroy' (BOFM-R-REL, the cleft "it was they that did destroy": relcl murders → they) and 3 Ne 11:8 'wist' (BOFM-R-CROSS: conj turned → open). Sent to atu-method to read.
