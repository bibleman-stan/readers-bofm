# Ship of the w37 edition: per-violation set-diff (a7), 2026-12-03

Stan: *"ship the preview version; it's an improvement"* (plus a72 (b), ruled the same hour). a7 requires
the per-violation set-diff before any re-baseline. This is it: every validator run on the deployed text
(the edition before this ship) and on the candidate, each violation kept, new and cleared listed
(`5-machinery/scripts/violation_diff.py`). Candidate = the simulation with a72 lifted; the two grammar
bars added during the ship (2 Ne 2:6 "in / and through", Alma 8:1 "had / before done") only close breaks
and are not in this run.

**Reading it.** Most validators encode the pre-w37 canon, which the new rules deliberately depart from
(e.g. R29 flags every line opening "to + verb", including Stan's approved Mosiah 18:25 "/ to teach the
people"; the participial and frame-predication validators flag the w60 participle releases). Those rises
are the intended change. The validators that flag ungrammatical lines whatever the method were read one by
one: of the line-final cases, 2 Ne 2:6 and Alma 8:1 were real and are fixed; "he did / according as the
Lord had commanded him" (Jacob 5:10, Omni 1:13) is main-verb "did", not an auxiliary; 1 Ne 8:27 "had come at
/ and were partaking of the fruit" stays, listed for a later class fix.

# Per-violation comparison — deployed text vs candidate

Candidate: `C:\Users\bibleman\AppData\Local\Temp\claude\d0c659a753c6255a\f9a8d221-1959-4218-973b-c31c8bd12c62\scratchpad\ship2\oral`. Parse for both sides: `C:\Users\bibleman\repos\readers-bofm\data\parses\llm-direct`. Produced by `5-machinery/scripts/violation_diff.py` (decision a7). *count* = the validator's own total; *records* = individual violations captured; *new* / *cleared* = violations present only in the candidate / only in the deployed text (line numbers ignored).

| validator | how pointed | count deployed | count candidate | records dep | records cand | new | cleared |
|---|---|---:|---:|---:|---:|---:|---:|
| validate_line_final_tokens.py | v2dir | 1 | 4 | 1 | 4 | 3 | 0 |
| validate_line_final_ud.py | env | 1 | 5 | 1 | 5 | 4 | 0 |
| validate_rule_12_compound_verb.py | v2dir |  |  | 5 | 17 | 12 | 0 |
| validate_rule_20_ud.py | env | 14 | 81 | 14 | 81 | 71 | 4 |
| validate_canon_retirement_residue.py | docs | 0 |  | 0 | 0 | 0 | 0 |
| validate_compound_coord.py | v2dir | 2 | 56 | 2 | 56 | 54 | 0 |
| validate_compound_coord_ud.py | env | 0 | 9 | 4 | 45 | 42 | 1 |
| validate_doc_pointers.py | docs | 20 |  | 0 | 0 | 0 | 0 |
| validate_ep_01_according_to_ud.py | env | 9 | 54 | 9 | 54 | 45 | 0 |
| validate_frame_predication_merges.py | v2dir | 10 | 177 | 10 | 177 | 167 | 0 |
| validate_frame_predication_merges_ud.py | env | 0 | 12 | 16 | 47 | 31 | 0 |
| validate_participial_phrases.py | corpusdir |  |  | 43 | 334 | 311 | 20 |
| validate_polysyndetic_verb_chain_ud.py | env | 293 | 129 | 354 | 190 | 11 | 175 |
| validate_rule_01_ud.py | env | 0 | 0 | 3 | 3 | 3 | 3 |
| validate_rule_05_ud.py | env | 81 | 186 | 81 | 186 | 105 | 0 |
| validate_rule_06_ud.py | env | 109 | 66 | 109 | 66 | 0 | 43 |
| validate_rule_07_inf_merge_ud.py | env | 10 | 50 | 0 | 32 | 32 | 0 |
| validate_rule_07_ud.py | env | 547 | 405 | 547 | 405 | 0 | 142 |
| validate_rule_10_ud.py | env | 5 | 49 | 5 | 49 | 46 | 2 |
| validate_rule_10_verb_do_split.py | v2dir | 0 | 5 | 0 | 5 | 5 | 0 |
| validate_rule_15_vocative.py | corpusdir | 237 | 143 | 237 | 143 | 0 | 94 |
| validate_rule_16_aictp_dangling_that.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_16_ud.py | env | 0 | 1 | 0 | 2 | 2 | 0 |
| validate_rule_17_complement_integrity.py | v2dir | 4 | 12 | 4 | 12 | 9 | 1 |
| validate_rule_17_ud.py | env | 23 | 55 | 23 | 55 | 32 | 0 |
| validate_rule_18_fixed_idioms.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_18_ud.py | env | 1 | 1 | 1 | 1 | 1 | 1 |
| validate_rule_18a_patriarch_triad.py | v2dir | 0 | 4 | 0 | 4 | 4 | 0 |
| validate_rule_19_ud.py | env | 5 | 75 | 2930 | 3001 | 71 | 0 |
| validate_rule_21_ud.py | env | 19 | 11 | 19 | 11 | 4 | 12 |
| validate_rule_23_date_colophon.py | v2dir | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_23_ud.py | env | 7 | 7 | 7 | 7 | 7 | 7 |
| validate_rule_26_ud.py | env | 0 | 0 | 0 | 0 | 0 | 0 |
| validate_rule_27_insomuch_that.py | v2dir | 86 | 46 | 175 | 130 | 29 | 74 |
| validate_rule_27_ud.py | env | 58 | 39 | 119 | 119 | 20 | 20 |
| validate_rule_28_speech_act_after_frame.py | v2dir | 11 | 1 | 15 | 11 | 10 | 14 |
| validate_rule_28_ud.py | env | 41 | 10 | 80 | 87 | 7 | 0 |
| validate_rule_29_ud.py | env | 8 | 184 | 1 | 131 | 130 | 0 |
| validate_severed_complement.py | v2dir | 6 | 82 | 6 | 82 | 77 | 1 |
| validate_severed_complement_ud.py | env | 0 | 2 | 17 | 71 | 54 | 0 |

### validate_line_final_tokens.py — 3 new

- [MALFORMED] 1nephi 8:27 — line-final preposition: 'at'
- [MALFORMED] jacob 5:10 — auxiliary 'did' likely split from main verb 'according'
- [MALFORMED] omni 1:13 — auxiliary 'did' likely split from main verb 'according'

### validate_line_final_ud.py — 4 new

- [1nephi] : line-final AUX 'did' (head VERB
- [2nephi] : line-final ADP 'in' (head 'Messiah'
- [alma] : line-final AUX 'did' (head VERB
- [alma] : line-final AUX 'had' (head VERB

### validate_rule_12_compound_verb.py — 12 new

- [MALFORMED] 2nephi 1:23 — coordinated participle 'come' split from shared auxiliary
- [MALFORMED] 2nephi 9:51 — coordinated participle 'come' split from shared auxiliary
- [MALFORMED] 3nephi 13:25 — coordinated participle 'said' split from shared auxiliary
- [MALFORMED] 3nephi 18:26 — coordinated participle 'said' split from shared auxiliary
- [MALFORMED] 3nephi 22:6 — coordinated participle 'grieved' split from shared auxiliary
- [MALFORMED] 3nephi 8:23 — coordinated participle 'weeping' split from shared auxiliary
- [MALFORMED] alma 24:10 — coordinated participle 'taken' split from shared auxiliary
- [MALFORMED] alma 54:23 — coordinated participle 'brought' split from shared auxiliary
- [MALFORMED] alma 63:13 — coordinated participle 'handed' split from shared auxiliary
- [MALFORMED] ether 2:14 — coordinated participle 'chastened' split from shared auxiliary
- [MALFORMED] helaman 2:9 — coordinated participle 'heard' split from shared auxiliary
- [MALFORMED] helaman 3:16 — coordinated participle 'scattered' split from shared auxiliary

### validate_rule_20_ud.py — 71 new

- [1nephi] toks= 5 upos=[NOUN CCONJ ADP DET ADJ]
- [1nephi] toks= 6 upos=[NOUN ADP PROPN PRON NOUN PROPN]
- [1nephi] toks= 6 upos=[PROPN PROPN CCONJ PROPN CCONJ PROPN]
- [1nephi] toks= 8 upos=[PROPN ADP DET NUM NOUN ADP DET NOUN]
- [1nephi] toks=19 upos=[PRON ADP PRON NOUN ADP ADP PRON NOUN]
- [2nephi] toks= 4 upos=[PRON NOUN ADP PROPN]
- [2nephi] toks= 5 upos=[PRON CCONJ ADV PRON NOUN]
- [2nephi] toks= 5 upos=[PRON NOUN ADP DET NOUN]
- [2nephi] toks= 6 upos=[PRON SCONJ INTJ PRON ADJ NOUN]
- [2nephi] toks= 6 upos=[PROPN CCONJ ADV ADP PRON NOUN]
- [2nephi] toks= 9 upos=[PRON NOUN ADP DET ADJ NOUN ADP PRON]
- [3nephi] toks= 4 upos=[PRON ADP PRON NOUN]
- [alma] toks= 4 upos=[PROPN ADP DET NOUN]
- [alma] toks= 5 upos=[PRON NOUN ADP DET NOUN]
- [alma] toks= 5 upos=[PRON NOUN CCONJ PRON NOUN]
- [alma] toks= 5 upos=[PRON NOUN CCONJ PRON NOUN]
- [alma] toks= 5 upos=[PRON NOUN CCONJ PRON NOUN]
- [alma] toks= 5 upos=[PRON NOUN CCONJ PRON NOUN]
- [alma] toks= 5 upos=[PROPN ADP ADP PRON NOUN]
- [alma] toks= 5 upos=[PROPN ADP DET NOUN PROPN]
- [alma] toks= 5 upos=[PROPN CCONJ PROPN CCONJ PROPN]
- [alma] toks= 6 upos=[ADJ ADP NOUN CCONJ ADJ NOUN]
- [alma] toks= 6 upos=[PRON ADJ NOUN ADP NUM NUM]
- [alma] toks= 6 upos=[PROPN ADP DET NOUN ADP PROPN]
- [alma] toks= 6 upos=[PROPN CCONJ ADV DET NOUN ADV]
- [alma] toks= 7 upos=[ADJ ADP NOUN CCONJ NOUN CCONJ NOUN]
- [alma] toks= 7 upos=[NOUN CCONJ PRON NOUN ADP ADJ NOUN]
- [alma] toks= 7 upos=[PRON NOUN ADP DET NOUN ADP PROPN]
- [alma] toks= 7 upos=[PROPN ADP DET NOUN ADP PRON NOUN]
- [alma] toks= 9 upos=[NOUN ADP NOUN ADV ADP DET NOUN ADP]
- [alma] toks= 9 upos=[PRON ADP PRON ADP NOUN CCONJ ADP NOUN]
- [alma] toks=10 upos=[PRON NOUN DET PROPN ADP DET NOUN ADP]
- [alma] toks=10 upos=[PROPN ADP DET NOUN ADP DET NOUN ADP]
- [alma] toks=12 upos=[PROPN CCONJ DET NOUN PROPN ADP DET NOUN]
- [alma] toks=16 upos=[PROPN ADP DET NOUN ADP DET NOUN ADP]
- [alma] toks=21 upos=[PRON ADV ADJ NOUN PROPN ADV ADV ADP]
- [ether] toks= 4 upos=[NOUN ADP DET NOUN]
- [ether] toks= 5 upos=[NUM ADP DET NOUN ADV]
- [ether] toks= 6 upos=[NOUN CCONJ NOUN ADP DET NOUN]
- [ether] toks= 8 upos=[NOUN ADP ADP DET NOUN ADP DET NOUN]
- … 31 more (see the JSON)

### validate_compound_coord.py — 54 new

- [DEVIATION] 1nephi 10:11
- [DEVIATION] 1nephi 10:2
- [DEVIATION] 1nephi 13:35
- [DEVIATION] 1nephi 13:39
- [DEVIATION] 1nephi 14:1
- [DEVIATION] 1nephi 15:28
- [DEVIATION] 1nephi 19:1
- [DEVIATION] 1nephi 1:19
- [DEVIATION] 1nephi 22:3
- [DEVIATION] 1nephi 5:1
- [DEVIATION] 1nephi 5:11
- [DEVIATION] 1nephi 8:1
- [DEVIATION] 2nephi 33:14
- [DEVIATION] 2nephi 9:10
- [DEVIATION] 3nephi 16:4
- [DEVIATION] 3nephi 17:4
- [DEVIATION] 3nephi 3:11
- [DEVIATION] 3nephi 6:11
- [DEVIATION] alma 11:45
- [DEVIATION] alma 11:7
- [DEVIATION] alma 16:19
- [DEVIATION] alma 16:3
- [DEVIATION] alma 18:36
- [DEVIATION] alma 21:9
- [DEVIATION] alma 27:19
- [DEVIATION] alma 28:9
- [DEVIATION] alma 30:44
- [DEVIATION] alma 31:32
- [DEVIATION] alma 34:7
- [DEVIATION] alma 3:12
- [DEVIATION] alma 42:26
- [DEVIATION] alma 4:2
- [DEVIATION] alma 56:28
- [DEVIATION] alma 58:5
- [DEVIATION] alma 5:49
- [DEVIATION] enos 1:14
- [DEVIATION] enos 1:21
- [DEVIATION] ether 11:7
- [DEVIATION] ether 8:24
- [DEVIATION] helaman 11:27
- … 14 more (see the JSON)

### validate_compound_coord_ud.py — 42 new

- [1nephi] sent=21 head='coming' conj='redemption' gov='manifested'(manifest) -> 1nephi 1:19
- [1nephi] sent=270 head='gospel' conj='dwindling' (over-length-cap (206>85))
- [1nephi] sent=404 head='seed' conj='seed' (over-length-cap (98>85))
- [1nephi] sent=407 head='remnant' conj='book' (over-length-cap (164>85))
- [1nephi] sent=413 head='word' conj='power' (over-length-cap (177>85))
- [1nephi] sent=56 head='record' conj='genealogy' gov='hath'(have) -> 1nephi 3:3
- [1nephi] sent=652 head='record' conj='journeyings' (over-length-cap (116>85))
- [2nephi] sent=1033 head='words' conj='words' gov='respect'(respect) -> 2nephi 33:14
- [2nephi] sent=953 head='knowledge' conj='the' (over-length-cap (148>85))
- [3nephi] sent=37 head='year' conj='year' (non-adjacent-spread (gap=3))
- [3nephi] sent=37 head='year' conj='year' (over-length-cap (86>85); non-adjacent-spread (gap=2))
- [3nephi] sent=37 head='year' conj='year' (over-length-cap (87>85))
- [3nephi] sent=723 head='people' conj='many' (over-length-cap (109>85))
- [4nephi] sent=48 head='years' conj='years' (over-length-cap (89>85))
- [alma] sent=105 head='loss' conj='loss' (over-length-cap (103>85))
- [alma] sent=1639 head='salvation' conj='destruction' (non-adjacent-spread (gap=2))
- [alma] sent=1668 head='breastplates' conj='shields' (over-length-cap (128>85); non-adjacent-spread (gap=2))
- [alma] sent=1717 head='faith' conj='maintenance' (over-length-cap (154>85); non-adjacent-spread (gap=4))
- [alma] sent=2051 head='dead' conj='the' (over-length-cap (111>85))
- [alma] sent=2228 head='supply' conj='army' (over-length-cap (105>85))
- [alma] sent=2259 head='strength' conj='provisions' (over-length-cap (95>85))
- [alma] sent=449 head='death' conj='resurrection' (over-length-cap (133>85))
- [alma] sent=543 head='him' conj='those' (over-length-cap (120>85))
- [alma] sent=603 head='people' conj='some' (over-length-cap (106>85))
- [alma] sent=621 head='Alma' conj='more' (over-length-cap (91>85))
- [alma] sent=626 head='coming' conj='resurrection' (over-length-cap (113>85))
- [alma] sent=733 head='creation' conj='creation' gov='began'(begin) -> alma 18:36
- [alma] sent=849 head='coming' conj='resurrection' (over-length-cap (131>85))
- [enos] sent=16 head='records' conj='traditions' gov='destroy'(destroy) -> enos 1:14
- [ether] sent=156 head='power' conj='word' (over-length-cap (118>85))
- [ether] sent=365 head='wars' conj='famines' (over-length-cap (88>85))
- [ether] sent=42 head='flocks' conj='seed' (over-length-cap (86>85); non-adjacent-spread (gap=2))
- [helaman] sent=118 head='prophecies' conj='words' gov='remember'(remember) -> helaman 4:21
- [helaman] sent=18 head='strength' conj='wisdom' gov='stand'(stand) -> helaman 1:16
- [helaman] sent=74 head='year' conj='year' gov='was'(be) -> helaman 3:19
- [jacob] sent=83 head='children' conj='brethren' (over-length-cap (102>85))
- [mosiah] sent=232 head='things' conj='things' gov='know'(know) -> mosiah 8:17
- [mosiah] sent=291 head='tax' conj='part' (over-length-cap (100>85); non-adjacent-spread (gap=5))
- [mosiah] sent=757 head='people' conj='people' (over-length-cap (94>85))
- [mosiah] sent=882 head='records' conj='plates' (over-length-cap (103>85))
- … 2 more (see the JSON)

### validate_ep_01_according_to_ud.py — 45 new

- [1nephi] sent=361 matrix='contend' (lemma=contend) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [1nephi] sent=398 matrix='were' (lemma=be) / NP='plainness' (lemma=plainness) [MANNER-indicator: merge-likely-correct]
- [1nephi] sent=420 matrix='brought' (lemma=bring) / NP='captivity' (lemma=captivity) [ambiguous: discourse-context-needed]
- [1nephi] sent=440 matrix='come' (lemma=come) / NP='truth' (lemma=truth) [ambiguous: discourse-context-needed]
- [1nephi] sent=441 matrix='John' (lemma=John) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] sent=209 matrix='keep' (lemma=keep) / NP='law' (lemma=law) [ambiguous: discourse-context-needed]
- [2nephi] sent=222 matrix='been' (lemma=be) / NP='commandments' (lemma=commandment) [SOURCE-indicator: split-likely-correct]
- [2nephi] sent=258 matrix='scourge' (lemma=scourge) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] sent=265 matrix='set' (lemma=set) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] sent=74 matrix='suppose' (lemma=suppose) / NP='things' (lemma=thing) [ambiguous: discourse-context-needed]
- [2nephi] sent=781 matrix='be' (lemma=be) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] sent=781 matrix='cometh' (lemma=come) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] sent=91 matrix='choose' (lemma=choose) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [2nephi] sent=92 matrix='chosen' (lemma=choose) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [2nephi] sent=942 matrix='judge' (lemma=judge) / NP='works' (lemma=work) [ambiguous: discourse-context-needed]
- [3nephi] sent=154 matrix='granted' (lemma=grant) / NP='numbers' (lemma=number) [ambiguous: discourse-context-needed]
- [3nephi] sent=29 matrix='pass' (lemma=pass) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [3nephi] sent=806 matrix='being' (lemma=be) / NP='mercy' (lemma=mercy) [ambiguous: discourse-context-needed]
- [3nephi] sent=809 matrix='brought' (lemma=bring) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [3nephi] sent=892 matrix='blessed' (lemma=bless) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [alma] sent=15 matrix='condemned' (lemma=condemn) / NP='law' (lemma=law) [ambiguous: discourse-context-needed]
- [alma] sent=2385 matrix='conduct' (lemma=conduct) / NP='Spirit' (lemma=Spirit) [SOURCE-indicator: split-likely-correct]
- [alma] sent=268 matrix='rest' (lemma=rest) / NP='your' (lemma=you) [ambiguous: discourse-context-needed]
- [alma] sent=30 matrix='impart' (lemma=impart) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [alma] sent=310 matrix='went' (lemma=go) / NP='spirit' (lemma=spirit) [SOURCE-indicator: split-likely-correct]
- [alma] sent=41 matrix='assembled' (lemma=assemble) / NP='mind' (lemma=mind) [ambiguous: discourse-context-needed]
- [alma] sent=463 matrix='grant' (lemma=grant) / NP='heed' (lemma=heed) [ambiguous: discourse-context-needed]
- [alma] sent=481 matrix='fall' (lemma=fall) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [alma] sent=50 matrix='appointed' (lemma=appoint) / NP='numbers' (lemma=number) [ambiguous: discourse-context-needed]
- [alma] sent=504 matrix='prepared' (lemma=prepare) / NP='foreknowledge' (lemma=foreknowledge) [ambiguous: discourse-context-needed]
- [alma] sent=647 matrix='went' (lemma=go) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [alma] sent=650 matrix='left' (lemma=leave) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- [alma] sent=931 matrix='brought' (lemma=bring) / NP='spirit' (lemma=spirit) [SOURCE-indicator: split-likely-correct]
- [helaman] sent=333 matrix='dead' (lemma=dead) / NP='words' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [jacob] sent=119 matrix='did' (lemma=do) / NP='word' (lemma=word) [MANNER-indicator: merge-likely-correct]
- [jacob] sent=20 matrix='come' (lemma=come) / NP='responsibility' (lemma=responsibility) [ambiguous: discourse-context-needed]
- [jacob] sent=222 matrix='lay' (lemma=lay) / NP='that' (lemma=that) [ambiguous: discourse-context-needed]
- [jacob] sent=237 matrix='go' (lemma=go) / NP='power' (lemma=power) [SOURCE-indicator: split-likely-correct]
- [jacob] sent=8 matrix='anointed' (lemma=anoint) / NP='reigns' (lemma=reign) [ambiguous: discourse-context-needed]
- [jacob] sent=94 matrix='able' (lemma=able) / NP='will' (lemma=will) [SOURCE-indicator: split-likely-correct]
- … 5 more (see the JSON)

