# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\inc1_cand`. Parse for both sides: `C:\Users\bibleman\repos\readers-bofm\data\parses\llm-direct`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_line_final_tokens.py | v2dir | 4 | 4 | 4 | 4 | 0 | 0 |
| validate_line_final_ud.py | env | 3 | 3 | 3 | 3 | 0 | 0 |
| validate_rule_12_compound_verb.py | v2dir |  |  | 17 | 17 | 0 | 0 |
| validate_rule_20_ud.py | env | 80 | 75 | 80 | 75 | 0 | 5 |
| validate_canon_retirement_residue.py | docs | 0 |  | 0 | 0 | 0 | 0 |
| validate_compound_coord.py | v2dir | 56 | 55 | 56 | 55 | 0 | 1 |
| validate_compound_coord_ud.py | env | 9 | 9 | 45 | 45 | 0 | 0 |
| validate_doc_pointers.py | docs | 13 |  | 0 | 0 | 0 | 0 |
| validate_ep_01_according_to_ud.py | env | 54 | 52 | 54 | 52 | 0 | 2 |
| validate_frame_predication_merges.py | v2dir | 177 | 179 | 177 | 179 | 2 | 0 |
| validate_frame_predication_merges_ud.py | env | 12 | 12 | 47 | 46 | 0 | 1 |
| validate_participial_phrases.py | corpusdir |  |  | 333 | 317 | 4 | 20 |
| validate_polysyndetic_verb_chain_ud.py | env | 130 | 130 | 191 | 191 | 0 | 0 |
| validate_rule_01_ud.py | env | 0 | 0 | 3 | 3 | 0 | 0 |
| validate_rule_05_ud.py | env | 185 | 186 | 185 | 186 | 1 | 0 |
| validate_rule_06_ud.py | env | 66 | 66 | 66 | 66 | 0 | 0 |
| validate_rule_07_inf_merge_ud.py | env | 50 | 50 | 32 | 32 | 0 | 0 |
| validate_rule_07_ud.py | env | 405 | 406 | 405 | 406 | 1 | 0 |
| validate_rule_10_ud.py | env | 49 | 41 | 49 | 41 | 0 | 8 |
| validate_rule_10_verb_do_split.py | v2dir | 5 | 5 | 5 | 5 | 0 | 0 |
| validate_rule_15_vocative.py | corpusdir | 143 | 144 | 143 | 144 | 1 | 0 |
| validate_rule_16_aictp_dangling_that.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_16_ud.py | env | 1 | 1 | 2 | 2 | 0 | 0 |
| validate_rule_17_complement_integrity.py | v2dir | 12 | 12 | 12 | 12 | 0 | 0 |
| validate_rule_17_ud.py | env | 55 | 55 | 55 | 55 | 0 | 0 |
| validate_rule_18_fixed_idioms.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_18_ud.py | env | 1 | 1 | 1 | 1 | 0 | 0 |
| validate_rule_18a_patriarch_triad.py | v2dir | 4 | 4 | 4 | 4 | 0 | 0 |
| validate_rule_19_ud.py | env | 75 | 74 | 3001 | 3000 | 0 | 1 |
| validate_rule_21_ud.py | env | 11 | 12 | 11 | 12 | 1 | 0 |
| validate_rule_23_date_colophon.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_23_ud.py | env | 7 | 7 | 7 | 7 | 4 | 4 |
| validate_rule_26_ud.py | env | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_27_insomuch_that.py | v2dir | 46 | 45 | 130 | 130 | 1 | 1 |
| validate_rule_27_ud.py | env | 39 | 38 | 119 | 119 | 0 | 0 |
| validate_rule_28_speech_act_after_frame.py | v2dir | 1 | 1 | 11 | 11 | 7 | 7 |
| validate_rule_28_ud.py | env | 10 | 10 | 87 | 87 | 0 | 0 |
| validate_rule_29_ud.py | env | 184 | 182 | 131 | 131 | 0 | 0 |
| validate_severed_complement.py | v2dir | 82 | 84 | 82 | 84 | 2 | 0 |
| validate_severed_complement_ud.py | env | 2 | 2 | 71 | 71 | 0 | 0 |
| validate_text_integrity.py | docs | 0 |  | 0 | 0 | 0 | 0 |

### validate_frame_predication_merges.py — 2 new

- [DEVIATION] 1nephi 17:7
- [DEVIATION] alma 59:1

### validate_participial_phrases.py — 4 new

- {"book": "alma", "class": "REVIEW-length", "first_word": "having", "merged_length": 162, "reason": "merged-line 162 chars > 130", "verse": "2:28"}
- {"book": "ether", "class": "APPLY", "first_word": "being", "merged_length": 75, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "9:24"}
- {"book": "mosiah", "class": "KEEP-antecedent", "first_word": "knowing", "merged_length": 94, "reason": "prev contains relative pattern: '...of all mankind becoming carnal, sensual, devilish,'", "verse": "16:3"}
- {"book": "mosiah", "class": "REVIEW-length", "first_word": "believing", "merged_length": 170, "reason": "merged-line 170 chars > 130", "verse": "4:21"}

### validate_rule_05_ud.py — 1 new

- [alma] sent=1892 'overpower' (VERB, sz=21) OR 'slay' (VERB, sz=7) -> alma 49:7

### validate_rule_07_ud.py — 1 new

- [3nephi] sent=632 matrix='pray' (lemma=pray) + that may purified

### validate_rule_15_vocative.py — 1 new

- [DEVIATION] jacob 2:2

### validate_rule_21_ud.py — 1 new

- [alma] sent=97 nsubj='?' + part='afflicted' (deprel=advcl)

### validate_rule_23_ud.py — 4 new

- [R] [mormon] sent=13 (gap=928) surface: 'in the forty and sixth year of the reign of the judges'
- [R] [mormon] sent=32 (gap=100) surface: 'in the three hundred and fifty and eighth year'
- [R] [mormon] sent=45 (gap=175) surface: 'in the three hundred and sixty and third year'
- [R] [mormon] sent=49 (gap=248) surface: 'in the three hundred and sixty and fifth year'

### validate_rule_27_insomuch_that.py — 1 new

- [INFO] 4nephi 1:23

### validate_rule_28_speech_act_after_frame.py — 7 new

- [3nephi 17:14/2528]
- [3nephi 23:8/3552]
- [alma 20:26/3932]
- [alma 22:15/4202]
- [ether 3:13/446]
- [mosiah 18:11/2572]
- [mosiah 7:14/977]

### validate_severed_complement.py — 2 new

- [DEVIATION] 1nephi 17:7
- [DEVIATION] 1nephi 7:1
