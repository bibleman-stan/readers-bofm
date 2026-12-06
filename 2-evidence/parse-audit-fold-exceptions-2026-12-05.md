# The parse-audit fold's exceptions: corrections undone by a load-time repair, and corrections refused

atu-method asked for both lists before it accepts the fold (2026-12-05). Source: `fold_overlay_to_v0.py --report`, run on
every landed audit file (det repairs; 1 Nephi + held; 2 Nephi; Jacob-Mosiah; Alma 1-30; Alma 31-63; Helaman-4 Nephi;
Mormon-Moroni; second pass, 22 entries) - 21,806 entries, 21,770 folded.

"Undone" means the fold wrote the audit's value into v0-cache, and a load-time repair (parse_repair.py, which runs on
every load) moved the token again. The repair named is found by replaying the repairs in the loader's order on the
folded token; the replay is checked to end where the loader does (m23).

## Undone by a load-time repair: 44

| repair | count |
|---|---|
| BOFM-R-REL | 24 |
| BOFM-R-CROSS-N | 13 |
| BOFM-R-CMP | 6 |
| BOFM-R-CROSS | 1 |

### BOFM-R-REL (24)

| verse | word (sent:id) | audit's value | audit's old | repair's value | file |
|---|---|---|---|---|---|
| 1nephi 10:8 | know (1:23) | acl:relcl > one#18 (VERB) | acl:relcl > you#20 (VERB) | acl:relcl > you#20 (VERB) | 1nephi-2026-12-05-confirmed.json |
| 2nephi 3:24 | do (0:13) | acl:relcl > one#6 (VERB) | acl:relcl > them#9 (VERB) | acl:relcl > them#9 (VERB) | 2nephi-2026-12-05-confirmed.json |
| 2nephi 7:10 | feareth (0:6) | acl:relcl > Who#1 (VERB) | advcl:relcl > you#4 (VERB) | acl:relcl > you#4 (VERB) | 2nephi-2026-12-05-confirmed.json |
| mosiah 5:11 | blotted (0:27) | acl:relcl > name#14 (VERB) | acl:relcl > you#22 (VERB) | acl:relcl > you#22 (VERB) | g1-jacob-mosiah-2026-12-05-confirmed.json |
| mosiah 21:30 | formed (0:51) | acl:relcl > Alma#40 (VERB) | acl:relcl > him#47 (VERB) | acl:relcl > him#47 (VERB) | g1-jacob-mosiah-2026-12-05-confirmed.json |
| alma 1:22 | began (0:9) | acl:relcl > many#5 (VERB) | acl:relcl > them#7 (VERB) | acl:relcl > them#7 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 5:29 | stripped (0:14) | acl:relcl > one#8 (VERB) | acl:relcl > you#10 (VERB) | acl:relcl > you#10 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 5:30 | make (0:15) | acl:relcl > one#10 (VERB) | acl:relcl > you#12 (VERB) | acl:relcl > you#12 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 10:13 | thought (0:9) | acl:relcl > some#5 (VERB) | acl:relcl > them#7 (VERB) | acl:relcl > them#7 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 10:14 | lawyers (0:14) | acl:relcl > men#5 (NOUN) | acl:relcl > them#10 (NOUN) | acl:relcl > them#10 (NOUN) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 12:29 | caused (0:11) | acl:relcl > angels#4 (VERB) | acl:relcl > them#8 (VERB) | acl:relcl > them#8 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 19:25 | said (0:13) | acl:relcl > many#9 (VERB) | acl:relcl > them#11 (VERB) | acl:relcl > them#11 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 19:32 | hear (0:10) | acl:relcl > many#4 (VERB) | acl:relcl > them#6 (VERB) | acl:relcl > them#6 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 32:4 | those (0:27) | acl:relcl > multitude#21 (PRON) | acl:relcl > him#23 (PRON) | acl:relcl > him#23 (PRON) | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 32:25 | humble (0:30) | acl:relcl > some#25 (VERB) | acl:relcl > you#27 (VERB) | acl:relcl > you#27 (VERB) | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 57:25 | perish (0:63) | acl:relcl > soul#58 (VERB) | acl:relcl > them#60 (VERB) | acl:relcl > them#60 (VERB) | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 57:25 | received (0:78) | acl:relcl > soul#72 (VERB) | acl:relcl > them#74 (VERB) | acl:relcl > them#74 (VERB) | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 60:27 | has (0:16) | acl:relcl > any#12 (VERB) | acl:relcl > you#14 (VERB) | acl:relcl > you#14 (VERB) | g3-alma-31-63-2026-12-05-confirmed.json |
| helaman 5:35 | Nephite (0:10) | acl:relcl > one#4 (PROPN) | acl:relcl > them#6 (PROPN) | acl:relcl > them#6 (PROPN) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 8:15 | slain (0:25) | acl:relcl > many#20 (VERB) | acl:relcl > them#22 (VERB) | acl:relcl > them#22 (VERB) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 14:9 | give (0:18) | acl:relcl > man#3 (VERB) | root > ROOT#0 (VERB) | acl:relcl > you#7 (VERB) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 15:2 | marveled (0:22) | acl:relcl > some#18 (VERB) | acl:relcl > them#20 (VERB) | acl:relcl > them#20 (VERB) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 20:40 | publisheth (0:25) | acl:relcl > him#16 (VERB) | acl:relcl > them#22 (VERB) | acl:relcl > them#22 (VERB) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| moroni 10:25 | doeth (0:38) | acl:relcl > one#34 (VERB) | cop > good#39 (AUX) | acl:relcl > you#36 (VERB) | g5-mormon-ether-moroni-2026-12-05-confirmed.json |