### validate_frame_predication_merges.py — 167 new

- [DEVIATION] 1nephi 10:10
- [DEVIATION] 1nephi 11:24
- [DEVIATION] 1nephi 11:27
- [DEVIATION] 1nephi 11:6
- [DEVIATION] 1nephi 11:9
- [DEVIATION] 1nephi 12:5
- [DEVIATION] 1nephi 13:26
- [DEVIATION] 1nephi 14:8
- [DEVIATION] 1nephi 16:17
- [DEVIATION] 1nephi 16:27
- [DEVIATION] 1nephi 16:38
- [DEVIATION] 1nephi 17:11
- [DEVIATION] 1nephi 17:14
- [DEVIATION] 1nephi 17:17
- [DEVIATION] 1nephi 19:3
- [DEVIATION] 1nephi 1:12
- [DEVIATION] 1nephi 1:14
- [DEVIATION] 1nephi 1:6
- [DEVIATION] 1nephi 2:6
- [DEVIATION] 1nephi 2:9
- [DEVIATION] 1nephi 3:10
- [DEVIATION] 1nephi 3:23
- [DEVIATION] 1nephi 3:25
- [DEVIATION] 1nephi 4:19
- [DEVIATION] 1nephi 4:20
- [DEVIATION] 1nephi 4:4
- [DEVIATION] 1nephi 4:5
- [DEVIATION] 1nephi 5:17
- [DEVIATION] 1nephi 7:16
- [DEVIATION] 1nephi 7:22
- [DEVIATION] 1nephi 8:36
- [DEVIATION] 1nephi 8:8
- [DEVIATION] 2nephi 26:12
- [DEVIATION] 2nephi 27:34
- [DEVIATION] 2nephi 31:14
- [DEVIATION] 2nephi 31:19
- [DEVIATION] 2nephi 4:8
- [DEVIATION] 2nephi 9:15
- [DEVIATION] 3nephi 11:3
- [DEVIATION] 3nephi 15:11
- … 127 more (see the JSON)

