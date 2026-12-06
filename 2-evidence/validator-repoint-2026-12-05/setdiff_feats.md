# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\repos\readers-bofm\.claude\worktrees\validator-repoint\data\text-files\v5-published`. Parse, deployed side: `data/parses/llm-direct`; candidate side: `C:/Users/bibleman/AppData/Local/Temp/claude/d0c659a753c6255a/f9a8d221-1959-4218-973b-c31c8bd12c62/scratchpad/repoint/llm-direct-nofeats`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_line_final_tokens.py | v2dir | 3 | 3 | 3 | 3 | 0 | 0 |
| validate_line_final_ud.py | env | 1 | 1 | 1 | 1 | 0 | 0 |
| validate_rule_12_compound_verb.py | v2dir |  |  | 18 | 18 | 0 | 0 |
| validate_rule_20_ud.py | env | 59 | 59 | 59 | 59 | 0 | 0 |
| validate_canon_retirement_residue.py | docs | 0 |  | 0 | 0 | 0 | 0 |
| validate_compound_coord.py | v2dir | 52 | 52 | 52 | 52 | 0 | 0 |
| validate_compound_coord_ud.py | env | 7 | 9 | 42 | 56 | 14 | 0 |
| validate_doc_pointers.py | docs | 67 |  | 0 | 0 | 0 | 0 |
| validate_ep_01_according_to_ud.py | env | 52 | 52 | 52 | 52 | 0 | 0 |
| validate_frame_predication_merges.py | v2dir | 176 | 176 | 176 | 176 | 0 | 0 |
| validate_frame_predication_merges_ud.py | env | 12 | 12 | 47 | 47 | 0 | 0 |
| validate_participial_phrases.py | corpusdir |  |  | 328 | 328 | 0 | 0 |
| validate_polysyndetic_verb_chain_ud.py | env | 131 | 131 | 192 | 192 | 0 | 0 |
| validate_rule_01_ud.py | env | 0 | 0 | 3 | 3 | 0 | 0 |
| validate_rule_05_ud.py | env | 187 | 187 | 187 | 187 | 0 | 0 |
| validate_rule_06_ud.py | env | 38 | 38 | 38 | 38 | 0 | 0 |
| validate_rule_07_inf_merge_ud.py | env | 64 | 64 | 46 | 46 | 0 | 0 |
| validate_rule_07_ud.py | env | 131 | 131 | 131 | 131 | 0 | 0 |
| validate_rule_10_ud.py | env | 36 | 36 | 36 | 36 | 0 | 0 |
| validate_rule_10_verb_do_split.py | v2dir | 3 | 3 | 3 | 3 | 0 | 0 |
| validate_rule_15_vocative.py | corpusdir | 14 | 14 | 14 | 14 | 0 | 0 |
| validate_rule_16_aictp_dangling_that.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_16_ud.py | env | 1 | 1 | 2 | 2 | 0 | 0 |
| validate_rule_17_complement_integrity.py | v2dir | 12 | 12 | 12 | 12 | 0 | 0 |
| validate_rule_17_ud.py | env | 56 | 56 | 56 | 56 | 0 | 0 |
| validate_rule_18_fixed_idioms.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_18_ud.py | env | 1 | 1 | 1 | 1 | 0 | 0 |
| validate_rule_18a_patriarch_triad.py | v2dir | 4 | 4 | 4 | 4 | 0 | 0 |
| validate_rule_19_ud.py | env | 74 | 74 | 3000 | 3000 | 0 | 0 |
| validate_rule_21_ud.py | env | 11 | 9 | 11 | 9 | 1 | 3 |
| validate_rule_23_date_colophon.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_23_ud.py | env | 7 | 7 | 7 | 7 | 0 | 0 |
| validate_rule_26_ud.py | env | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_27_insomuch_that.py | v2dir | 81 | 81 | 178 | 178 | 0 | 0 |
| validate_rule_27_ud.py | env | 54 | 54 | 119 | 119 | 0 | 0 |
| validate_rule_28_speech_act_after_frame.py | v2dir | 0 | 0 | 10 | 10 | 0 | 0 |
| validate_rule_28_ud.py | env | 9 | 9 | 90 | 90 | 0 | 0 |
| validate_rule_29_ud.py | env | 183 | 189 | 132 | 132 | 0 | 0 |
| validate_severed_complement.py | v2dir | 83 | 83 | 83 | 83 | 0 | 0 |
| validate_severed_complement_ud.py | env | 3 | 3 | 72 | 72 | 0 | 0 |
| validate_text_integrity.py | docs | 0 |  | 0 | 0 | 0 | 0 |