### BOFM-R-CROSS-N (13)

| verse | word (sent:id) | audit's value | audit's old | repair's value | file |
|---|---|---|---|---|---|
| 1nephi 9:1 | things (0:35) | conj > things#4 (NOUN) | conj > tent#21 (NOUN) | conj > Lemuel#27 (NOUN) | 1nephi-2026-12-05-confirmed.json |
| 1nephi 13:35 | seed (0:53) | conj > seed#40 (NOUN) | conj > destroyed#43 (NOUN) | conj > unbelief#48 (NOUN) | 1nephi-2026-12-05-confirmed.json |
| 1nephi 13:36 | rock (0:16) | conj > gospel#8 (NOUN) | conj > Lamb#12 (NOUN) | conj > Lamb#12 (NOUN) | 1nephi-2026-12-05-confirmed.json |
| 1nephi 13:36 | salvation (0:19) | conj > gospel#8 (NOUN) | conj > rock#16 (NOUN) | conj > Lamb#12 (NOUN) | 1nephi-2026-12-05-confirmed.json |
| 2nephi 29:2 | father (0:23) | conj > thee#15 (NOUN) | conj > promises#9 (NOUN) | conj > Nephi#17 (NOUN) | 2nephi-2026-12-05-confirmed.json |
| words-of-mormon 1:18 | prophets (0:32) | conj > king#9 (NOUN) | conj > might#17 (NOUN) | conj > soul#27 (NOUN) | g1-jacob-mosiah-2026-12-05-confirmed.json |
| alma 21:11 | Ammah (0:45) | conj > Muloki#36 (PROPN) | conj > word#39 (PROPN) | conj > word#39 (PROPN) | g2-alma-1-30-2026-12-05-confirmed.json |
| 3nephi 9:10 | inhabitants (0:38) | conj > city#5 (NOUN) | conj > wickedness#44 (NOUN) | conj > fire#34 (NOUN) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 16:7 | unbelief (0:18) | conj > belief#6 (NOUN) | obl > come#34 (NOUN) | conj > Father#12 (NOUN) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 21:29 | rearward (0:40) | conj > go#27 (NOUN) | conj > Father#33 (NOUN) | conj > Father#33 (NOUN) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 25:1 | stubble (0:29) | conj > cometh#6 (NOUN) | conj > cometh#6 (ADJ) | conj > oven#12 (NOUN) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| 3nephi 28:9 | sorrow (0:18) | conj > pain#8 (NOUN) | parataxis > have#7 (VERB) | conj > flesh#15 (NOUN) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |
| ether 6:4 | food (0:27) | conj > manner#12 (NOUN) | conj > water#23 (NOUN) | conj > water#23 (NOUN) | g5-mormon-ether-moroni-2026-12-05-confirmed.json |

### BOFM-R-CMP (6)