### validate_frame_predication_merges_ud.py — 31 new

- [2nephi] sent=369 pat=A-advcl mark='when' frame- matrix- matrix='think'
- [2nephi] sent=582 pat=B-obl-pp mark='in' frame- matrix- matrix='shave'
- [3nephi] sent=677 pat=B-obl-pp mark='in' frame- matrix- matrix='blessed'
- [R] [2nephi] sent=1008 pat=A-advcl mark='if' frame- matrix- matrix='be'
- [R] [2nephi] sent=169 pat=A-advcl mark='if' frame- matrix- matrix='weep'
- [R] [2nephi] sent=951 pat=A-advcl mark='after' frame- matrix- matrix='be'
- [R] [2nephi] sent=995 pat=A-advcl mark='after' frame- matrix- matrix='ask'
- [R] [2nephi] sent=998 pat=A-advcl mark='if' frame- matrix- matrix='have'
- [R] [3nephi] sent=116 pat=A-advcl mark='when' frame- matrix- matrix='fell'
- [R] [3nephi] sent=837 pat=A-advcl mark='if' frame- matrix- matrix='say'
- [R] [alma] sent=1609 pat=A-advcl mark='after' frame- matrix- matrix='drew'
- [R] [alma] sent=2027 pat=A-advcl mark='as' frame- matrix- matrix='began'
- [R] [alma] sent=2092 pat=A-advcl mark='if' frame- matrix- matrix='cause'
- [R] [alma] sent=2118 pat=A-advcl mark='when' frame- matrix- matrix='returned'
- [R] [alma] sent=486 pat=A-advcl mark='if' frame- matrix- matrix='been'
- [R] [alma] sent=820 pat=A-advcl mark='when' frame- matrix- matrix='was'
- [R] [ether] sent=202 pat=A-advcl mark='when' frame- matrix- matrix='rebelled'
- [R] [helaman] sent=126 pat=A-advcl mark='as' frame- matrix- matrix='ripening'
- [R] [helaman] sent=532 pat=A-advcl mark='because' frame- matrix- matrix='angry'
- [R] [helaman] sent=542 pat=A-advcl mark='as' frame- matrix- matrix='darkened'
- [R] [mosiah] sent=211 pat=A-advcl mark='if' frame- matrix- matrix='deliver'
- [R] [mosiah] sent=902 pat=A-advcl mark='if' frame- matrix- matrix='recall'
- [alma] sent=483 pat=A-advcl mark='if' frame- matrix- matrix='die'
- [alma] sent=565 pat=A-advcl mark='if' frame- matrix- matrix='deliver'
- [alma] sent=816 pat=A-advcl mark='if' frame- matrix- matrix='grant'
- [alma] sent=877 pat=A-advcl mark='if' frame- matrix- matrix='saved'
- [helaman] sent=405 pat=A-advcl mark='if' frame- matrix- matrix='spare'
- [helaman] sent=532 pat=A-advcl mark='because' frame- matrix- matrix='angry'
- [moroni] sent=183 pat=A-advcl mark='if' frame- matrix- matrix='do'
- [moroni] sent=65 pat=A-advcl mark='if' frame- matrix- matrix='have'
- [mosiah] sent=360 pat=A-advcl mark='if' frame- matrix- matrix='keep'