**Scanned** (the validator's own `Books/Files scanned` line; `[skip]` = books it skipped):

| validator | scanned deployed | scanned candidate | skips deployed | skips candidate |
|---|---:|---:|---:|---:|
| validate_line_final_tokens.py | 15 | 15 | 0 | 0 |
| validate_line_final_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_12_compound_verb.py | 15 | 15 | 0 | 0 |
| validate_rule_20_ud.py | 15 | 15 | 0 | 0 |
| validate_compound_coord.py | 15 | 15 | 0 | 0 |
| validate_compound_coord_ud.py | 15 | 15 | 0 | 0 |
| validate_ep_01_according_to_ud.py | 15 | 15 | 0 | 0 |
| validate_frame_predication_merges.py | 15 | 15 | 0 | 0 |
| validate_frame_predication_merges_ud.py | 15 | 15 | 0 | 0 |
| validate_participial_phrases.py |  |  | 0 | 0 |
| validate_polysyndetic_verb_chain_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_01_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_05_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_06_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_07_inf_merge_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_07_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_10_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_10_verb_do_split.py | 15 | 15 | 0 | 0 |
| validate_rule_15_vocative.py | 15 | 15 | 0 | 0 |
| validate_rule_16_aictp_dangling_that.py | 15 | 15 | 0 | 0 |
| validate_rule_16_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_17_complement_integrity.py | 15 | 15 | 0 | 0 |
| validate_rule_17_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_18_fixed_idioms.py | 15 | 15 | 0 | 0 |
| validate_rule_18_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_18a_patriarch_triad.py | 15 | 15 | 0 | 0 |
| validate_rule_19_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_21_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_23_date_colophon.py | 15 | 15 | 0 | 0 |
| validate_rule_23_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_26_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_27_insomuch_that.py |  |  | 0 | 0 |
| validate_rule_27_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_28_speech_act_after_frame.py | 15 | 15 | 0 | 0 |
| validate_rule_28_ud.py | 15 | 15 | 0 | 0 |
| validate_rule_29_ud.py | 15 | 15 | 0 | 0 |
| validate_severed_complement.py | 15 | 15 | 0 | 0 |
| validate_severed_complement_ud.py | 15 | 15 | 0 | 0 |

### validate_compound_coord_ud.py — 14 new

- [1nephi] sent=126 head='garments' conj='sword' gov='beheld'(behold) -> 1nephi 4:21
- [1nephi] sent=277 head='things' conj='things' (over-length-cap (191>85))
- [1nephi] sent=757 head='them' conj='those' (over-length-cap (167>85))
- [1nephi] sent=758 head='us' conj='brethren' (over-length-cap (96>85))
- [2nephi] sent=5 head='land' conj='those' (over-length-cap (161>85))
- [alma] sent=105 head='loss' conj='loss' (over-length-cap (132>85); non-adjacent-spread (gap=2))
- [alma] sent=1456 head='thousands' conj='thousands' (over-length-cap (213>85))
- [alma] sent=2391 head='them' conj='those' gov='deliver'(deliver) -> alma 61:21
- [ether] sent=165 head='waves' conj='tempests' (over-length-cap (221>85))
- [helaman] sent=138 head='things' conj='things' (over-length-cap (97>85))
- [helaman] sent=293 head='words' conj='words' (over-length-cap (167>85))
- [mosiah] sent=300 head='land' conj='land' (over-length-cap (100>85))
- [mosiah] sent=682 head='records' conj='records' (over-length-cap (101>85))
- [mosiah] sent=851 head='son' conj='those' (over-length-cap (157>85))

### validate_rule_21_ud.py — 1 new

- [1nephi] sent=518 nsubj='?' + part='afflicted' (deprel=advcl)

### validate_rule_21_ud.py — 3 cleared

- [alma] sent=2461 nsubj='he' + part='being' (deprel=parataxis)
- [alma] sent=36 nsubj='man' + part='suffering' (deprel=advcl)
- [ether] sent=319 nsubj='he' + part='being' (deprel=parataxis)