| verse | word (sent:id) | audit's value | audit's old | repair's value | file |
|---|---|---|---|---|---|
| 1nephi 4:33 | man (0:24) | conj > fear#16 (NOUN) | ccomp > fear#16 (NOUN) | ccomp > fear#16 (NOUN) | 1nephi-2026-12-05-confirmed.json |
| mosiah 7:8 | answer (0:46) | ccomp > permitted#37 (VERB) | ccomp > commanded#41 (VERB) | ccomp > commanded#41 (VERB) | g1-jacob-mosiah-2026-12-05-confirmed.json |
| alma 24:15 | stained (1:75) | acl > testimony#45 (VERB) | ccomp > judged#69 (VERB) | ccomp > judged#69 (VERB) | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 36:30 | prosper (0:34) | ccomp > know#16 (VERB) | ccomp > know#20 (VERB) | ccomp > know#20 (VERB) | g3-alma-31-63-2026-12-05-confirmed.json |
| mormon 3:21 | Christ (0:55) | acl > witness#36 (PROPN) | ccomp > heard#43 (PROPN) | ccomp > heard#43 (PROPN) | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| moroni 7:15 | know (0:18) | advcl > given#9 (VERB) | ccomp > judge#13 (VERB) | ccomp > judge#13 (VERB) | g5-mormon-ether-moroni-2026-12-05-confirmed.json |

### BOFM-R-CROSS (1)

| verse | word (sent:id) | audit's value | audit's old | repair's value | file |
|---|---|---|---|---|---|
| 3nephi 24:10 | open (0:35) | ccomp > prove#20 (VERB) | advcl > saith#25 (VERB) | ccomp > saith#25 (VERB) | g4-helaman-3nephi-4nephi-2026-12-05-confirmed.json |

## Refused: 36

| reason | count |
|---|---|
| live re-parse (Skousen restoration) | 25 |
| conflict (made on another base) | 11 |