### validate_participial_phrases.py — 311 new

- {"book": "1nephi", "class": "APPLY", "first_word": "bearing", "merged_length": 89, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "16:32"}
- {"book": "1nephi", "class": "APPLY", "first_word": "being", "merged_length": 47, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "4:31"}
- {"book": "1nephi", "class": "APPLY", "first_word": "being", "merged_length": 48, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "17:20"}
- {"book": "1nephi", "class": "APPLY", "first_word": "being", "merged_length": 93, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "15:16"}
- {"book": "1nephi", "class": "APPLY", "first_word": "being", "merged_length": 98, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "1:7"}
- {"book": "1nephi", "class": "APPLY", "first_word": "believing", "merged_length": 96, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "15:11"}
- {"book": "1nephi", "class": "APPLY", "first_word": "having", "merged_length": 76, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "1:4"}
- {"book": "1nephi", "class": "APPLY", "first_word": "rejecting", "merged_length": 103, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "19:13"}
- {"book": "1nephi", "class": "APPLY", "first_word": "saying", "merged_length": 88, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "7:1"}
- {"book": "1nephi", "class": "APPLY", "first_word": "telling", "merged_length": 95, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "5:2"}
- {"book": "1nephi", "class": "APPLY", "first_word": "thinking", "merged_length": 103, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "16:38"}
- {"book": "1nephi", "class": "APPLY", "first_word": "wandering", "merged_length": 61, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "8:32"}
- {"book": "1nephi", "class": "KEEP-fronted", "first_word": "being", "merged_length": 65, "reason": "next line starts with discourse particle: 'therefore I spake unto them, saying,'", "verse": "7:8"}
- {"book": "1nephi", "class": "REVIEW-length", "first_word": "keeping", "merged_length": 171, "reason": "merged-line 171 chars > 130", "verse": "16:14"}
- {"book": "1nephi", "class": "REVIEW-length", "first_word": "slaying", "merged_length": 151, "reason": "merged-line 151 chars > 130", "verse": "16:15"}
- {"book": "2nephi", "class": "APPLY", "first_word": "being", "merged_length": 89, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "2:8"}
- {"book": "2nephi", "class": "APPLY", "first_word": "burning", "merged_length": 50, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "13:24"}
- {"book": "2nephi", "class": "APPLY", "first_word": "having", "merged_length": 101, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "31:20"}
- {"book": "2nephi", "class": "APPLY", "first_word": "having", "merged_length": 124, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "16:6"}
- {"book": "2nephi", "class": "APPLY", "first_word": "having", "merged_length": 75, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "2:17"}
- {"book": "2nephi", "class": "APPLY", "first_word": "having", "merged_length": 76, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "9:23"}
- {"book": "2nephi", "class": "APPLY", "first_word": "knowing", "merged_length": 54, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "2:26"}
- {"book": "2nephi", "class": "APPLY", "first_word": "repenting", "merged_length": 45, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "31:13"}
- {"book": "2nephi", "class": "APPLY", "first_word": "working", "merged_length": 97, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "26:13"}
- {"book": "2nephi", "class": "KEEP-fronted", "first_word": "supposing", "merged_length": 103, "reason": "next line starts with discourse particle: 'wherefore, their wisdom is foolishness'", "verse": "9:28"}
- {"book": "2nephi", "class": "REVIEW-length", "first_word": "being", "merged_length": 183, "reason": "merged-line 183 chars > 130", "verse": "3:24"}
- {"book": "2nephi", "class": "REVIEW-length", "first_word": "having", "merged_length": 147, "reason": "merged-line 147 chars > 130", "verse": "2:11"}
- {"book": "3nephi", "class": "APPLY", "first_word": "being", "merged_length": 48, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "4:24"}
- {"book": "3nephi", "class": "APPLY", "first_word": "being", "merged_length": 78, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "26:5"}
- {"book": "3nephi", "class": "APPLY", "first_word": "calling", "merged_length": 67, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "19:18"}
- {"book": "3nephi", "class": "APPLY", "first_word": "desiring", "merged_length": 127, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "3:6"}
- {"book": "3nephi", "class": "APPLY", "first_word": "going", "merged_length": 44, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "11:15"}
- {"book": "3nephi", "class": "APPLY", "first_word": "having", "merged_length": 69, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "1:24"}
- {"book": "3nephi", "class": "APPLY", "first_word": "having", "merged_length": 88, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "3:4"}
- {"book": "3nephi", "class": "APPLY", "first_word": "leading", "merged_length": 62, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "2:3"}
- {"book": "3nephi", "class": "APPLY", "first_word": "saying", "merged_length": 58, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "28:1"}
- {"book": "3nephi", "class": "APPLY", "first_word": "standing", "merged_length": 114, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "13:5"}
- {"book": "3nephi", "class": "APPLY", "first_word": "standing", "merged_length": 115, "reason": "subject-inheriting bare participial — merge with matrix", "verse": "6:20"}
- {"book": "3nephi", "class": "KEEP-antecedent", "first_word": "saying", "merged_length": 88, "reason": "prev contains relative pattern: '... covenant which the Father made with your fathers,'", "verse": "20:25"}
- {"book": "3nephi", "class": "REVIEW-length", "first_word": "being", "merged_length": 136, "reason": "merged-line 136 chars > 130", "verse": "5:12"}
- … 271 more (see the JSON)

### validate_polysyndetic_verb_chain_ud.py — 11 new

- [2nephi] sent=178 head='Rejoice' + chain [cry + say] — shared ; split before 'say'
- [2nephi] sent=652 head='moved' + chain [opened + peeped] — shared ; split before 'peeped'
- [3nephi] sent=61 head='yield' + chain [unite + become + become] — shared ; split before 'become'
- [alma] sent=1610 head='put' + chain [take + eat + live] — shared ; split before 'live'
- [alma] sent=530 head='humble' + chain [call + watch] — shared ; split before 'watch'
- [alma] sent=566 head='gnashing' + chain [spitting + saying] — shared ; split before 'saying'
- [helaman] sent=268 head='murder' + chain [plunder + steal + bear + do] — shared ; split before 'steal'
- [helaman] sent=48 head='seen' + chain [heard + done] — shared ; split before 'done'
- [mosiah] sent=326 head='brought' + chain [smitten + driven + slain] — shared ; split before 'slain'
- [mosiah] sent=568 head='pursue' + chain [overtake + began] — shared ; split before 'began'
- [mosiah] sent=604 head='took' + chain [bound + brought + said] — shared ; split before 'said'

### validate_rule_01_ud.py — 3 new

- [SKIP line_map artifact] sent=213 span range=248: And it came to pass that we began to prosper exceedingly, an
- [SKIP line_map artifact] sent=238 span range=27: Wherefore, I, Nephi, to be obedient to the commandments of t
- [SKIP line_map artifact] sent=87 span range=156: And I would that I could persuade all ye ends of the earth t

### validate_rule_05_ud.py — 105 new

- [1nephi] sent=274 'grafted' (VERB, sz=46) OR 'come' (VERB, sz=14) -> 1nephi 10:14
- [1nephi] sent=420 'convincing' (NOUN, sz=65) OR 'deliverance' (NOUN, sz=45) -> 1nephi 14:7
- [1nephi] sent=420 'hand' (NOUN, sz=8) OR 'other' (ADJ, sz=4) -> 1nephi 14:7
- [1nephi] sent=471 'Jews' (PROPN, sz=8) OR 'house' (NOUN, sz=6) -> 1nephi 15:20
- [1nephi] sent=490 'dwell' (VERB, sz=16) OR 'out' (ADP, sz=14) -> 1nephi 15:35
- [1nephi] sent=598 'simpleness' (NOUN, sz=11) OR 'easiness' (NOUN, sz=5) -> 1nephi 17:41
- [1nephi] sent=682 'waters' (NOUN, sz=11) OR 'out' (ADP, sz=7) -> 1nephi 20:1
- [2nephi] sent=652 'moved' (VERB, sz=10) OR 'opened' (VERB, sz=4) -> 2nephi 20:14
- [2nephi] sent=652 'moved' (VERB, sz=10) OR 'peeped' (VERB, sz=2) -> 2nephi 20:14
- [2nephi] sent=839 'days' (NOUN, sz=11) OR 'days' (NOUN, sz=7) -> 2nephi 27:1
- [2nephi] sent=89 'choose' (VERB, sz=28) OR 'choose' (VERB, sz=15) -> 2nephi 2:27
- [2nephi] sent=916 'putteth' (VERB, sz=19) OR 'hearken' (VERB, sz=8) -> 2nephi 28:31
- [2nephi] sent=916 'putteth' (VERB, sz=19) OR 'maketh' (VERB, sz=5) -> 2nephi 28:31
- [3nephi] sent=172 'redemption' (NOUN, sz=19) OR 'words' (NOUN, sz=8) -> 3nephi 6:20
- [3nephi] sent=190 'dog' (NOUN, sz=16) OR 'sow' (NOUN, sz=10) -> 3nephi 7:8
- [3nephi] sent=366 'come' (VERB, sz=23) OR 'desire' (VERB, sz=7) -> 3nephi 12:23
- [3nephi] sent=393 'perfect' (ADJ, sz=17) OR 'perfect' (ADJ, sz=9) -> 3nephi 12:48
- [3nephi] sent=41 'period' (NOUN, sz=14) OR 'coming' (NOUN, sz=6) -> 3nephi 2:8
- [3nephi] sent=503 'brought' (VERB, sz=42) OR 'brought' (VERB, sz=11) -> 3nephi 16:4
- [3nephi] sent=530 'lame' (ADJ, sz=26) OR 'afflicted' (VERB, sz=7) -> 3nephi 17:7
- [3nephi] sent=55 'country' (NOUN, sz=10) OR 'call' (VERB, sz=7) -> 3nephi 3:2
- [3nephi] sent=837 'works' (NOUN, sz=12) OR 'works' (NOUN, sz=7) -> 3nephi 27:11
- [3nephi] sent=915 'revelation' (NOUN, sz=22) OR 'power' (NOUN, sz=8) -> 3nephi 29:6
- [alma] sent=101 'happiness' (NOUN, sz=5) OR 'misery' (NOUN, sz=3) -> alma 3:26
- [alma] sent=101 'spirit' (NOUN, sz=7) OR 'one' (PRON, sz=4) -> alma 3:26
- [alma] sent=1217 'sword' (NOUN, sz=11) OR 'anything' (PRON, sz=8) -> alma 31:5
- [alma] sent=123 'people' (NOUN, sz=9) OR 'people' (NOUN, sz=6) -> alma 4:19
- [alma] sent=1257 'eat' (VERB, sz=15) OR 'put' (VERB, sz=6) -> alma 31:37
- [alma] sent=1292 'seed' (NOUN, sz=7) OR 'seed' (NOUN, sz=4) -> alma 32:28
- [alma] sent=1354 'be' (VERB, sz=16) OR 'be' (VERB, sz=7) -> alma 34:5
- [alma] sent=1469 'works' (NOUN, sz=15) OR 'works' (NOUN, sz=11) -> alma 37:21
- [alma] sent=1530 'shedding' (NOUN, sz=10) OR 'denying' (VERB, sz=5) -> alma 39:5
- [alma] sent=1597 'do' (VERB, sz=7) OR 'do' (VERB, sz=3) -> alma 41:7
- [alma] sent=1603 'take' (VERB, sz=26) OR 'place' (VERB, sz=11) -> alma 41:12
- [alma] sent=1604 'evil' (NOUN, sz=11) OR 'carnal' (ADJ, sz=4) -> alma 41:13
- [alma] sent=1604 'evil' (NOUN, sz=11) OR 'devilish' (ADJ, sz=4) -> alma 41:13
- [alma] sent=166 'make' (VERB, sz=20) OR 'suppose' (VERB, sz=10) -> alma 5:25
- [alma] sent=1679 'destroy' (VERB, sz=25) OR 'subject' (VERB, sz=21) -> alma 43:29
- [alma] sent=176 'make' (VERB, sz=14) OR 'heapeth' (VERB, sz=6) -> alma 5:30
- [alma] sent=1763 'taken' (VERB, sz=19) OR 'buried' (VERB, sz=8) -> alma 45:19
- … 65 more (see the JSON)