| verse | word (sent:id) | audit's value | audit's old | parse now | reason | file |
|---|---|---|---|---|---|---|
| 1nephi 14:6 | so (0:10) | advcl > Gentiles#7 (ADV) | advmod > harden#14 (ADV) | advmod > harden#14 (ADV) | conflict: parse (3, 'advcl'), entry's old {'head': 14, 'deprel': 'advmod', 'upos': 'ADV'} | 1nephi-2026-12-05-confirmed.json |
| 2nephi 20:23 | For (0:1) | mark > make#8 (SCONJ) | case > Lord#3 (ADP) | case > Lord#3 (ADP) | conflict: parse (4, 'case'), entry's old {'head': 3, 'deprel': 'case', 'upos': 'ADP'} | 2nephi-2026-12-05-confirmed.json |
| 2nephi 27:13 | for (0:35) | mark > said#40 (SCONJ) | case > Lord#37 (ADP) | case > Lord#37 (ADP) | conflict: parse (38, 'case'), entry's old {'head': 37, 'deprel': 'case', 'upos': 'ADP'} | 2nephi-2026-12-05-confirmed.json |
| 2nephi 31:3 | For (0:23) | mark > giveth#27 (SCONJ) | case > Lord#25 (ADP) | case > Lord#25 (ADP) | conflict: parse (26, 'case'), entry's old {'head': 25, 'deprel': 'case', 'upos': 'ADP'} | 2nephi-2026-12-05-confirmed.json |
| 2nephi 7:7 | For (0:1) | mark > help#6 (SCONJ) | case > Lord#3 (ADP) | case > Lord#3 (ADP) | conflict: parse (4, 'case'), entry's old {'head': 3, 'deprel': 'case', 'upos': 'ADP'} | 2nephi-2026-12-05-confirmed.json |
| 2nephi 7:9 | For (0:1) | mark > help#6 (SCONJ) | case > Lord#3 (ADP) | case > Lord#3 (ADP) | conflict: parse (4, 'case'), entry's old {'head': 3, 'deprel': 'case', 'upos': 'ADP'} | 2nephi-2026-12-05-confirmed.json |
| 2nephi 9:16 | for (0:9) | mark > spoken#14 (SCONJ) | case > Lord#11 (ADP) | case > Lord#11 (ADP) | conflict: parse (12, 'case'), entry's old {'head': 11, 'deprel': 'case', 'upos': 'ADP'} | 2nephi-2026-12-05-confirmed.json |
| alma 54:22 | so (0:4) | advcl > send#19 (ADV) | advmod > behold#15 (ADV) | advmod > behold#15 (ADV) | conflict: parse (15, 'advcl'), entry's old {'head': 15, 'deprel': 'advmod', 'upos': 'ADV'} | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 5:32 | for (0:16) | mark > spoken#21 (SCONJ) | case > Lord#18 (ADP) | case > Lord#18 (ADP) | conflict: parse (19, 'case'), entry's old {'head': 18, 'deprel': 'case', 'upos': 'ADP'} | g2-alma-1-30-2026-12-05-confirmed.json |
| alma 5:46 | for (2:13) | mark > made#18 (SCONJ) | case > Lord#15 (ADP) | case > Lord#15 (ADP) | conflict: parse (16, 'case'), entry's old {'head': 15, 'deprel': 'case', 'upos': 'ADP'} | g2-alma-1-30-2026-12-05-confirmed.json |
| jacob 5:8 | so (0:38) | advcl > preserve#51 (ADV) | advmod > perish#47 (ADV) | advmod > perish#47 (ADV) | conflict: parse (33, 'advcl'), entry's old {'head': 47, 'deprel': 'advmod', 'upos': 'ADV'} | g1-jacob-mosiah-2026-12-05-confirmed.json |
| alma 37:41 | progress (1:24) | conj > slothful#3 (VERB) | conj > ceased#18 (VERB) | conj > ceased#18 (VERB) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | not (0:16) | advmod > suffer#15 (PART) | advmod > lead#20 (PART) | advmod > lead#20 (PART) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | devil (0:19) | nsubj > lead#20 (NOUN) | nsubj > lead#20 (PROPN) | nsubj > lead#20 (PROPN) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | Behold (1:1) | discourse > brought#11 (INTJ) | discourse > iniquity#9 (INTJ) | discourse > iniquity#9 (INTJ) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | son (1:5) | vocative > brought#11 (NOUN) | dislocated > believe#25 (NOUN) | dislocated > believe#25 (NOUN) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | iniquity (1:9) | obj > brought#11 (NOUN) | root > ROOT#0 (NOUN) | root > ROOT#0 (NOUN) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | brought (1:11) | root > ROOT#0 (VERB) | acl:relcl > iniquity#9 (VERB) | acl:relcl > iniquity#9 (VERB) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | for (1:16) | mark > believe#25 (SCONJ) | mark > believe#25 (ADP) | mark > believe#25 (ADP) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| alma 39:11 | believe (1:25) | advcl > brought#11 (VERB) | parataxis > brought#11 (VERB) | parataxis > brought#11 (VERB) | verse re-parsed live (Skousen restoration) - stays in an overlay | g3-alma-31-63-2026-12-05-confirmed.json |
| ether 1:43 | there (0:2) | advmod > bless#5 (ADV) | expl > bless#5 (PRON) | expl > bless#5 (PRON) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | and (0:28) | cc > they#29 (CCONJ) | cc > go#32 (CCONJ) | cc > go#32 (CCONJ) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | they (0:29) | conj > seed#18 (PRON) | nsubj > go#32 (PRON) | nsubj > go#32 (PRON) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | go (0:32) | acl:relcl > they#29 (VERB) | acl:relcl > seed#23 (VERB) | acl:relcl > seed#23 (VERB) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | nation (0:38) | obj > raise#12 (NOUN) | appos > thee#34 (NOUN) | appos > thee#34 (NOUN) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | And (1:1) | cc > be#4 (CCONJ) | cc > none#5 (CCONJ) | cc > none#5 (CCONJ) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | there (1:2) | expl > be#4 (PRON) | expl > none#5 (PRON) | expl > none#5 (PRON) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | shall (1:3) | aux > be#4 (AUX) | aux > none#5 (AUX) | aux > none#5 (AUX) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | be (1:4) | root > ROOT#0 (VERB) | cop > none#5 (AUX) | cop > none#5 (AUX) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | none (1:5) | nsubj > be#4 (PRON) | root > ROOT#0 (PRON) | root > ROOT#0 (PRON) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | face (1:24) | obl > be#4 (NOUN) | obl > none#5 (NOUN) | obl > raise#13 (NOUN) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | this (2:2) | obj > do#5 (PRON) | nsubj > do#5 (PRON) | nsubj > do#5 (PRON) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| ether 1:43 | which (2:13) | obl > cried#16 (PRON) | obj > cried#16 (PRON) | obj > cried#16 (PRON) | verse re-parsed live (Skousen restoration) - stays in an overlay | g5-mormon-ether-moroni-2026-12-05-confirmed.json |
| mosiah 26:36 | them (0:2) | dislocated > numbered#19 (PRON) | nsubj:pass > numbered#19 (PRON) | nsubj:pass > numbered#19 (PRON) | verse re-parsed live (Skousen restoration) - stays in an overlay | g1-jacob-mosiah-2026-12-05-confirmed.json |
| mosiah 26:36 | repent (0:10) | conj > confess#6 (VERB) | conj > sins#8 (NOUN) | conj > sins#8 (NOUN) | verse re-parsed live (Skousen restoration) - stays in an overlay | g1-jacob-mosiah-2026-12-05-confirmed.json |
| mosiah 26:36 | iniquity (0:13) | obl > repent#10 (NOUN) | nmod > repent#10 (NOUN) | nmod > repent#10 (NOUN) | verse re-parsed live (Skousen restoration) - stays in an overlay | g1-jacob-mosiah-2026-12-05-confirmed.json |