### validate_rule_07_inf_merge_ud.py — 32 new

- [1nephi] sent=330 'gathered' (lemma=gather, advcl) ->
- [2nephi] sent=564 'Go' (lemma=go, advcl) ->
- [3nephi] sent=12 'come' (lemma=come, advcl) ->
- [3nephi] sent=13 'come' (lemma=come, advcl) ->
- [3nephi] sent=525 'go' (lemma=go, advcl) ->
- [3nephi] sent=840 'lifted' (lemma=lift, advcl) ->
- [alma] sent=1145 'went' (lemma=go, advcl) ->
- [alma] sent=1358 'come' (lemma=come, advcl) ->
- [alma] sent=1676 'gather' (lemma=gather, advcl) ->
- [alma] sent=1761 'departed' (lemma=depart, advcl) ->
- [alma] sent=1806 'marched' (lemma=march, advcl) ->
- [alma] sent=1913 'returned' (lemma=return, advcl) ->
- [alma] sent=2019 'returned' (lemma=return, advcl) ->
- [alma] sent=2150 'march' (lemma=march, advcl) ->
- [alma] sent=2165 'pass' (lemma=pass, advcl) ->
- [alma] sent=2211 'fled' (lemma=flee, advcl) ->
- [alma] sent=231 'assembling' (lemma=assemble, advcl) ->
- [alma] sent=2414 'came' (lemma=come, advcl) ->
- [alma] sent=271 'returned' (lemma=return, advcl) ->
- [alma] sent=6 'going' (lemma=go, advcl) ->
- [alma] sent=636 'departed' (lemma=depart, advcl) ->
- [alma] sent=64 'came' (lemma=come, advcl) ->
- [alma] sent=642 'go' (lemma=go, advcl) ->
- [helaman] sent=142 'returned' (lemma=return, advcl) ->
- [helaman] sent=326 'assemble' (lemma=assemble, advcl) ->
- [mormon] sent=29 'came' (lemma=come, xcomp) ->
- [mosiah] sent=184 'come' (lemma=come, advcl) ->
- [mosiah] sent=21 'gather' (lemma=gather, advcl) ->
- [mosiah] sent=238 'returned' (lemma=return, advcl) ->
- [mosiah] sent=31 'come' (lemma=come, advcl) ->
- [mosiah] sent=547 'gather' (lemma=gather, advcl) ->
- [mosiah] sent=932 'assembled' (lemma=assemble, advcl) ->

### validate_rule_10_ud.py — 46 new

- [1nephi] sent=163 VERB 'found' -> obj 'genealogy'
- [1nephi] sent=213 VERB 'saw' -> obj 'wilderness'
- [1nephi] sent=230 VERB 'beheld' -> obj 'path'
- [1nephi] sent=236 VERB 'beheld' -> obj 'building'
- [1nephi] sent=371 VERB 'saw' -> obj 'formation'
- [1nephi] sent=403 VERB 'bring' -> obj 'much'
- [1nephi] sent=442 VERB 'written' -> obj 'part'
- [1nephi] sent=525 VERB 'Look' -> obj 'things'
- [2nephi] sent=579 VERB 'bring' -> obj 'days'
- [2nephi] sent=643 VERB 'destroy' -> obj 'nations'
- [2nephi] sent=761 VERB 'receive' -> obj 'things'
- [2nephi] sent=970 VERB 'write' -> obj 'few'
- [2nephi] sent=970 VERB 'write' -> obj 'things'
- [3nephi] sent=123 VERB 'doubt' -> obj 'words'
- [3nephi] sent=148 VERB 'gather' -> obj 'remnant'
- [3nephi] sent=154 VERB 'granted' -> obj 'lands'
- [3nephi] sent=35 VERB 'lead' -> obj 'hearts'
- [3nephi] sent=680 VERB 'give' -> obj 'land'
- [3nephi] sent=818 VERB 'saw' -> obj 'children'
- [3nephi] sent=820 VERB 'saw' -> obj 'things'
- [alma] sent=1235 VERB 'offer' -> obj 'prayer'
- [alma] sent=1444 VERB 'retain' -> obj 'captivity'
- [alma] sent=1493 VERB 'point' -> obj 'course'
- [alma] sent=1493 VERB 'point' -> obj 'course'
- [alma] sent=1878 VERB 'baptize' -> obj 'men'
- [alma] sent=1892 VERB 'slay' -> obj 'them'
- [alma] sent=1906 VERB 'destroy' -> obj 'such'
- [alma] sent=1991 VERB 'obtained' -> obj 'cities'
- [alma] sent=2012 VERB 'take' -> obj 'cities'
- [alma] sent=424 VERB 'deny' -> obj 'God'
- [alma] sent=712 VERB 'slew' -> obj 'arms'
- [helaman] sent=166 VERB 'saw' -> obj 'faces'
- [helaman] sent=185 VERB 'saw' -> obj 'things'
- [jacob] sent=0 VERB 'gave' -> obj 'commandment'
- [jacob] sent=82 VERB 'write' -> obj 'little'
- [mormon] sent=151 VERB 'behold' -> obj 'thousand'
- [mormon] sent=171 VERB 'hold' -> obj 'gospel'
- [mormon] sent=225 VERB 'shown' -> obj 'things'
- [mormon] sent=247 VERB 'imagined' -> obj 'god'
- [mormon] sent=253 VERB 'imagined' -> obj 'god'
- … 6 more (see the JSON)

### validate_rule_10_verb_do_split.py — 5 new

- [DEVIATION] 1nephi 5:14
- [DEVIATION] 1nephi 8:4
- [DEVIATION] alma 24:7
- [DEVIATION] alma 42:9
- [DEVIATION] helaman 5:36

### validate_rule_16_ud.py — 2 new

- [VIOLATION] sent=213 pass+that : And it came to pass that we began to prosper exceedingly, and to multi
- sent=213

### validate_rule_17_complement_integrity.py — 9 new

- [DEVIATION] 3nephi 1:29 [began]
- [DEVIATION] 3nephi 6:23 [testified]
- [DEVIATION] alma 18:17 [desirest]
- [DEVIATION] alma 19:17 [known]
- [DEVIATION] alma 39:5 [know]
- [DEVIATION] helaman 15:7 [know]
- [DEVIATION] mosiah 12:29 [cause]
- [DEVIATION] mosiah 21:16 [began]
- [DEVIATION] mosiah 4:11 [said]

### validate_rule_17_ud.py — 32 new

- [2nephi] sent=226 'cause' (lemma=cause) -> mark
- [3nephi] sent=449 'see' (lemma=see) -> mark
- [3nephi] sent=455 'know' (lemma=know) -> mark
- [3nephi] sent=628 'continue' (lemma=continue) -> mark
- [3nephi] sent=910 'see' (lemma=see) -> mark
- [R] [2nephi] sent=942 'command' (lemma=command) -> mark
- [R] [alma] sent=1164 'believe' (lemma=believe) -> mark
- [R] [alma] sent=1530 'Know' (lemma=know) -> mark
- [R] [alma] sent=1659 'knew' (lemma=know) -> mark
- [R] [alma] sent=1706 'saw' (lemma=see) -> mark
- [R] [alma] sent=2129 'cause' (lemma=cause) -> mark
- [R] [alma] sent=2277 'suffer' (lemma=suffer) -> mark
- [R] [alma] sent=528 'known' (lemma=know) -> mark
- [R] [ether] sent=252 'sware' (lemma=swear) -> mark
- [R] [mormon] sent=146 'suffer' (lemma=suffer) -> mark
- [R] [mosiah] sent=114 'say' (lemma=say) -> mark
- [alma] sent=1109 'grant' (lemma=grant) -> mark
- [alma] sent=1352 'desired' (lemma=desire) -> mark
- [alma] sent=1668 'saw' (lemma=see) -> mark
- [alma] sent=1966 'sworn' (lemma=swear) -> mark
- [alma] sent=251 'know' (lemma=know) -> mark
- [alma] sent=469 'command' (lemma=command) -> mark
- [alma] sent=996 'supposed' (lemma=suppose) -> mark
- [enos] sent=23 'seek' (lemma=seek) -> mark
- [ether] sent=356 'sought' (lemma=seek) -> mark
- [jacob] sent=281 'sought' (lemma=seek) -> mark
- [jacob] sent=60 'suffer' (lemma=suffer) -> mark
- [mormon] sent=233 'suffer' (lemma=suffer) -> mark
- [moroni] sent=14 'ask' (lemma=ask) -> mark
- [mosiah] sent=319 'sought' (lemma=seek) -> mark
- [mosiah] sent=76 'causing' (lemma=cause) -> mark
- [mosiah] sent=76 'causing' (lemma=cause) -> mark

### validate_rule_18_ud.py — 1 new

- [R] [alma] sent=2388 (gap=44) surface: 'put an end to'

### validate_rule_18a_patriarch_triad.py — 4 new

- [DEVIATION] 1nephi 6:4 / 1nephi 6:4 / 1nephi 6:4 -- triad split across lines:
- [DEVIATION] 3nephi 4:30 / 3nephi 4:30 / 3nephi 4:30 -- triad split across lines:
- [DEVIATION] alma 36:2 / alma 36:2 / alma 36:2 -- triad split across lines:
- [DEVIATION] mormon 9:11 / mormon 9:11 / mormon 9:11 -- triad split across lines:

### validate_rule_19_ud.py — 71 new

- [1nephi] sent=160
- [1nephi] sent=269
- [1nephi] sent=271
- [1nephi] sent=277
- [1nephi] sent=316
- [1nephi] sent=360
- [1nephi] sent=360
- [1nephi] sent=40
- [1nephi] sent=40
- [1nephi] sent=408
- [1nephi] sent=539
- [2nephi] sent=1000
- [2nephi] sent=322
- [2nephi] sent=619
- [2nephi] sent=713
- [2nephi] sent=888
- [2nephi] sent=974
- [2nephi] sent=98
- [3nephi] sent=206
- [3nephi] sent=296
- [3nephi] sent=298
- [3nephi] sent=505
- [3nephi] sent=657
- [3nephi] sent=806
- [3nephi] sent=874
- [alma] sent=1028
- [alma] sent=1218
- [alma] sent=1485
- [alma] sent=1695
- [alma] sent=1925
- [alma] sent=2029
- [alma] sent=2129
- [alma] sent=2150
- [alma] sent=2298
- [alma] sent=2478
- [alma] sent=448
- [alma] sent=475
- [alma] sent=506
- [alma] sent=506
- [alma] sent=650
- … 31 more (see the JSON)

### validate_rule_21_ud.py — 4 new

- [alma] sent=0 nsubj='Mosiah' + part='gone' (deprel=advcl)
- [alma] sent=1213 nsubj='Alma' + part='received' (deprel=advcl)
- [alma] sent=1962 nsubj='they' + part='established' (deprel=advcl)
- [alma] sent=597 nsubj='Amulek' + part='forsaken' (deprel=advcl)

### validate_rule_23_ud.py — 7 new

- [R] [helaman] sent=58 (gap=80) surface: 'in the forty and sixth year'
- [R] [mormon] sent=13 (gap=934) surface: 'in the forty and sixth year of the reign of the judges'
- [R] [mormon] sent=25 (gap=66) surface: 'in the three hundred and forty and fifth year'
- [R] [mormon] sent=32 (gap=101) surface: 'in the three hundred and fifty and eighth year'
- [R] [mormon] sent=45 (gap=176) surface: 'in the three hundred and sixty and third year'
- [R] [mormon] sent=49 (gap=250) surface: 'in the three hundred and sixty and fifth year'
- [R] [mormon] sent=60 (gap=35) surface: 'in the three hundred and sixty and eighth year'

### validate_rule_27_insomuch_that.py — 29 new

- [DEVIATION] 1nephi 3:25
- [DEVIATION] 4nephi 1:7
- [DEVIATION] alma 51:31
- [DEVIATION] alma 61:7
- [DEVIATION] helaman 5:17
- [INFO] 1nephi 16:39
- [INFO] 1nephi 16:5
- [INFO] 1nephi 17:52
- [INFO] 1nephi 18:13
- [INFO] 3nephi 2:1
- [INFO] 3nephi 6:14
- [INFO] 3nephi 8:6
- [INFO] 4nephi 1:27
- [INFO] 4nephi 1:5
- [INFO] alma 24:2
- [INFO] alma 24:2
- [INFO] alma 51:32
- [INFO] alma 58:33
- [INFO] alma 59:3
- [INFO] alma 60:9
- [INFO] alma 62:34
- [INFO] ether 8:5
- [INFO] helaman 10:1
- [INFO] helaman 10:18
- [INFO] helaman 11:17
- [INFO] helaman 11:32
- [INFO] helaman 16:2
- [INFO] helaman 6:2
- [INFO] helaman 6:21

### validate_rule_27_ud.py — 20 new

- [1nephi] sent=184 state=SPLIT
- [1nephi] sent=634 state=SPLIT
- [3nephi] sent=146 state=SPLIT
- [3nephi] sent=165 state=SPLIT
- [alma] sent=1911 state=SPLIT
- [alma] sent=1995 state=SPLIT
- [alma] sent=2276 state=SPLIT
- [alma] sent=2285 state=SPLIT
- [alma] sent=2290 state=SPLIT
- [alma] sent=2303 state=SPLIT
- [alma] sent=2326 state=SPLIT
- [alma] sent=2430 state=SPLIT
- [alma] sent=2435 state=SPLIT
- [alma] sent=945 state=SPLIT
- [helaman] sent=189 state=SPLIT
- [helaman] sent=190 state=SPLIT
- [helaman] sent=290 state=SPLIT
- [helaman] sent=409 state=SPLIT
- [helaman] sent=429 state=SPLIT
- [helaman] sent=574 state=SPLIT

### validate_rule_28_speech_act_after_frame.py — 10 new

- [3nephi 17:14/2534]
- [3nephi 23:8/3560]
- [PASS]: 8 (already split — speech-tag on own line)
- [POTENTIAL-VIOLATION]: 1 (currently merged — should split)
- [alma 20:26/3950]
- [alma 22:15/4220]
- [ether 3:13/447]
- [moroni 3:2/45]
- [mosiah 18:11/2577]
- [mosiah 7:14/980]

### validate_rule_28_ud.py — 7 new

- [1nephi] sent=670
- [1nephi] sent=671
- [1nephi] sent=715
- [2nephi] sent=607
- [3nephi] sent=757
- [alma] sent=1241
- [helaman] sent=72

### validate_rule_29_ud.py — 130 new