## Outcome (atu-method's rulings, 2026-12-05) and the fold as made

- **Undone 44: the audit wins.** `bofm_generate._apply_audited` re-applies every audited token after the load-time repairs (`data/parses/audited-tokens.json`, written by `audited_tokens.py` from the audit files only; calibrated there: 1 Ne 13:36 and Alma 5:29 keep the audit's value, a token with no audited entry is still repaired). `seam_sim.apply_a61` steps aside on an audited token too (`audited_vs_a61.py`: one such token, Ether 1:43 'face', now 0).
- **BOFM-R-REL fixed as a class**, narrower than first proposed: the corpus has 98 firings (pre-fold); 28 are "X of him / them that" on a plain noun, where the pronoun IS the head ("the glory of him that created") and the repair is right, so a noun + *of* exclusion would have broken them. The guard skips only the partitive shape: the head's own *among / in* phrase, or an *of*-phrase on a quantifier head (numeral, determiner, pronoun, adjective, or a noun counted by a numeral). 16 firings were that shape, 14 of them reversed by the audit; firings 98 → 82 (`repair_firings.py`, calibrated: Alma 5:29 no longer fires, Mosiah 4:12 still does). The audit's other reversals (a verb's *unto you* / *with him* between head and relative, and Alma 10:14's object pronoun) are covered by the audit-wins rule, not by a structural guard: two of the eight "cross" firings are right ("say of him that framed it", "unto you that belong").
- **Every repair's firings** on the pre-fold parse: BOFM-R-REL 98 (82 after the guard), BOFM-R-WLD 29, BOFM-R-NEEDS 24, BOFM-R-CROSS 21, BOFM-R-CROSS-N 20, BOFM-R-CMP 15, BOFM-R-VOC 4, BOFM-R-INV 3, BOFM-R-CC 2, BOFM-R-THERE 1. The audit reversed CROSS-N on 13 of 20 tokens, CMP on 6 of 15 and CROSS on 1 of 21. On the folded parse: BOFM-R-WLD 75, REL 56, NEEDS 22, CROSS-N 20, CMP 12, CROSS 9 (none of them now moves an audited token).
- **Refused 25 (live re-parsed): a load-time overlay.** The same audited list reaches them in the loader; their lines are on the hold list.
- **Refused 11 (conflicts): the audit wins.** `parse_repairs_det.py` now takes no entry for an audited token, reads the audited view (so *if it so be* finds its conditioned clause on the corrected tree), and Lord God never carries a case marker that sits on a subject. Must-nots in its calibration: a planted "For the Lord God will help me" carries no 'For' entry, and 1 Ne 14:6, Jacob 5:8 and Alma 54:22 get no 'so' entry. Regenerated: 180 entries (93 Lord God, 87 if-it-so-be), down from 326, since the audit sets the rest.
- **The fold:** 21,660 entries (21,480 audit, 180 det), 21,635 folded into v0-cache, 25 live re-parsed (served by the loader), 0 undone, 0 conflicts. 1,615 verses are held at their published lines; the publish is byte-identical to v5.