- [1nephi] sent=488 gov='stand' (lemma=stand, VERB) / to-judged
- [1nephi] sent=715 gov='be' (lemma=be, VERB) / to-bring
- [2nephi] sent=109 gov='raise' (lemma=raise, VERB) / to-deliver
- [2nephi] sent=199 gov='belongs' (lemma=belong, VERB) / to-rule
- [2nephi] sent=336 gov='searched' (lemma=search, VERB) / to-know
- [2nephi] sent=54 gov='offereth' (lemma=offer, VERB) / to-answer
- [2nephi] sent=57 gov='stand' (lemma=stand, VERB) / to-judged
- [2nephi] sent=58 gov='is' (lemma=be, VERB) / to-answer
- [2nephi] sent=730 gov='moved' (lemma=move, VERB) / to-meet
- [2nephi] sent=956 gov='commence' (lemma=commence, VERB) / to-bring
- [2nephi] sent=975 gov='baptized' (lemma=baptize, VERB) / to-fulfil
- [3nephi] sent=105 gov='lay' (lemma=lay, VERB) / to-have
- [3nephi] sent=154 gov='have' (lemma=have, VERB) / to-subsist
- [3nephi] sent=167 gov='stirring' (lemma=stirring, NOUN) / to-do
- [3nephi] sent=168 gov='lead' (lemma=lead, VERB) / to-do
- [3nephi] sent=178 gov='brought' (lemma=bring, VERB) / to-judged
- [3nephi] sent=180 gov='given' (lemma=give, VERB) / to-combine
- [3nephi] sent=23 gov='sent' (lemma=send, VERB) / to-harden
- [3nephi] sent=245 gov='buried' (lemma=bury, VERB) / to-hide
- [3nephi] sent=335 gov='stand' (lemma=stand, VERB) / to-receive
- [3nephi] sent=337 gov='power' (lemma=power, NOUN) / to-baptize
- [3nephi] sent=728 gov='commence' (lemma=commence, VERB) / to-prepare
- [3nephi] sent=74 gov='appoint' (lemma=appoint, VERB) / to-command
- [3nephi] sent=805 gov='stand' (lemma=stand, VERB) / to-judged
- [4nephi] sent=27 gov='build' (lemma=build, VERB) / to-get
- [alma] sent=1 gov='brought' (lemma=bring, VERB) / to-judged
- [alma] sent=10 gov='brought' (lemma=bring, VERB) / to-judged
- [alma] sent=1000 gov='instruments' (lemma=instrument, NOUN) / to-bring
- [alma] sent=1055 gov='sent' (lemma=send, VERB) / to-save
- [alma] sent=1063 gov='stir' (lemma=stir, VERB) / to-slay
- [alma] sent=1077 gov='give' (lemma=give, VERB) / to-assist
- [alma] sent=1085 gov='take' (lemma=take, VERB) / to-smite
- [alma] sent=1144 gov='leading' (lemma=lead, VERB) / to-commit
- [alma] sent=1150 gov='teach' (lemma=teach, VERB) / to-interrupt
- [alma] sent=1213 gov='leading' (lemma=lead, VERB) / to-bow
- [alma] sent=1235 gov='stolen' (lemma=steal, VERB) / to-believe
- [alma] sent=126 gov='consecrated' (lemma=consecrate, VERB) / to-be
- [alma] sent=126 gov='power' (lemma=power, NOUN) / to-do
- [alma] sent=1264 gov='labored' (lemma=labor, VERB) / to-build
- [alma] sent=1344 gov='stand' (lemma=stand, VERB) / to-judged
- … 90 more (see the JSON)

### validate_severed_complement.py — 77 new

- [DEVIATION] 1nephi 11:7
- [DEVIATION] 1nephi 14:8
- [DEVIATION] 1nephi 16:27
- [DEVIATION] 1nephi 1:12
- [DEVIATION] 1nephi 1:14
- [DEVIATION] 1nephi 2:6
- [DEVIATION] 1nephi 3:10
- [DEVIATION] 1nephi 3:25
- [DEVIATION] 1nephi 4:32
- [DEVIATION] 1nephi 7:16
- [DEVIATION] 2nephi 18:21
- [DEVIATION] 2nephi 20:12
- [DEVIATION] 2nephi 4:8
- [DEVIATION] 2nephi 6:11
- [DEVIATION] 3nephi 11:3
- [DEVIATION] 3nephi 15:11
- [DEVIATION] 3nephi 16:4
- [DEVIATION] 3nephi 18:17
- [DEVIATION] 3nephi 18:26
- [DEVIATION] 3nephi 18:36
- [DEVIATION] 3nephi 18:8
- [DEVIATION] 3nephi 19:17
- [DEVIATION] 3nephi 19:24
- [DEVIATION] 3nephi 20:10
- [DEVIATION] 3nephi 23:14
- [DEVIATION] 3nephi 5:4
- [DEVIATION] alma 10:19
- [DEVIATION] alma 13:21
- [DEVIATION] alma 18:12
- [DEVIATION] alma 20:3
- [DEVIATION] alma 20:8
- [DEVIATION] alma 22:12
- [DEVIATION] alma 22:15
- [DEVIATION] alma 22:26
- [DEVIATION] alma 27:25
- [DEVIATION] alma 30:18
- [DEVIATION] alma 30:30
- [DEVIATION] alma 31:19
- [DEVIATION] alma 35:1
- [DEVIATION] alma 35:3
- … 37 more (see the JSON)

### validate_severed_complement_ud.py — 54 new

- [1nephi] sent=197 gov='speak'(speak) mark='if' frame- ccomp-
- [2nephi] sent=1004 gov='said'(say) mark='after' frame- ccomp-
- [R] [1nephi] sent=117 gov='saying'(say) mark='as' frame- ccomp-
- [R] [1nephi] sent=180 gov='know'(know) mark='after' frame- ccomp-
- [R] [1nephi] sent=196 gov='say'(say) mark='if' frame- ccomp-
- [R] [1nephi] sent=562 gov='said'(say) mark='after' frame- ccomp-
- [R] [1nephi] sent=611 gov='said'(say) mark='if' frame- ccomp-
- [R] [2nephi] sent=143 gov='know'(know) mark='if' frame- ccomp-
- [R] [3nephi] sent=870 gov='said'(say) mark='after' frame- ccomp-
- [R] [3nephi] sent=910 gov='say'(say) mark='when' frame- ccomp-
- [R] [alma] sent=1059 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] sent=1144 gov='telling'(tell) mark='when' frame- ccomp-
- [R] [alma] sent=1164 gov='believe'(believe) mark='if' frame- ccomp-
- [R] [alma] sent=1272 gov='said'(say) mark='because' frame- ccomp-
- [R] [alma] sent=1318 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=1412 gov='swear'(swear) mark='as' frame- ccomp-
- [R] [alma] sent=1416 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=1445 gov='know'(know) mark='as' frame- ccomp-
- [R] [alma] sent=1445 gov='know'(know) mark='as' frame- ccomp-
- [R] [alma] sent=1470 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] sent=1618 gov='remember'(remember) mark='as' frame- ccomp-
- [R] [alma] sent=1618 gov='remember'(remember) mark='if' frame- ccomp-
- [R] [alma] sent=172 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=1728 gov='saying'(say) mark='as' frame- ccomp-
- [R] [alma] sent=1780 gov='see'(see) mark='because' frame- ccomp-
- [R] [alma] sent=2330 gov='suppose'(suppose) mark='because' frame- ccomp-
- [R] [alma] sent=2331 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=2359 gov='saith'(say) mark='if' frame- ccomp-
- [R] [alma] sent=283 gov='know'(know) mark='because' frame- ccomp-
- [R] [alma] sent=327 gov='saying'(say) mark='as' frame- ccomp-
- [R] [alma] sent=328 gov='said'(say) mark='as' frame- ccomp-
- [R] [alma] sent=329 gov='remember'(remember) mark='as' frame- ccomp-
- [R] [alma] sent=334 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=337 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=337 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=482 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=496 gov='say'(say) mark='if' frame- ccomp-
- [R] [alma] sent=589 gov='said'(say) mark='if' frame- ccomp-
- [R] [alma] sent=881 gov='said'(say) mark='as' frame- ccomp-
- [R] [alma] sent=963 gov='see'(see) mark='when' frame- ccomp-
- … 14 more (see the JSON)
